"""Command-line entry point for a CMC Skill Hub powered agent."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .mcp_client import CmcSkillHubClient, McpError
from .reporting import telegram_report_from_skill_output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run CMC Skill Hub skills from a local agent CLI")
    subparsers = parser.add_subparsers(dest="command", required=True)

    find_parser = subparsers.add_parser("find", help="Find skills by query")
    find_parser.add_argument("query", help="Skill search query, e.g. 'btc price'")

    exec_parser = subparsers.add_parser("execute", help="Execute a skill by unique_name")
    exec_parser.add_argument("unique_name", help="CMC Skill Hub unique skill name")
    exec_parser.add_argument(
        "--params",
        default="{}",
        help='JSON parameters object, e.g. \'{"preview": true}\'',
    )
    exec_parser.add_argument(
        "--telegram-report",
        action="store_true",
        help="Format the result as a Telegram Markdown report shell",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    client = CmcSkillHubClient.from_env()

    try:
        client.initialize()
        if args.command == "find":
            result: Any = client.find_skill(args.query)
        else:
            params = json.loads(args.params)
            if not isinstance(params, dict):
                raise ValueError("--params must be a JSON object")
            result = client.execute_skill(args.unique_name, params)
            if args.telegram_report:
                print(telegram_report_from_skill_output(result))
                return 0
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (McpError, ValueError, json.JSONDecodeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
