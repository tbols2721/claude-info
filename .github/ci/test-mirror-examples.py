import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest

validate = runpy.run_path(str(Path(__file__).with_name("check-mirror-examples.py")))["validate"]

class BaselineTests(unittest.TestCase):
    def test_exact_example_only(self):
        with tempfile.TemporaryDirectory() as directory:
            root=Path(directory)
            snapshot=root/"snapshot"
            source=snapshot/"mirror"/"example.md"
            source.parent.mkdir(parents=True)
            source.write_bytes(b"public example\n")
            baseline=root/"baseline.json"
            report=root/"report.json"
            baseline.write_text(json.dumps([dict(path="mirror/example.md",rule="sample",line_sha256=hashlib.sha256(b"public example").hexdigest(),max_count=1)]))
            match=dict(File=str(source),RuleID="sample",StartLine=1,EndLine=1)
            report.write_text(json.dumps([match]))
            self.assertTrue(validate(snapshot,report,baseline))
            report.write_text(json.dumps([match,match]))
            self.assertFalse(validate(snapshot,report,baseline))
            report.write_text(json.dumps([match]))
            source.write_bytes(b"changed line\n")
            self.assertFalse(validate(snapshot,report,baseline))
            outside=snapshot/"source.py"
            outside.write_bytes(b"public example\n")
            match["File"]=str(outside)
            report.write_text(json.dumps([match]))
            self.assertFalse(validate(snapshot,report,baseline))
if __name__ == "__main__":
    unittest.main()
