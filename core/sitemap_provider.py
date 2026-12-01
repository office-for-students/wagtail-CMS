import re
from enum import (
    Enum,
)
from urllib.parse import (
    unquote,
    urlparse,
)

import requests
from azure.storage.blob import ContainerClient
from pathlib import (
    Path,
    PurePosixPath,
)

from CMS.settings.base import (
    STORAGE_ACCOUNT_NAME,
    STORAGEKEY,
)

# (connect, read) seconds; stops a slow upstream from hanging a request worker indefinitely.
REQUEST_TIMEOUT = (3.05, 10)


class SitemapProviderType(Enum):
    LOCAL = "LOCAL"
    AZURE = "AZURE"


def create_sitemap_provider(provider_type: SitemapProviderType, file_location: str):
    match provider_type:
        case SitemapProviderType.LOCAL.value:
            return LocalSitemapProvider(file_location=file_location)
        case SitemapProviderType.AZURE.value:
            return AzureSitemapProvider(file_location=file_location)
        case _:
            raise ValueError(f"Unknown provider type: {provider_type}")


class SitemapProvider:
    def __init__(self, file_location):
        self.file_location = file_location

    def get_sitemap_content(self):
        raise NotImplementedError()

    def get_sitemap_ids(self) -> list[int]:
        raise NotImplementedError()


class LocalSitemapProvider(SitemapProvider):
    def __init__(self, file_location: str):
        super().__init__(file_location=file_location)

    def get_sitemap_content(self):
        with open(self.file_location, "r") as f:
            content = f.read()
            return content

    def get_sitemap_ids(self) -> list[int]:
        """Return sorted IDs of paginated sitemaps, e.g. courses_1.xml -> 1."""
        path = Path(self.file_location)
        pattern = re.compile(
            rf"^{re.escape(path.stem)}_(\d+){re.escape(path.suffix)}$",
        )

        ids = []
        for file in path.parent.iterdir():
            match = pattern.match(file.name)
            if match:
                ids.append(int(match.group(1)))

        return sorted(ids)


class AzureSitemapProvider(SitemapProvider):
    def __init__(self, file_location: str):
        super().__init__(file_location=file_location)

    def get_sitemap_content(self):
        response = requests.get(
            url=self.file_location,
            timeout=REQUEST_TIMEOUT,
        )
        return response.text

    def get_sitemap_ids(self) -> list[int]:
        """Return sorted IDs of paginated sitemaps, e.g. courses_1.xml, courses_2.xml -> [1, 2]."""
        parsed = urlparse(self.file_location)

        # https://<account>.blob.core.windows.net/<container>/<blob path>
        container, _, blob_path = parsed.path.lstrip("/").partition("/")
        blob = PurePosixPath(unquote(blob_path))

        account_url = f"{parsed.scheme}://{parsed.netloc}"

        prefix = "" if str(blob.parent) == "." else f"{blob.parent}/"
        pattern = re.compile(
            rf"{re.escape(prefix)}{re.escape(blob.stem)}_(\d+){re.escape(blob.suffix)}",
        )

        container_client = ContainerClient(
            account_url=account_url,
            container_name=container,
            credential={
                "account_name": STORAGE_ACCOUNT_NAME,
                "account_key": STORAGEKEY,
            },
        )

        ids = []
        for item in container_client.list_blobs(
                name_starts_with=f"{prefix}{blob.stem}_",
        ):
            match = pattern.fullmatch(item.name)
            if match:
                ids.append(int(match.group(1)))

        return sorted(ids)
