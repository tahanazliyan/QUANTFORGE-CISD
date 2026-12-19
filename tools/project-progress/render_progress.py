#!/usr/bin/env python3
"""Render the evidence-backed QUANTFORGE roadmap completion block into README.md."""
from __future__ import annotations
import argparse
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
MODEL_PATH = ROOT / "docs" / "00_CONTROL_CENTER" / "PROJECT_PROGRESS_MODEL.json"
README_PATH = ROOT / "README.md"
BEGIN = "<!-- BEGIN GENERATED PROJECT PROGRESS -->"
END = "<!-- END GENERATED PROJECT PROGRESS -->"
STATUSES = {"NOT_STARTED", "IN_PROGRESS", "BLOCKED", "VALIDATED"}
SHA_RE = re.compile(r"^[0-9a-f]{40}$")

def validate_model(model: dict) -> None:
    if model.get("model_version") != "0.1.0":
        raise ValueError("Unsupported progress model version.")
    stages = model.get("stages")
    if not isinstance(stages, list) or not stages:
        raise ValueError("Model must contain at least one stage.")
    if sum(s.get("weight", 0) for s in stages) != 100:
        raise ValueError("Stage weights must sum to 100.")
    stage_ids, gate_ids = set(), set()
    for stage in stages:
        sid = stage.get("id")
        if not sid or sid in stage_ids:
            raise ValueError(f"Missing or duplicate stage id: {sid!r}")
        stage_ids.add(sid)
        if not isinstance(stage.get("weight"), int) or stage["weight"] <= 0:
            raise ValueError(f"Stage {sid} must have a positive integer weight.")
        gates = stage.get("gates")
        if not isinstance(gates, list) or not gates:
            raise ValueError(f"Stage {sid} has no gates.")
        if sum(g.get("weight", 0) for g in gates) != 100:
            raise ValueError(f"Gate weights in stage {sid} must sum to 100.")
        for gate in gates:
            gid = gate.get("id")
            if not gid or gid in gate_ids:
                raise ValueError(f"Missing or duplicate gate id: {gid!r}")
            gate_ids.add(gid)
            if gate.get("status") not in STATUSES:
                raise ValueError(f"Invalid status for gate {gid}.")
            if not isinstance(gate.get("weight"), int) or gate["weight"] <= 0:
                raise ValueError(f"Gate {gid} must have a positive integer weight.")
            evidence = gate.get("evidence", [])
            if gate["status"] == "VALIDATED" and not evidence:
                raise ValueError(f"VALIDATED gate {gid} has no evidence.")
            for item in evidence:
                if not SHA_RE.fullmatch(item.get("tested_commit", "")):
                    raise ValueError(f"Evidence for {gid} has an invalid tested_commit.")
                if not item.get("source") or not item.get("marker"):
                    raise ValueError(f"Evidence for {gid} needs source and marker.")
    by_id = {stage["id"]: stage for stage in stages}
    for stage in stages:
        for dependency in stage.get("depends_on", []):
            if dependency not in by_id:
                raise ValueError(f"Stage {stage['id']} has unknown dependency {dependency}.")
            if any(g["status"] == "VALIDATED" for g in stage["gates"]) and not all(
                g["status"] == "VALIDATED" for g in by_id[dependency]["gates"]
            ):
                raise ValueError(f"Stage {stage['id']} cannot be fully VALIDATED before {dependency}.")

def stage_result(stage: dict) -> dict:
    gates = stage["gates"]
    earned = sum(g["weight"] for g in gates if g["status"] == "VALIDATED")
    if all(g["status"] == "VALIDATED" for g in gates):
        status = "VALIDATED"
    elif any(g["status"] in {"IN_PROGRESS", "VALIDATED"} for g in gates):
        status = "IN_PROGRESS"
    elif any(g["status"] == "BLOCKED" for g in gates):
        status = "BLOCKED"
    else:
        status = "NOT_STARTED"
    return {"percent": earned, "status": status, "contribution": stage["weight"] * earned / 100}

def calculate(model: dict) -> dict:
    validate_model(model)
    results = {s["id"]: stage_result(s) for s in model["stages"]}
    return {"overall": sum(results[s["id"]]["contribution"] for s in model["stages"]), "stages": results}

def render_block(model: dict) -> str:
    result = calculate(model)
    pct = result["overall"]
    filled = max(0, min(20, math.floor(pct / 5 + 0.5)))
    bar = "█" * filled + "░" * (20 - filled)
    lines = [
        BEGIN,
        f"> **{model['metric_name_fa']} ({model['metric_name']}): {pct:.1f}%**",
        f"> [{bar}]",
        "> فقط Gateهای VALIDATED با شواهد دارای Commit دقیق امتیاز می‌گیرند؛ IN_PROGRESS، BLOCKED و NOT_STARTED تا زمان عبور کامل از معیار پذیرش، سهم تکمیل ندارند.",
        "",
        "| مرحله | وزن نقشه‌راه | تکمیل Gateهای تأییدشده | وضعیت مرحله | سهم در شاخص کل |",
        "|---|---:|---:|---|---:|",
    ]
    for stage in model["stages"]:
        sr = result["stages"][stage["id"]]
        lines.append(f"| {stage['id']} — {stage['name_fa']} | {stage['weight']}% | {sr['percent']}% | {sr['status']} | {sr['contribution']:.1f}% |")
    lines.extend([
        "",
        f"> مدل: {model['model_version']} · وزن مراحل: 100% · مبنای شواهد اولیه: {model['source_snapshot_commit']}",
        "> این شاخص، میزان آمادگی استراتژی، سودآوری، صلاحیت انتشار یا مجوز معامله زنده را اندازه‌گیری نمی‌کند.",
        END,
    ])
    return "\n".join(lines)

def replace_block(readme: str, block: str) -> str:
    if readme.count(BEGIN) != 1 or readme.count(END) != 1:
        raise ValueError("README must contain exactly one generated-progress marker pair.")
    start = readme.index(BEGIN)
    finish = readme.index(END) + len(END)
    if finish < start:
        raise ValueError("README progress markers are out of order.")
    return readme[:start] + block + readme[finish:]

def main() -> int:
    parser = argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="Update the generated README block.")
    mode.add_argument("--check", action="store_true", help="Fail if README differs from the model.")
    args = parser.parse_args()
    try:
        model = json.loads(MODEL_PATH.read_text(encoding="utf-8"))
        validate_model(model)
        readme = README_PATH.read_text(encoding="utf-8")
        expected = replace_block(readme, render_block(model))
        if args.check:
            if expected != readme:
                print("PROJECT_PROGRESS_README_DRIFT")
                return 1
            print("PROJECT_PROGRESS_README_IN_SYNC")
            return 0
        README_PATH.write_text(expected, encoding="utf-8", newline="\n")
        print("PROJECT_PROGRESS_README_UPDATED")
        print(f"ENGINEERING_ROADMAP_COMPLETION_INDEX={calculate(model)['overall']:.1f}%")
        return 0
    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"PROJECT_PROGRESS_RENDER_FAILED: {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
