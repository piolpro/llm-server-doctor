import unittest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from llm_server_doctor.core import finding

class DoctorTests(unittest.TestCase):
    def test_finding_shape(self):
        item = finding("X", "error", "message", "fix")
        self.assertEqual(item["severity"], "error")
        self.assertEqual(item["remediation"], "fix")

    def test_unreachable_is_error(self):
        from llm_server_doctor.core import check_models
        result = check_models("http://127.0.0.1:9/v1", timeout=1)
        self.assertFalse(result["ok"])
        self.assertEqual(result["findings"][0]["rule"], "LSD001")

if __name__ == "__main__":
    unittest.main()
