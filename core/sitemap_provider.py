from enum import (
    Enum,
)

import requests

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


class LocalSitemapProvider(SitemapProvider):
    def __init__(self, file_location: str):
        super().__init__(file_location=file_location)

    def get_sitemap_content(self):
        with open(self.file_location, "r") as f:
            content = f.read()
            return content


class AzureSitemapProvider(SitemapProvider):
    def __init__(self, file_location: str):
        super().__init__(file_location=file_location)

    def get_sitemap_content(self):
        response = requests.get(
            url=self.file_location,
            timeout=REQUEST_TIMEOUT,
        )
        return response.text
