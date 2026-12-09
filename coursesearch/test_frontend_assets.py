from __future__ import annotations

import json
import tempfile
from pathlib import Path
from unittest import TestCase
from unittest.mock import patch

from django.template import Context, Engine  # type: ignore[import-untyped]


class FrontendAssetsTemplateTagTests(TestCase):
    def render_tag(self, app_name: str) -> str:
        engine = Engine(libraries={"frontend_assets": "coursesearch.templatetags.frontend_assets"})
        template = engine.from_string(f'{{% load frontend_assets %}}{{% frontend_assets "{app_name}" %}}')
        return str(template.render(Context()))

    def test_manifest_paths_are_rendered_as_static_tags(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            manifest_path = Path(temp_dir) / "assets.json"
            manifest_path.write_text(
                json.dumps({"js": "/assets/index-main.js", "css": "/assets/index-main.css"})
            )
            with (
                patch("coursesearch.templatetags.frontend_assets.finders.find", return_value=str(manifest_path)),
                patch(
                    "coursesearch.templatetags.frontend_assets.static",
                    side_effect=lambda path: f"/static/{path}",
                ),
            ):
                rendered = self.render_tag("main")

        self.assertIn('src="/static/searchapp/main/assets/index-main.js"', rendered)
        self.assertIn('href="/static/searchapp/main/assets/index-main.css"', rendered)
        self.assertIn('type="module" crossorigin', rendered)

    def test_missing_invalid_or_unapproved_manifests_render_nothing(self) -> None:
        with patch("coursesearch.templatetags.frontend_assets.finders.find", return_value=None):
            self.assertEqual(self.render_tag("main"), "")

        with tempfile.TemporaryDirectory() as temp_dir:
            manifest_path = Path(temp_dir) / "assets.json"
            manifest_path.write_text('{"js":"/assets/../bad.js","css":"/assets/style.css"}')
            with patch("coursesearch.templatetags.frontend_assets.finders.find", return_value=str(manifest_path)):
                self.assertEqual(self.render_tag("main"), "")

        with patch("coursesearch.templatetags.frontend_assets.finders.find") as find_manifest:
            self.assertEqual(self.render_tag("unknown"), "")
            find_manifest.assert_not_called()