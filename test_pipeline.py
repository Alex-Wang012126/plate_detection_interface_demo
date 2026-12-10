from __future__ import annotations

import json
import unittest
from pathlib import Path

from app import demo
from demo_cases import CASES
from pipeline import analyze_case


class DisplayTests(unittest.TestCase):
    def test_builtin_cases_only_reference_existing_assets(self) -> None:
        for key, case in CASES.items():
            with self.subTest(case=key):
                result = analyze_case(case)
                self.assertEqual(len(result.as_tuple()), 13)
                self.assertEqual(result.original, str(case.input_path))
                self.assertTrue(Path(result.original).is_file())
                for image_path in (result.detection, result.standardized, result.binary, result.segmentation):
                    if image_path is not None:
                        self.assertTrue(Path(image_path).is_file())
                report = json.loads(result.report_json)
                self.assertEqual(report["result_source"], "archived_project_result")
                self.assertEqual(report["is_forged"], case.is_forged)

    def test_missing_intermediate_images_are_not_fabricated(self) -> None:
        result = analyze_case(CASES["adhesive"])
        self.assertIsNone(result.detection)
        self.assertIsNone(result.binary)
        self.assertIsNone(result.segmentation)
        self.assertEqual(result.gallery, [])
        self.assertIn("不进行补算", result.segmentation_note)

    def test_gradio_app_builds(self) -> None:
        self.assertEqual(type(demo).__name__, "Blocks")


if __name__ == "__main__":
    unittest.main()
