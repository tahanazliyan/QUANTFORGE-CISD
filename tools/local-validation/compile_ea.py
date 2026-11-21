#!/usr/bin/env python3
"""Local MetaEditor compile runner for QUANTFORGE-CISD. No trading is initiated."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, json, os, re, shutil, subprocess, time
from pathlib import Path

DEFAULT_SOURCE = Path("QUANTFORGE_CISD.mq5")

def now_utc():
    return dt.datetime.now(dt.timezone.utc).isoformat()

def run(command, timeout):
    p = subprocess.run(command, capture_output=True, text=True, errors="replace", timeout=timeout, shell=False)
    return p.returncode, (p.stdout or "") + (p.stderr or "")

def find_editor(explicit):
    candidates = []
    if explicit:
        candidates.append(Path(explicit).expanduser())
    for key in ("QUANTFORGE_METAEDITOR", "METAEDITOR64"):
        if os.environ.get(key):
            candidates.append(Path(os.environ[key]).expanduser())
    for root in (Path(os.environ.get("ProgramFiles", r"C:\Program Files")),
                 Path(os.environ.get("ProgramFiles(x86)", r"C:\Program Files (x86)"))):
        candidates += [root / "MetaTrader 5" / "metaeditor64.exe", root / "MetaTrader 5" / "metaeditor.exe"]
    appdata = Path(os.environ.get("APPDATA", ""))
    if appdata.is_dir():
        candidates += list(appdata.glob("MetaQuotes/Terminal/*/metaeditor64.exe"))
    for path in candidates:
        if path.is_file() and path.name.lower().startswith("metaeditor"):
            return path.resolve()
    return None

def git(repo, *args):
    exe = shutil.which("git")
    if not exe:
        return None
    try:
        code, output = run([exe, "-C", str(repo), *args], 20)
        return output.strip() if code == 0 else None
    except Exception:
        return None

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", required=True)
    parser.add_argument("--metaeditor")
    parser.add_argument("--source", default=str(DEFAULT_SOURCE))
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()
    repo = Path(args.repo).expanduser().resolve()
    source = (repo / args.source).resolve()
    root = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "QUANTFORGE-CISD" / "validation"
    root.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now().strftime("%Y%m%d_%H%M%S")
    log_path, report_path = root / f"metaeditor_{stamp}.log", root / f"compile_{stamp}.json"
    report = {
        "schema_version":"1.0", "started_at_utc":now_utc(), "repository":str(repo),
        "branch":git(repo,"branch","--show-current"), "commit":git(repo,"rev-parse","HEAD"),
        "source":str(source), "source_sha256":None, "metaeditor":None,
        "compiler_exit_code":None, "status":"NOT_STARTED", "log_path":str(log_path), "findings":[]
    }
    if not (repo / ".git").exists():
        report["status"]="BLOCKED_INVALID_REPOSITORY"
        report["findings"].append("The supplied path is not a Git working tree.")
    elif not source.is_file():
        report["status"]="BLOCKED_SOURCE_NOT_CREATED"
        report["findings"].append("The EA entry-point source file has not yet been created.")
    else:
        report["source_sha256"]=hashlib.sha256(source.read_bytes()).hexdigest()
        editor=find_editor(args.metaeditor)
        if editor is None:
            report["status"]="BLOCKED_METAEDITOR_NOT_FOUND"
            report["findings"].append("Set QUANTFORGE_METAEDITOR or pass --metaeditor.")
        else:
            report["metaeditor"]=str(editor)
            try:
                code, output=run([str(editor), f"/compile:{source}", f"/log:{log_path}"], args.timeout)
                report["compiler_exit_code"]=code
                if output.strip():
                    log_path.with_suffix(".process.log").write_text(output,encoding="utf-8")
                time.sleep(1)
                log=log_path.read_text(encoding="utf-8",errors="replace") if log_path.exists() else output
                report["log_sha256"]=hashlib.sha256(log.encode("utf-8")).hexdigest()
                report["log_tail"]=log[-10000:]
                zero_errors=bool(re.search(r"\b0\s+errors?\b",log,re.I))
                if code==0 and zero_errors:
                    report["status"]="COMPILE_PASSED"
                elif re.search(r"\berror\b",log,re.I):
                    report["status"]="COMPILE_FAILED"
                else:
                    report["status"]="COMPILE_INDETERMINATE"
                    report["findings"].append("No conclusive compiler summary was found in the MetaEditor log.")
            except subprocess.TimeoutExpired:
                report["status"]="BLOCKED_COMPILER_TIMEOUT"
                report["findings"].append(f"MetaEditor exceeded {args.timeout} seconds.")
            except Exception as exc:
                report["status"]="RUNNER_ERROR"
                report["findings"].append(type(exc).__name__ + ": " + str(exc))
    report["finished_at_utc"]=now_utc()
    report_path.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    print("REPORT_FILE=" + str(report_path))
    print("LOG_FILE=" + str(log_path))
    # Stable process exit contract for the PowerShell orchestrator:
    # 0 = passed, 1 = actual compile failure, 2 = blocked prerequisite,
    # 3 = indeterminate compiler result, 4 = runner/internal error.
    status = report["status"]
    if status == "COMPILE_PASSED":
        return 0
    if status == "COMPILE_FAILED":
        return 1
    if status.startswith("BLOCKED_"):
        return 2
    if status == "COMPILE_INDETERMINATE":
        return 3
    return 4

if __name__=="__main__":
    raise SystemExit(main())
