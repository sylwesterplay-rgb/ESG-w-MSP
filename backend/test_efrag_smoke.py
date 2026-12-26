import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import efrag_smoke as smoke


class TestSmoke(unittest.TestCase):
    def test_exact_sample(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / smoke.SAMPLE
            data = b"synthetic sample"
            path.write_bytes(data)
            digest = hashlib.sha1(f"blob {len(data)}\0".encode() + data).hexdigest()
            with patch.multiple(smoke, SAMPLE_SIZE=len(data), SAMPLE_BLOB=digest):
                smoke.verify_sample(path)
                path.write_bytes(b"synthetic tamper")
                with self.assertRaises(ValueError):
                    smoke.verify_sample(path)

    def test_package_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            package = root / "taxonomy.zip"
            package.write_bytes(b"synthetic fixture")
            manifest = root / "manifest.json"
            record = {"release": smoke.RELEASE, "review_status": "HOLD", "packages": [
                {"name": package.name, "sha256": smoke.sha256(package)}]}
            manifest.write_text(json.dumps(record))
            with self.assertRaises(ValueError):
                smoke.verify_packages(manifest, root)
            record["review_status"] = "APPROVED"
            manifest.write_text(json.dumps(record))
            self.assertEqual(smoke.verify_packages(manifest, root), [package])
            package.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                smoke.verify_packages(manifest, root)

    def test_validation_gate(self):
        sections = [SimpleNamespace(stage=stage, isSkipped=False, hasErrors=lambda: False)
                    for stage in ("taxonomy", "workbook", "report", "xbrlJsonOutput", "package", "xbrlJson")]
        result = SimpleNamespace(conversionSuccessful=True, isXbrlValid=True, hasErrors=lambda: False, sections=sections)
        self.assertTrue(smoke.validate_result(result))
        sections[-1].isSkipped = True
        self.assertFalse(smoke.validate_result(result))
        sections[-1].isSkipped = False
        result.isXbrlValid = False
        self.assertFalse(smoke.validate_result(result))
        result.isXbrlValid = True
        result.hasErrors = lambda: True
        self.assertFalse(smoke.validate_result(result))


if __name__ == "__main__":
    unittest.main()
