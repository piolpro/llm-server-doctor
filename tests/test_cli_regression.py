from contextlib import redirect_stdout
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from unittest.mock import patch
from llm_server_doctor.cli import main

class ShapeTests(unittest.TestCase):
    def test_wrong_json_roots_report_model_list_failure(self):
        for body in [[], None, "models", False]:
            with self.subTest(body=body), patch("llm_server_doctor.core.fetch_json",
                    return_value={"ok": True, "json": body}), redirect_stdout(io.StringIO()) as out:
                self.assertEqual(main(["models", "http://localhost/v1"]), 1)
                self.assertEqual(json.loads(out.getvalue())["findings"][0]["rule"], "LSD002")
