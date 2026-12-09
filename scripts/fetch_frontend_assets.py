"""Fetch and validate the frontend build used by this Django deployment."""

from __future__ import annotations

import argparse
import json
import logging
import os
import re
from dataclasses import dataclass
from pathlib import Path, PurePosixPath
from typing import Literal, Protocol

from azure.core.exceptions import AzureError
from azure.identity import DefaultAzureCredential
from azure.storage.blob import ContainerClient
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator

logger = logging.getLogger(__name__)

BUILD_ID_PATTERN = re.compile(r"\d{13}_\d{2}-[A-Za-z]{3}-\d{4}")
COMMIT_PATTERN = re.compile(r"(?:[0-9a-fA-F]{40}|[0-9a-fA-F]{64})")
ASSET_PATH_PATTERN = re.compile(r"/assets/[A-Za-z0-9_.-]+\.(?:js|css)")
APP_NAMES = ("main", "search-only")


class FrontendFetchError(Exception):
    """Describe a failed or invalid frontend build fetch."""


class FetchSettings(BaseModel):
    """Validated frontend storage settings sourced from the process environment."""

    storage_account: str = Field(min_length=3, max_length=24)
    storage_container: str = Field(min_length=3, max_length=63)
    target_environment: Literal["preprod", "prod"]
    build_id: str = ""
    expected_commit: str = ""

    @field_validator("storage_account", mode="before")
    @classmethod
    def normalize_account(cls, value: str) -> str:
        account = value.strip()
        if not re.fullmatch(r"[a-z][a-z0-9]{2,23}", account):
            raise ValueError("must be a 3-24 character lowercase storage account name beginning with a letter")
        return account

    @field_validator("storage_container", mode="before")
    @classmethod
    def normalize_container(cls, value: str) -> str:
        container = value.strip()
        if (
            not re.fullmatch(r"[a-z0-9](?:[a-z0-9-]{1,61}[a-z0-9])?", container)
            or "--" in container
        ):
            raise ValueError("must be a valid lowercase Azure container name")
        return container

    @field_validator("target_environment", mode="before")
    @classmethod
    def normalize_environment(cls, value: str) -> str:
        return value.strip()

    @field_validator("build_id", "expected_commit", mode="before")
    @classmethod
    def normalize_optional_value(cls, value: str | None) -> str:
        return (value or "").strip()

    @field_validator("expected_commit")
    @classmethod
    def validate_expected_commit(cls, value: str) -> str:
        if value and not COMMIT_PATTERN.fullmatch(value):
            raise ValueError("must be a full 40- or 64-character git commit SHA")
        return value

    @classmethod
    def from_env(cls) -> FetchSettings:
        """Read only the documented fetch settings from the process environment."""
        return cls.model_validate(
            {
                "storage_account": os.environ.get("FRONTEND_STORAGE_ACCOUNT", ""),
                "storage_container": os.environ.get("FRONTEND_STORAGE_CONTAINER", ""),
                "target_environment": os.environ.get("FRONTEND_TARGET_ENVIRONMENT", ""),
                "build_id": os.environ.get("FRONTEND_BUILD_ID", ""),
                "expected_commit": os.environ.get("FRONTEND_EXPECTED_COMMIT", ""),
            }
        )


class LatestPointer(BaseModel):
    model_config = ConfigDict(extra="ignore")

    build: str

    @field_validator("build")
    @classmethod
    def validate_build_id(cls, value: str) -> str:
        if not BUILD_ID_PATTERN.fullmatch(value):
            raise ValueError("does not match the required frontend build ID format")
        return value


class BuildMetadata(BaseModel):
    model_config = ConfigDict(extra="ignore")

    build: str
    environment: Literal["preprod", "prod"]
    commit: str
    pipeline_run: str
    built_at: str

    @field_validator("build")
    @classmethod
    def validate_build_id(cls, value: str) -> str:
        if not BUILD_ID_PATTERN.fullmatch(value):
            raise ValueError("does not match the required frontend build ID format")
        return value

    @field_validator("commit")
    @classmethod
    def validate_commit(cls, value: str) -> str:
        if not COMMIT_PATTERN.fullmatch(value):
            raise ValueError("must be a full 40- or 64-character git commit SHA")
        return value


