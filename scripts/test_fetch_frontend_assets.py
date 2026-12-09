from __future__ import annotations

import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from azure.core.exceptions import ResourceNotFoundError
from pydantic import ValidationError

from scripts.fetch_frontend_assets import (
    AppAssets,
    BuildResult,
    FetchSettings,
    FrontendFetchError,
    emit_pipeline_variables,
    fetch_frontend_assets,
    resolve_build_id,
    write_pipeline_summary,
)

BUILD_ID = "1796805298744_09-Dec-0834"
COMMIT = "a" * 40


class FakeBlobReader:
    def __init__(self, blobs: dict[str, bytes]) -> None:
        self.blobs = blobs
        self.downloaded: list[str] = []

    def exists(self, blob_name: str) -> bool:
        return blob_name in self.blobs

    def download(self, blob_name: str) -> bytes:
        self.downloaded.append(blob_name)
        try:
            return self.blobs[blob_name]
        except KeyError as exc:
            raise ResourceNotFoundError(message=f"missing {blob_name}") from exc


class FetchFrontendAssetsTests(TestCase):
    def setUp(self) -> None:
        self.settings = FetchSettings(
            storage_account="frontendsa",
            storage_container="frontend",
            target_environment="preprod",
        )
        self.blobs = self.make_blobs()
        self.reader = FakeBlobReader(self.blobs)
        self.temp_dir = tempfile.TemporaryDirectory()
        self.repo_root = Path(self.temp_dir.name)

    def tearDown(self) -> None:
        self.temp_dir.cleanup()

    @staticmethod
    def make_blobs() -> dict[str, bytes]:
        blobs: dict[str, bytes] = {
            f"{BUILD_ID}/_complete": b"",
            f"{BUILD_ID}/build.json": json.dumps(
                {
                    "build": BUILD_ID,
                    "environment": "preprod",
                    "commit": COMMIT,
                    "pipeline_run": "run-123",
                    "built_at": "2026-12-09T15:00:00Z",
                }
            ).encode(),
        }
        for app_name, js_name, css_name in (
            ("main", "index-main.js", "index-main.css"),
            ("search-only", "index-search.js", "index-search.css"),
        ):
            blobs[f"{BUILD_ID}/{app_name}/assets.json"] = json.dumps(
                {"js": f"/assets/{js_name}", "css": f"/assets/{css_name}"}
            ).encode()
            blobs[f"{BUILD_ID}/{app_name}/assets/{js_name}"] = f"{app_name} js".encode()
            blobs[f"{BUILD_ID}/{app_name}/assets/{css_name}"] = f"{app_name} css".encode()
        return blobs

    def test_pinned_build_is_used_exactly_and_recorded(self) -> None:
        self.settings = self.settings.model_copy(update={"build_id": BUILD_ID})
        result = fetch_frontend_assets(self.settings, self.reader, self.repo_root)

        self.assertEqual(result.source, "pinned")
        self.assertNotIn("releases/latest.json", self.reader.downloaded)
        record = json.loads(
            (self.repo_root / "coursesearch/static/searchapp/frontend_build.json").read_text()
        )
        self.assertEqual(record, {
            "build": BUILD_ID,
            "commit": COMMIT,
            "environment": "preprod",
            "source": "pinned",
        })

    def test_latest_pointer_resolves_and_saves_assets_under_contract_paths(self) -> None:
        self.blobs["releases/latest.json"] = json.dumps({"build": BUILD_ID}).encode()

        result = fetch_frontend_assets(self.settings, self.reader, self.repo_root)

        self.assertEqual(result.source, "latest")
        self.assertEqual(
            (self.repo_root / "coursesearch/static/searchapp/main/assets/index-main.js").read_bytes(),
            b"main js",
        )
        self.assertTrue(
            (self.repo_root / "coursesearch/static/searchapp/search-only/assets.json").is_file()
        )

    def test_blank_build_id_is_treated_as_latest(self) -> None:
        self.blobs["releases/latest.json"] = json.dumps({"build": BUILD_ID}).encode()
        settings = FetchSettings(
            storage_account="frontendsa",
            storage_container="frontend",
            target_environment="preprod",
            build_id="   ",
        )

        build_id, source = resolve_build_id(settings, self.reader)

        self.assertEqual((build_id, source), (BUILD_ID, "latest"))

    def test_invalid_build_id_fails_before_download(self) -> None:
        settings = self.settings.model_copy(update={"build_id": "../../latest"})

        with self.assertRaisesRegex(FrontendFetchError, "Invalid frontend build ID"):
            fetch_frontend_assets(settings, self.reader, self.repo_root)

        self.assertEqual(self.reader.downloaded, [])

    def test_missing_completion_marker_fails_without_writing(self) -> None:
        self.blobs.pop(f"{BUILD_ID}/_complete")
        destination = self.repo_root / "coursesearch/static/searchapp/main"
        destination.mkdir(parents=True)
        old_file = destination / "old.js"
        old_file.write_text("old")

        with self.assertRaisesRegex(FrontendFetchError, "incomplete"):
            fetch_frontend_assets(self.settings.model_copy(update={"build_id": BUILD_ID}), self.reader, self.repo_root)

        self.assertEqual(old_file.read_text(), "old")

    def test_environment_mismatch_fails_without_writing(self) -> None:
        metadata_path = f"{BUILD_ID}/build.json"
        metadata = json.loads(self.blobs[metadata_path])
        metadata["environment"] = "prod"
        self.blobs[metadata_path] = json.dumps(metadata).encode()

        with self.assertRaisesRegex(FrontendFetchError, "target is 'preprod'.*metadata says 'prod'"):
            fetch_frontend_assets(self.settings.model_copy(update={"build_id": BUILD_ID}), self.reader, self.repo_root)

        self.assertFalse((self.repo_root / "coursesearch/static/searchapp").exists())

    def test_metadata_build_and_expected_commit_mismatches_fail(self) -> None:
        metadata_path = f"{BUILD_ID}/build.json"
        metadata = json.loads(self.blobs[metadata_path])
        metadata["build"] = "1796805298745_09-Dec-0834"
        self.blobs[metadata_path] = json.dumps(metadata).encode()
        with self.assertRaisesRegex(FrontendFetchError, "Build metadata ID mismatch"):
            fetch_frontend_assets(self.settings.model_copy(update={"build_id": BUILD_ID}), self.reader, self.repo_root)

        metadata["build"] = BUILD_ID
        self.blobs[metadata_path] = json.dumps(metadata).encode()
        settings = self.settings.model_copy(update={"build_id": BUILD_ID, "expected_commit": "b" * 40})
        with self.assertRaisesRegex(FrontendFetchError, "Frontend commit mismatch"):
            fetch_frontend_assets(settings, self.reader, self.repo_root)

    def test_missing_manifest_key_and_missing_asset_blob_fail_before_writes(self) -> None:
        manifest_path = f"{BUILD_ID}/main/assets.json"
        original_manifest = self.blobs[manifest_path]
        self.blobs[manifest_path] = json.dumps({"js": "/assets/index.js"}).encode()
        with self.assertRaises(FrontendFetchError):
            fetch_frontend_assets(self.settings.model_copy(update={"build_id": BUILD_ID}), self.reader, self.repo_root)
        self.assertFalse((self.repo_root / "coursesearch/static/searchapp").exists())

        self.blobs[manifest_path] = original_manifest
        self.blobs.pop(f"{BUILD_ID}/main/assets/index-main.css")
        with self.assertRaisesRegex(FrontendFetchError, "Could not download required blob"):
            fetch_frontend_assets(self.settings.model_copy(update={"build_id": BUILD_ID}), self.reader, self.repo_root)
        self.assertFalse((self.repo_root / "coursesearch/static/searchapp").exists())

    def test_asset_path_traversal_is_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            AppAssets(js="/assets/../outside.js", css="/assets/style.css")

    def test_success_clears_old_assets_and_emits_pipeline_variables(self) -> None:
        self.settings = self.settings.model_copy(update={"build_id": BUILD_ID})
        destination = self.repo_root / "coursesearch/static/searchapp/main/assets"
        destination.mkdir(parents=True)
        stale = destination / "stale.css"
        stale.write_text("stale")
        retained = destination / "icon.svg"
        retained.write_text("keep")

        result = fetch_frontend_assets(self.settings, self.reader, self.repo_root)

        self.assertFalse(stale.exists())
        self.assertTrue(retained.exists())
        with patch("builtins.print") as output:
            emit_pipeline_variables(result)
        self.assertEqual(output.call_count, 2)
        self.assertIn("FRONTEND_BUILD_ID_RESOLVED", output.call_args_list[0].args[0])
        self.assertIn("FRONTEND_COMMIT_RESOLVED", output.call_args_list[1].args[0])

    def test_environment_settings_are_read_from_documented_names(self) -> None:
        environment = {
            "FRONTEND_STORAGE_ACCOUNT": "frontendsa",
            "FRONTEND_STORAGE_CONTAINER": "frontend",
            "FRONTEND_TARGET_ENVIRONMENT": "preprod",
            "FRONTEND_BUILD_ID": " ",
            "FRONTEND_EXPECTED_COMMIT": " ",
        }
        with patch.dict("os.environ", environment, clear=True):
            settings = FetchSettings.from_env()

        self.assertEqual(settings.build_id, "")
        self.assertEqual(settings.expected_commit, "")

    def test_invalid_azure_storage_names_are_rejected(self) -> None:
        with self.assertRaises(ValidationError):
            FetchSettings(
                storage_account="1rontendsa",
                storage_container="frontend",
                target_environment="preprod",
            )
        with self.assertRaises(ValidationError):
            FetchSettings(
                storage_account="frontendsa",
                storage_container="front--end",
                target_environment="preprod",
            )

    def test_invalid_build_id_from_latest_pointer_fails(self) -> None:
        self.blobs["releases/latest.json"] = b'{"build":"bad/id"}'

        with self.assertRaisesRegex(FrontendFetchError, "invalid JSON or metadata"):
            resolve_build_id(self.settings, self.reader)


class PipelineSummaryTests(TestCase):
    def test_pipeline_variables_are_limited_to_validated_identifiers(self) -> None:
        result = BuildResult(
            build=BUILD_ID,
            commit=COMMIT,
            environment="preprod",
            source="pinned",
        )
        with patch("builtins.print") as output:
            emit_pipeline_variables(result)

        self.assertEqual(output.call_count, 2)

    def test_pipeline_summary_contains_resolved_build_details(self) -> None:
        result = BuildResult(
            build=BUILD_ID,
            commit=COMMIT,
            environment="preprod",
            source="latest",
        )
        with tempfile.TemporaryDirectory() as temp_dir:
            summary_path = Path(temp_dir) / "summary.md"
            with patch("builtins.print") as output:
                write_pipeline_summary(result, summary_path)

            summary = summary_path.read_text()

        self.assertIn(BUILD_ID, summary)
        self.assertIn(COMMIT, summary)
        self.assertIn("preprod", summary)
        output.assert_called_once()