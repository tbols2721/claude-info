"""Allow only preexisting documented example matches with exact line hashes.

No matched content is printed; extra occurrences and changed lines fail closed.
"""
from collections import Counter
import hashlib
import json
from pathlib import Path
import sys

def validate(snapshot, report, baseline):
    snapshot = snapshot.resolve()
    permitted = Counter()
    for entry in json.loads(baseline.read_text()):
        path, rule, digest = entry["path"], entry["rule"], entry["line_sha256"]
        if not path.startswith("mirror/") or entry["max_count"] < 1:
            raise ValueError("Invalid baseline")
        key = (path, rule, digest)
        if key in permitted:
            raise ValueError("Duplicate baseline entry")
        permitted[key] = entry["max_count"]
    seen = Counter()
    for match in json.loads(report.read_text()):
        path = Path(match["File"])
        if not path.is_absolute():
            path = snapshot / path
        rel = path.resolve().relative_to(snapshot).as_posix()
        start, end = match["StartLine"], match["EndLine"]
        lines = path.read_bytes().splitlines()
        if not 1 <= start <= end <= len(lines):
            raise ValueError("Invalid scanner location")
        digest = hashlib.sha256(b"\n".join(lines[start-1:end])).hexdigest()
        seen[(rel, match["RuleID"], digest)] += 1
    if seen - permitted:
        print(f"{sum((seen-permitted).values())} unexpected scanner findings (redacted)")
        return False
    print(f"{sum(seen.values())} exact preexisting mirrored example matches; no new findings")
    return True

if __name__ == "__main__":
    sys.exit(0 if validate(*map(Path,sys.argv[1:])) else 1)