class AppAssets(BaseModel):
    js: str
    css: str

    @field_validator("js")
    @classmethod
    def validate_javascript_path(cls, value: str) -> str:
        if not ASSET_PATH_PATTERN.fullmatch(value) or not value.endswith(".js"):
            raise ValueError("must be an absolute /assets/<filename>.js path")
        return value

    @field_validator("css")
    @classmethod
    def validate_stylesheet_path(cls, value: str) -> str:
        if not ASSET_PATH_PATTERN.fullmatch(value) or not value.endswith(".css"):
            raise ValueError("must be an absolute /assets/<filename>.css path")
        return value


@dataclass(frozen=True)
class BuildResult:
    build: str
    commit: str
    environment: str
    source: Literal["pinned", "latest"]


class BlobReader(Protocol):
    def exists(self, blob_name: str) -> bool: ...

    def download(self, blob_name: str) -> bytes: ...


class AzureBlobReader:
    """Read blobs from one environment-specific container using Azure identity."""

    def __init__(self, settings: FetchSettings, credential: DefaultAzureCredential) -> None:
        self._container = ContainerClient(
            account_url=f"https://{settings.storage_account}.blob.core.windows.net",
            container_name=settings.storage_container,
            credential=credential,
        )

    def exists(self, blob_name: str) -> bool:
        return self._container.get_blob_client(blob_name).exists()

    def download(self, blob_name: str) -> bytes:
        return self._container.get_blob_client(blob_name).download_blob().readall()

    def close(self) -> None:
        self._container.close()


def _download_blob(reader: BlobReader, blob_name: str) -> bytes:
    try:
        content = reader.download(blob_name)
    except (AzureError, OSError) as exc:
        raise FrontendFetchError(f"Could not download required blob '{blob_name}': {exc}") from exc
    logger.info("Downloaded blob %s (%d bytes)", blob_name, len(content))
    return content


def _download_model[T: BaseModel](reader: BlobReader, blob_name: str, model: type[T]) -> T:
    content = _download_blob(reader, blob_name)
    try:
        return model.model_validate_json(content)
    except ValidationError as exc:
        raise FrontendFetchError(f"Blob '{blob_name}' contains invalid JSON or metadata: {exc}") from exc


def resolve_build_id(settings: FetchSettings, reader: BlobReader) -> tuple[str, Literal["pinned", "latest"]]:
    if settings.build_id:
        build_id = settings.build_id
        source: Literal["pinned", "latest"] = "pinned"
    else:
        pointer = _download_model(reader, "releases/latest.json", LatestPointer)
        build_id = pointer.build
        source = "latest"

    if not BUILD_ID_PATTERN.fullmatch(build_id):
        raise FrontendFetchError(f"Invalid frontend build ID '{build_id}'.")
    return build_id, source


def _load_metadata(build_id: str, settings: FetchSettings, reader: BlobReader) -> BuildMetadata:
    marker = f"{build_id}/_complete"
    try:
        complete = reader.exists(marker)
    except (AzureError, OSError) as exc:
        raise FrontendFetchError(f"Could not check completion marker '{marker}': {exc}") from exc
    if not complete:
        raise FrontendFetchError(
            f"Frontend build '{build_id}' is incomplete or has not been published to the "
            f"{settings.target_environment} environment yet (missing _complete marker)."
        )

    metadata = _download_model(reader, f"{build_id}/build.json", BuildMetadata)
    if metadata.build != build_id:
        raise FrontendFetchError(
            f"Build metadata ID mismatch: resolved '{build_id}', metadata says '{metadata.build}'."
        )
    if metadata.environment != settings.target_environment:
        raise FrontendFetchError(
            "Frontend storage environment mismatch: "
            f"target is '{settings.target_environment}', metadata says '{metadata.environment}'."
        )
    if settings.expected_commit and metadata.commit != settings.expected_commit:
        raise FrontendFetchError(
            f"Frontend commit mismatch: expected '{settings.expected_commit}', metadata says '{metadata.commit}'."
        )
    return metadata


def _download_app(
    build_id: str,
    app_name: str,
    reader: BlobReader,
) -> tuple[AppAssets, dict[str, bytes]]:
    manifest_path = f"{build_id}/{app_name}/assets.json"
    manifest = _download_model(reader, manifest_path, AppAssets)
    downloaded: dict[str, bytes] = {}
    for asset_path in (manifest.js, manifest.css):
        blob_name = f"{build_id}/{app_name}/{asset_path.lstrip('/')}"
        downloaded[asset_path] = _download_blob(reader, blob_name)
    return manifest, downloaded


