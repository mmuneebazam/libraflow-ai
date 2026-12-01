import tempfile
import unittest
from pathlib import Path

from libraflow import LLMClient, LibraFlowPipeline


ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_demo_pipeline_exports_all_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            pipeline = LibraFlowPipeline(LLMClient(api_key=None))
            catalog, notices, recommendations = pipeline.run(
                ROOT / "data" / "books.csv",
                ROOT / "data" / "loans.csv",
                Path(tmp),
            )
            self.assertEqual(len(catalog), 4)
            self.assertEqual(len(notices), 3)
            self.assertEqual(len(recommendations), 4)
            self.assertTrue((Path(tmp) / "catalog_enriched.json").is_file())
            self.assertTrue((Path(tmp) / "overdue_notices.csv").is_file())
            self.assertTrue((Path(tmp) / "library_report.html").is_file())


if __name__ == "__main__":
    unittest.main()
