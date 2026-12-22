"""Report formatters for Sidekik audit results."""
import json

from sidekik.scanner import AuditReport


def render_json(report: AuditReport) -> str:
    return json.dumps(report.to_dict(), indent=2)


def render_markdown(report: AuditReport) -> str:
    data = report.to_dict()
    summary = data["summary"]
    lines = [
        "# Sidekik Audit Report", "",
        f"- **Project:** {report.root}",
        f"- **Heuristic score:** {report.score}/100",
        f"- **Text files scanned:** {report.files_scanned}", "",
        "> This score is a prioritization aid, not a security or quality certification.",
        "", "## Finding summary", "",
        f"Critical: {summary['critical']} · High: {summary['high']} · "
        f"Medium: {summary['medium']} · Low: {summary['low']}", "",
        "## Findings", "",
    ]
    if not report.findings:
        lines.append("No configured checks produced findings. This does not prove the project is defect-free.")
    for finding in report.findings:
        location = ""
        if finding.path:
            location = f" — {finding.path}"
            if finding.line:
                location += f":{finding.line}"
        lines.extend([
            f"### [{finding.severity.upper()}] {finding.title}{location}",
            "", finding.detail, "",
            f"**Suggested next step:** {finding.recommendation}", "",
        ])
    return "\n".join(lines).rstrip() + "\n"
