"""Command-line interface for Sidekik."""
import argparse
import sys
from pathlib import Path

from sidekik.report import render_json, render_markdown
from sidekik.scanner import audit_project


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="sidekik",
        description="Run a local, read-only audit of a software project.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)
    audit = subparsers.add_parser("audit", help="Inspect a project and generate findings.")
    audit.add_argument("path", help="Path to the project directory.")
    audit.add_argument("--format", choices=("markdown", "json"), default="markdown")
    audit.add_argument("--output", help="Write the report to this path instead of stdout.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    try:
        report = audit_project(args.path)
    except (OSError, ValueError) as exc:
        print(f"sidekik: {exc}", file=sys.stderr)
        return 2

    output = render_json(report) if args.format == "json" else render_markdown(report)
    if args.output:
        destination = Path(args.output).expanduser()
        destination.write_text(output, encoding="utf-8")
        print(f"Report written to {destination}")
    else:
        print(output, end="")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
