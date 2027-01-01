from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
GUARD = ROOT / "runner_blinded/guarded_runner.py"


class GuardedRunnerTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.base = Path(self.temp.name)
        self.plan = self.base / "plan.jsonl"
        self.plan.write_text(json.dumps({
            "planned_run_id": "2026-12-TEST-S26-12-001",
            "model_code": "TEST", "opaque_task_id": "S26-12-001"
        }) + "\n", encoding="utf-8")

    def tearDown(self):
        self.temp.cleanup()

    def command(self, child: str, *extra: str):
        return [
            sys.executable, str(GUARD), "--launch-plan", str(self.plan),
            "--planned-run-id", "2026-12-TEST-S26-12-001",
            "--output-root", str(self.base / "runs"), "--ledger", str(self.base / "ledger.jsonl"),
            "--harness-commit", "a" * 40, "--system-prompt-sha256", "b" * 64,
            "--tool-image-digest", "sha256:" + "c" * 64,
            "--resolved-model-snapshot", "test-snapshot", *extra,
            "--", sys.executable, "-c", child,
        ]

    def records(self):
        return [json.loads(line) for line in (self.base / "ledger.jsonl").read_text().splitlines()]

    def assert_pid_stopped(self, pid_path):
        pid = int(Path(pid_path).read_text())
        deadline = time.time() + 2
        while time.time() < deadline:
            try:
                os.kill(pid, 0)
            except OSError:
                return
            time.sleep(0.05)
        self.fail(f"child process {pid} remained alive")

    def test_retries_have_unique_attempts_and_paths(self):
        first = subprocess.run(self.command("pass"), capture_output=True, text=True, timeout=10)
        second = subprocess.run(self.command("pass"), capture_output=True, text=True, timeout=10)
        self.assertEqual(first.returncode, 0)
        self.assertEqual(second.returncode, 0)
        initiated = [row for row in self.records() if row["event"] == "attempt_initiated"]
        self.assertEqual(len(initiated), 2)
        self.assertNotEqual(initiated[0]["attempt_id"], initiated[1]["attempt_id"])
        self.assertNotEqual(initiated[0]["attempt_directory"], initiated[1]["attempt_directory"])

    def test_wall_clock_cap_terminates_child(self):
        pid_path = self.base / "child.pid"
        result = subprocess.run(self.command(f"import os,time; open({str(pid_path)!r},'w').write(str(os.getpid())); time.sleep(5)", "--max-seconds", "0.2"), capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual([row for row in self.records() if row["event"] == "attempt_finalized"][0]["run_status"], "time_exhausted")
        self.assert_pid_stopped(pid_path)

    def test_reported_cost_cap_terminates_child(self):
        pid_path = self.base / "child.pid"
        child = f"import json,os,time; open({str(pid_path)!r},'w').write(str(os.getpid())); open(os.environ['BMA_COST_EVENTS_PATH'],'w').write(json.dumps({{'cost_gbp':1,'input_tokens':1,'output_tokens':1,'tool_calls':1}})+'\\n'); time.sleep(5)"
        result = subprocess.run(self.command(child, "--max-cost-gbp", "0.5"), capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual([row for row in self.records() if row["event"] == "attempt_finalized"][0]["run_status"], "budget_exhausted")
        self.assert_pid_stopped(pid_path)

    def test_fractional_token_counts_are_rejected(self):
        child = "import json,os; open(os.environ['BMA_COST_EVENTS_PATH'],'w').write(json.dumps({'cost_gbp':0.1,'input_tokens':1.5,'output_tokens':1,'tool_calls':1})+'\\n')"
        result = subprocess.run(self.command(child), capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 2)
        self.assertEqual([row for row in self.records() if row["event"] == "attempt_finalized"][0]["run_status"], "infrastructure_failure")

    def test_invalid_provenance_fails_before_ledger(self):
        command = self.command("pass")
        command[command.index("a" * 40)] = "bad"
        result = subprocess.run(command, capture_output=True, text=True, timeout=10)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse((self.base / "ledger.jsonl").exists())


if __name__ == "__main__":
    unittest.main()
