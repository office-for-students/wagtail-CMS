"""Render the manifest-selected frontend files as Django static URLs."""

from __future__ import annotations

import logging
from pathlib import Path
from typing import cast

from django.contrib.staticfiles import finders  # type: ignore[import-untyped]
from django.template import Library  # type: ignore[import-untyped]
from django.templatetags.static import static  # type: ignore[import-untyped]
from django.utils.html import format_html  # type: ignore[import-untyped]
from pydantic import ValidationError

from scripts.fetch_frontend_assets import APP_NAMES, AppAssets

logger = logging.getLogger(__name__)
register = Library()


def frontend_assets(app_name: str) -> str:
    """Render an allow-listed app manifest; omit tags when no build is staged."""
    if app_name not in APP_NAMES:
        logger.warning("Unknown frontend app requested in template: %s", app_name)
        return ""

    manifest_path = finders.find(f"searchapp/{app_name}/assets.json")
    if not manifest_path:
        logger.warning("Frontend manifest is not available for app %s", app_name)
        return ""

    try:
        manifest = AppAssets.model_validate_json(Path(manifest_path).read_bytes())
    except (OSError, ValidationError) as exc:
        logger.warning("Frontend manifest for app %s is invalid: %s", app_name, exc)
        return ""

    js_url = static(f"searchapp/{app_name}/{manifest.js.lstrip('/')}")
    css_url = static(f"searchapp/{app_name}/{manifest.css.lstrip('/')}")
    return cast(
        str,
        format_html(
            '<script type="module" crossorigin src="{}"></script>\n'
            '<link rel="stylesheet" crossorigin href="{}"/>',
            js_url,
            css_url,
        ),
    )


register.simple_tag(frontend_assets)