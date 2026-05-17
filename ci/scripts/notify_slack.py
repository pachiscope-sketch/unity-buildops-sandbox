#!/usr/bin/env python3
"""Create or send a Slack notification for a parsed Unity build result."""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Dict


def load_result(path: str | None) -> Dict[str, Any]:
    if path:
        data = Path(path).read_bytes()
        for encoding in ("utf-8-sig", "utf-16"):
            try:
                return json.loads(data.decode(encoding))
            except UnicodeDecodeError:
                continue
        return json.loads(data.decode("utf-8", errors="replace"))
    return json.loads(sys.stdin.read())


def build_payload(result: Dict[str, Any]) -> Dict[str, Any]:
    status = result.get("status", "unknown")
    category = result.get("category", "UNKNOWN_ERROR")
    summary = result.get("summary", "No summary was provided.")
    next_action = result.get("recommended_next_action", "Inspect CI logs.")
    matched_lines = result.get("matched_lines", [])

    icon = ":white_check_mark:" if status == "succeeded" else ":x:"
    title = f"{icon} Unity CI {status}: {category}"

    fields = [
        {"type": "mrkdwn", "text": f"*Status:*\n{status}"},
        {"type": "mrkdwn", "text": f"*Category:*\n{category}"},
    ]

    if result.get("platform"):
        fields.append({"type": "mrkdwn", "text": f"*Platform:*\n{result['platform']}"})

    if result.get("build_profile"):
        fields.append({"type": "mrkdwn", "text": f"*Profile:*\n{result['build_profile']}"})

    blocks = [
        {"type": "header", "text": {"type": "plain_text", "text": title[:150]}},
        {"type": "section", "fields": fields},
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*Summary:*\n{summary}"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": f"*Recommended next action:*\n{next_action}"}},
    ]

    if matched_lines:
        preview = "\n".join(str(line) for line in matched_lines[:5])
        if len(preview) > 2500:
            preview = preview[:2497] + "..."
        blocks.append({"type": "section", "text": {"type": "mrkdwn", "text": f"*Matched log lines:*\n```{preview}```"}})

    return {
        "text": f"Unity CI {status}: {category}",
        "blocks": blocks,
    }


def send_payload(webhook_url: str, payload: Dict[str, Any]) -> None:
    data = json.dumps(payload).encode("utf-8")
    request = urllib.request.Request(
        webhook_url,
        data=data,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    with urllib.request.urlopen(request, timeout=10) as response:
        response.read()


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate or send a Slack notification payload.")
    parser.add_argument("--result-json", help="Path to parsed build result JSON. Defaults to stdin.")
    parser.add_argument("--webhook-url", help="Slack webhook URL. Never printed.")
    parser.add_argument("--dry-run", action="store_true", help="Print the payload without sending.")
    parser.add_argument("--send", action="store_true", help="Send the payload. Requires --webhook-url.")
    args = parser.parse_args()

    result = load_result(args.result_json)
    payload = build_payload(result)

    dry_run = args.dry_run or not args.send

    if dry_run:
        print(json.dumps({"dry_run": True, "webhook_url_provided": bool(args.webhook_url), "payload": payload}, indent=2))
        return 0

    if not args.webhook_url:
        print("ERROR: --send requires --webhook-url. The URL was not printed for safety.", file=sys.stderr)
        return 2

    try:
        send_payload(args.webhook_url, payload)
    except urllib.error.URLError as exc:
        print(f"ERROR: Slack notification failed: {exc}", file=sys.stderr)
        return 1

    print("Slack notification sent. Webhook URL was not printed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
