#!/usr/bin/env python3
"""Durable, attempt-safe launcher for one blinded BMA-ARB run.

The provider wrapper is supplied after ``--``. It must append JSON objects to
``BMA_COST_EVENTS_PATH`` after every provider call. Each object must contain
non-negative ``cost_gbp``, ``input_tokens``, ``output_tokens`` and
``tool_calls`` values.
"""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import json
import os
import re
import signal
import subprocess
import sys
import time
import uuid
from pathlib import Path


COMMIT_RE = re.compile(r"^[0-9a-f]{40}$")
SHA_RE = re.compile(r"^[0-9a-f]{64}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")


def utc_now() -> str:
    return dt.datetime.now(dt.timezone.utc).isoformat().replace("+00:00", "Z")


def compact_utc() -> str:
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def atomic_write(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".tmp")
    with temporary.open("w", encoding="utf-8") as handle:
        json.dump(payload, handle, ensure_ascii=False, indent=2, sort_keys=True)
        handle.write("\n")
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def durable_append(path: Path, payload: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("a", encoding="utf-8") as handle:
        fcntl.flock(handle.fileno(), fcntl.LOCK_EX)
        handle.write(json.dumps(payload, ensure_ascii=False, sort_keys=True) + "\n")
        handle.flush()
        os.fsync(handle.fileno())
        fcntl.flock(handle.fileno(), fcntl.LOCK_UN)


def load_plan(path: Path, planned_run_id: str) -> dict:
    matches = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            row = json.loads(line)
            if row.get("planned_run_id") == planned_run_id:
                matches.append(row)
    if len(matches) != 1:
        raise ValueError(f"expected exactly one launch-plan row, found {len(matches)}")
    return matches[0]


def validate_provenance(args: argparse.Namespace) -> None:
    checks = [
        (COMMIT_RE.fullmatch(args.harness_commit), "--harness-commit must be 40 lowercase hex characters"),
        (SHA_RE.fullmatch(args.system_prompt_sha256), "--system-prompt-sha256 must be 64 lowercase hex characters"),
        (DIGEST_RE.fullmatch(args.tool_image_digest), "--tool-image-digest must be sha256:<64 lowercase hex>"),
        (bool(args.resolved_model_snapshot.strip()), "--resolved-model-snapshot must be non-empty"),
    ]
    for valid, message in checks:
        if not valid:
            raise ValueError(message)


def read_cost_events(path: Path, offset: int, totals: dict) -> int:
    if not path.exists():
        return offset
    with path.open("r", encoding="utf-8") as handle:
        handle.seek(offset)
        delta = {"cost_gbp": 0.0, "input_tokens": 0, "output_tokens": 0, "tool_calls": 0}
        while line := handle.readline():
            event = json.loads(line)
            required = ("cost_gbp", "input_tokens", "output_tokens", "tool_calls")
            if any(key not in event for key in required):
                raise ValueError("cost event missing required field")
            if (not isinstance(event["cost_gbp"], (int, float)) or isinstance(event["cost_gbp"], bool)
                    or event["cost_gbp"] < 0):
                raise ValueError("cost_gbp must be a non-negative number")
            for key in ("input_tokens", "output_tokens", "tool_calls"):
                if (not isinstance(event[key], int) or isinstance(event[key], bool) or event[key] < 0):
                    raise ValueError(f"{key} must be a non-negative integer")
            delta["cost_gbp"] += float(event["cost_gbp"])
            delta["input_tokens"] += event["input_tokens"]
            delta["output_tokens"] += event["output_tokens"]
            delta["tool_calls"] += event["tool_calls"]
        for key, value in delta.items():
            totals[key] += value
        return handle.tell()


def terminate_group(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    os.killpg(process.pid, signal.SIGTERM)
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(process.pid, signal.SIGKILL)
        process.wait(timeout=5)


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser()
    result.add_argument("--launch-plan", type=Path, required=True)
    result.add_argument("--planned-run-id", required=True)
    result.add_argument("--output-root", type=Path, required=True)
    result.add_argument("--ledger", type=Path, required=True)
    result.add_argument("--harness-commit", required=True)
    result.add_argument("--system-prompt-sha256", required=True)
    result.add_argument("--tool-image-digest", required=True)
    result.add_argument("--resolved-model-snapshot", required=True)
    result.add_argument("--max-seconds", type=float, default=8 * 60 * 60)
    result.add_argument("--max-cost-gbp", type=float, default=25.0)
    result.add_argument("--provider-timeout-seconds", type=int, default=600)
    result.add_argument("command", nargs=argparse.REMAINDER)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    if args.command and args.command[0] == "--":
        args.command = args.command[1:]
    if not args.command:
        raise ValueError("provider wrapper command is required after --")
    if args.max_seconds <= 0 or args.max_cost_gbp <= 0:
        raise ValueError("limits must be positive")
    validate_provenance(args)
    plan = load_plan(args.launch_plan, args.planned_run_id)

    attempt_id = f"{args.planned_run_id}--attempt-{compact_utc()}-{uuid.uuid4().hex[:8]}"
    attempt_dir = args.output_root / plan["model_code"] / plan["opaque_task_id"] / attempt_id
    attempt_dir.mkdir(parents=True, exist_ok=False)
    event_path = attempt_dir / "cost_events.jsonl"
    stdout_path = attempt_dir / "provider_stdout.log"
    stderr_path = attempt_dir / "provider_stderr.log"
    started = utc_now()
    initiation = {
        "event": "attempt_initiated", "planned_run_id": args.planned_run_id,
        "attempt_id": attempt_id, "opaque_task_id": plan["opaque_task_id"],
        "model_code": plan["model_code"], "started_at": started,
        "attempt_directory": str(attempt_dir),
    }
    atomic_write(attempt_dir / "attempt_initiated.json", initiation)
    durable_append(args.ledger, initiation)

    environment = os.environ.copy()
    environment.update({
        "BMA_ATTEMPT_ID": attempt_id,
        "BMA_PLANNED_RUN_ID": args.planned_run_id,
        "BMA_COST_EVENTS_PATH": str(event_path),
        "BMA_PROVIDER_CALL_TIMEOUT_SECONDS": str(args.provider_timeout_seconds),
        "BMA_ATTEMPT_OUTPUT_DIR": str(attempt_dir),
    })
    totals = {"cost_gbp": 0.0, "input_tokens": 0, "output_tokens": 0, "tool_calls": 0}
    status = "infrastructure_failure"
    detail = "provider process did not start"
    start_monotonic = time.monotonic()
    offset = 0
    with stdout_path.open("wb") as stdout, stderr_path.open("wb") as stderr:
        process = subprocess.Popen(args.command, stdout=stdout, stderr=stderr, env=environment, start_new_session=True)
        try:
            while process.poll() is None:
                time.sleep(0.1)
                try:
                    offset = read_cost_events(event_path, offset, totals)
                except (ValueError, json.JSONDecodeError) as error:
                    status, detail = "infrastructure_failure", f"invalid cost event: {error}"
                    terminate_group(process)
                    break
                if totals["cost_gbp"] >= args.max_cost_gbp:
                    status, detail = "budget_exhausted", "reported cumulative cost reached the configured cap"
                    terminate_group(process)
                    break
                if time.monotonic() - start_monotonic >= args.max_seconds:
                    status, detail = "time_exhausted", "wall-clock watchdog reached the configured cap"
                    terminate_group(process)
                    break
            else:
                pass
            try:
                offset = read_cost_events(event_path, offset, totals)
            except (ValueError, json.JSONDecodeError) as error:
                status, detail = "infrastructure_failure", f"invalid terminal cost event: {error}"
            if status == "infrastructure_failure" and detail == "provider process did not start":
                if process.returncode == 0:
                    status, detail = "completed", "provider wrapper exited successfully"
                else:
                    status, detail = "agent_failure", f"provider wrapper exited {process.returncode}"
        finally:
            terminate_group(process)

    finished = utc_now()
    record = {
        "planned_run_id": args.planned_run_id,
        "attempt_id": attempt_id,
        "opaque_task_id": plan["opaque_task_id"],
        "model_code": plan["model_code"],
        "harness_commit": args.harness_commit,
        "system_prompt_sha256": args.system_prompt_sha256,
        "tool_image_digest": args.tool_image_digest,
        "resolved_model_snapshot": args.resolved_model_snapshot,
        "run_status": status,
        "started_at": started,
        "finished_at": finished,
        "resources": {**totals, "wall_seconds": round(time.monotonic() - start_monotonic, 3)},
    }
    atomic_write(attempt_dir / "attempt_record.json", record)
    durable_append(args.ledger, {"event": "attempt_finalized", **record, "detail": detail})
    print(json.dumps(record, sort_keys=True))
    return 0 if status == "completed" else 2


if __name__ == "__main__":
    sys.exit(main())
