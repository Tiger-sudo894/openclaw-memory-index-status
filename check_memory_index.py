#!/usr/bin/env python3
import json
import os
import shutil
import subprocess
import sys


OPENCLAW = os.environ.get("OPENCLAW_BIN") or shutil.which("openclaw") or "/home/claw/.npm-global/bin/openclaw"
AGENT_ORDER = [
    agent.strip()
    for agent in os.environ.get("AGENT_ORDER", "main,mining-bee,trading-bee,linkedin-bee").split(",")
    if agent.strip()
]


def load_status():
    result = subprocess.run(
        [OPENCLAW, "memory", "status", "--json"],
        check=True,
        capture_output=True,
        text=True,
    )
    return json.loads(result.stdout)


def count_scan_issues(item):
    scan = item.get("scan") or {}
    count = len(scan.get("issues") or [])
    for source in scan.get("sources") or []:
        count += len(source.get("issues") or [])
    return count


def remaining_files(item):
    status = item.get("status") or {}
    scan = item.get("scan") or {}
    total = scan.get("totalFiles")
    indexed = status.get("files") or 0
    if isinstance(total, int):
        return max(total - indexed, 0)
    return 0 if not status.get("dirty") else "unknown"


def format_report(items):
    by_agent = {item.get("agentId"): item for item in items}
    lines = ["Current memory index status:", ""]

    for agent in AGENT_ORDER:
        item = by_agent.get(agent)
        if not item:
            lines.append(f"{agent}: unavailable")
            continue
        status = item.get("status") or {}
        lines.append(
            f"{agent}: {status.get('files', 0)} files embedded/indexed, "
            f"{status.get('chunks', 0)} chunks, {remaining_files(item)} remaining"
        )

    lines.extend(["", "All agents report:", ""])

    dirty_values = []
    identity_values = []
    providers = []
    models = []
    issue_count = 0

    for agent in AGENT_ORDER:
        item = by_agent.get(agent)
        if not item:
            issue_count += 1
            continue
        status = item.get("status") or {}
        custom = status.get("custom") or {}
        identity = custom.get("indexIdentity") or {}
        dirty_values.append(bool(status.get("dirty")))
        identity_values.append(identity.get("status") or "unknown")
        providers.append(status.get("provider") or status.get("requestedProvider") or "unknown")
        models.append(status.get("model") or status.get("requestedModel") or "unknown")
        issue_count += count_scan_issues(item)

    dirty = "false" if dirty_values and not any(dirty_values) else "true"
    identity = "valid" if identity_values and all(v == "valid" for v in identity_values) else ", ".join(sorted(set(identity_values)))
    scan_issues = "none" if issue_count == 0 else str(issue_count)
    provider = providers[0] if providers and all(v == providers[0] for v in providers) else ", ".join(sorted(set(providers)))
    model = models[0] if models and all(v == models[0] for v in models) else ", ".join(sorted(set(models)))

    lines.append(f"dirty: {dirty}")
    lines.append(f"index identity: {identity}")
    lines.append(f"scan issues: {scan_issues}")
    lines.append(f"provider/model: {provider} / {model}")

    return "\n".join(lines)


def main():
    try:
        print(format_report(load_status()))
    except Exception as exc:
        print(f"Current memory index status:\n\nUnable to read memory index status: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

