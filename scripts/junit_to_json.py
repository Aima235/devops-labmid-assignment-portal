import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
import xml.etree.ElementTree as ET


xml_file = Path("pytest-results.xml")
json_file = Path("report.json")

tests = []

if xml_file.exists():
    root = ET.parse(xml_file).getroot()

    for case in root.iter("testcase"):
        outcome = "passed"

        if case.find("failure") is not None or case.find("error") is not None:
            outcome = "failed"
        elif case.find("skipped") is not None:
            outcome = "skipped"

        tests.append({
            "name": case.get("name", "unnamed test"),
            "classname": case.get("classname", ""),
            "outcome": outcome
        })

passed = sum(t["outcome"] == "passed" for t in tests)
failed = sum(t["outcome"] == "failed" for t in tests)
skipped = sum(t["outcome"] == "skipped" for t in tests)
total = len(tests)

try:
    repository = subprocess.check_output(
        ["git", "config", "--get", "remote.origin.url"],
        text=True
    ).strip()
except Exception:
    repository = "unknown"

try:
    commit_sha = subprocess.check_output(
        ["git", "rev-parse", "HEAD"],
        text=True
    ).strip()
except Exception:
    commit_sha = "unknown"

report = {
    "repository": repository,
    "branch": os.environ.get("BRANCH_NAME", "main"),
    "commit_sha": commit_sha,
    "pipeline_run_id": os.environ.get("BUILD_TAG", "local-run"),
    "timestamp": datetime.now(timezone.utc).isoformat(),
    "tests": tests,
    "summary": {
        "total": total,
        "passed": passed,
        "failed": failed,
        "skipped": skipped,
        "overall_status": (
            "passed" if total > 0 and failed == 0 else "failed"
        )
    }
}

json_file.write_text(json.dumps(report, indent=4), encoding="utf-8")

print(json.dumps(report, indent=4))