def _write_app_assets(
    app_name: str,
    manifest: AppAssets,
    downloaded: dict[str, bytes],
    repo_root: Path,
) -> None:
    destination = repo_root / "coursesearch" / "static" / "searchapp" / app_name
    for old_asset in destination.rglob("*") if destination.exists() else ():
        if old_asset.is_file() and old_asset.suffix in {".js", ".css"}:
            old_asset.unlink()

    for asset_path, content in downloaded.items():
        relative_path = PurePosixPath(asset_path.lstrip("/"))
        saved_path = destination.joinpath(*relative_path.parts)
        if not saved_path.resolve().is_relative_to(destination.resolve()):
            raise FrontendFetchError(f"Asset path '{asset_path}' escapes its destination directory.")
        saved_path.parent.mkdir(parents=True, exist_ok=True)
        saved_path.write_bytes(content)
        logger.info("Saved frontend asset %s to %s", asset_path, saved_path)

    destination.mkdir(parents=True, exist_ok=True)
    manifest_path = destination / "assets.json"
    manifest_path.write_text(manifest.model_dump_json(indent=2) + "\n", encoding="utf-8")
    logger.info("Saved frontend manifest to %s", manifest_path)


def fetch_frontend_assets(settings: FetchSettings, reader: BlobReader, repo_root: Path) -> BuildResult:
    """Validate and stage both apps only after all requested blobs have downloaded."""
    build_id, source = resolve_build_id(settings, reader)
    metadata = _load_metadata(build_id, settings, reader)

    app_downloads = {
        app_name: _download_app(build_id, app_name, reader)
        for app_name in APP_NAMES
    }

    for app_name, (manifest, downloaded) in app_downloads.items():
        _write_app_assets(app_name, manifest, downloaded, repo_root)

    result = BuildResult(
        build=build_id,
        commit=metadata.commit,
        environment=metadata.environment,
        source=source,
    )
    record_path = repo_root / "coursesearch" / "static" / "searchapp" / "frontend_build.json"
    record_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.write_text(
        json.dumps(
            {
                "build": result.build,
                "commit": result.commit,
                "environment": result.environment,
                "source": result.source,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    logger.info("Saved deployed frontend build record to %s", record_path)
    logger.info(
        "Resolved frontend build %s; commit %s; environment %s; source %s",
        result.build,
        result.commit,
        result.environment,
        result.source,
    )
    return result


def emit_pipeline_variables(result: BuildResult) -> None:
    print(f"##vso[task.setvariable variable=FRONTEND_BUILD_ID_RESOLVED;isOutput=true]{result.build}")
    print(f"##vso[task.setvariable variable=FRONTEND_COMMIT_RESOLVED;isOutput=true]{result.commit}")


def write_pipeline_summary(result: BuildResult, summary_path: Path) -> None:
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(
        "# Frontend build deployed\n\n"
        f"- Build: `{result.build}`\n"
        f"- Commit: `{result.commit}`\n"
        f"- Environment: `{result.environment}`\n"
        f"- Source: `{result.source}`\n",
        encoding="utf-8",
    )
    print(f"##vso[task.uploadsummary]{summary_path}")


def _emit_error(message: str) -> None:
    escaped_message = message.replace("%", "%25").replace("\r", "%0D").replace("\n", "%0A").replace("]", "%5D")
    print(f"##vso[task.logissue type=error]{escaped_message}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--emit-pipeline-vars", action="store_true")
    parser.add_argument("--summary-file", type=Path)
    args = parser.parse_args()

    try:
        settings = FetchSettings.from_env()
        credential = DefaultAzureCredential()
        reader = AzureBlobReader(settings, credential)
        try:
            result = fetch_frontend_assets(settings, reader, Path(__file__).resolve().parents[1])
        finally:
            reader.close()
            credential.close()
    except (AzureError, ValidationError, FrontendFetchError) as exc:
        logger.error("Frontend asset fetch failed: %s", exc)
        _emit_error(str(exc))
        return 1

    if args.emit_pipeline_vars:
        emit_pipeline_variables(result)
    if args.summary_file:
        write_pipeline_summary(result, args.summary_file)
    return 0


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO, format="%(levelname)s: %(message)s")
    raise SystemExit(main())