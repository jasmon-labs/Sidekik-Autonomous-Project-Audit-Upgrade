"""Read-only repository checks and report models."""
from __future__ import annotations

import re
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Iterable

SKIP_DIRS = {
    ".git", ".hg", ".svn", ".venv", "venv", "node_modules",
    "__pycache__", ".mypy_cache", ".pytest_cache", "dist", "build",
}
TEXT_SUFFIXES = {
    ".py", ".js", ".jsx", ".ts", ".tsx", ".java", ".go", ".rs",
    ".c", ".h", ".cpp", ".hpp", ".cs", ".php", ".rb", ".yaml",
    ".yml", ".toml", ".ini", ".cfg", ".json", ".xml", ".sh",
    ".sql", ".md", ".txt", ".properties", ".env", ".gradle",
}
SECRET_PATTERNS = (
    ("private-key", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("aws-access-key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("generic-assignment", re.compile(
        r"""(?i)\b(?:api[_-]?key|secret[_-]?key|access[_-]?token|password)\b\s*[:=]\s*['"][^'"]{8,}['"]"""
    )),
)


@dataclass(frozen=True)
class Finding:
    rule_id: str
    severity: str
    title: str
    detail: str
    recommendation: str
    path: str | None = None
    line: int | None = None

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class AuditReport:
    root: str
    score: int
    files_scanned: int
    findings: list[Finding]

    def to_dict(self) -> dict:
        return {
            "root": self.root,
            "score": self.score,
            "files_scanned": self.files_scanned,
            "summary": {
                level: sum(f.severity == level for f in self.findings)
                for level in ("critical", "high", "medium", "low")
            },
            "findings": [f.to_dict() for f in self.findings],
        }


def _files(root: Path) -> Iterable[Path]:
    for path in root.rglob("*"):
        if path.is_file():
            relative = path.relative_to(root)
            if not any(part in SKIP_DIRS for part in relative.parts):
                yield path


def audit_project(project_path: str | Path) -> AuditReport:
    root = Path(project_path).expanduser().resolve()
    if not root.exists() or not root.is_dir():
        raise ValueError(f"Project path is not a directory: {root}")

    all_files = list(_files(root))
    paths = {p.relative_to(root).as_posix() for p in all_files}
    findings: list[Finding] = []

    def add(rule_id: str, severity: str, title: str, detail: str,
            recommendation: str, path: str | None = None,
            line: int | None = None) -> None:
        findings.append(Finding(rule_id, severity, title, detail, recommendation, path, line))

    checks = [
        ("DOC001", ("README.md", "README.rst", "README.txt"), "medium",
         "README is missing", "No conventional README file was found.",
         "Add an overview, prerequisites, setup steps, usage examples, and limitations."),
        ("LEGAL001", ("LICENSE", "LICENSE.md", "LICENSE.txt"), "low",
         "License file is missing", "No standard license file was found.",
         "Choose a license deliberately and add its full text."),
        ("GIT001", (".gitignore",), "low",
         ".gitignore is missing", "No .gitignore file was found.",
         "Ignore generated files, local environments, editor state, and local secrets."),
        ("BUILD001", ("pyproject.toml", "package.json", "Cargo.toml", "go.mod",
                      "pom.xml", "build.gradle", "build.gradle.kts", "requirements.txt",
                      "Pipfile", "Gemfile", "composer.json", "CMakeLists.txt"), "medium",
         "No common project manifest found", "No common dependency or build manifest was identified.",
         "Add the manifest appropriate to the project's language and build system."),
    ]
    for rule_id, candidates, severity, title, detail, recommendation in checks:
        if not any(candidate in paths for candidate in candidates):
            add(rule_id, severity, title, detail, recommendation)

    if not any(p.startswith(("tests/", "test/", "__tests__/")) for p in paths):
        add("TEST001", "medium", "Test directory is missing",
            "No conventional test directory was detected.",
            "Add automated tests for core behavior and document how to run them.")
    if not any(p.startswith(".github/workflows/") for p in paths):
        add("CI001", "low", "GitHub Actions workflow is missing",
            "No workflow was found under .github/workflows/.",
            "Add CI to run tests and basic quality checks on pull requests.")
    if not any(p.startswith("docs/") for p in paths):
        add("DOC002", "low", "Dedicated documentation directory is missing",
            "No docs/ directory was detected.",
            "Document architecture, decisions, setup, and validation.")

    for path in sorted(paths):
        if path == ".env" or path.startswith(".env.") or path.endswith("/.env"):
            if not path.endswith((".example", ".template")):
                add("SECRET001", "high", "Environment file present in repository",
                    "An environment file is present. Its contents were not displayed.",
                    "Check whether it is tracked. Remove real credentials, rotate exposed values, and keep only a sanitized example.",
                    path)

    scanned = 0
    for file_path in all_files:
        if file_path.suffix.lower() not in TEXT_SUFFIXES and file_path.name not in {"Dockerfile", "Makefile", ".gitignore"}:
            continue
        try:
            if file_path.stat().st_size > 1_000_000:
                continue
            content = file_path.read_text(encoding="utf-8", errors="ignore")
        except OSError:
            continue
        scanned += 1
        relative = file_path.relative_to(root).as_posix()
        if relative.startswith(".sidekik/"):
            continue
        for number, line in enumerate(content.splitlines(), start=1):
            for pattern_name, pattern in SECRET_PATTERNS:
                if pattern.search(line):
                    add("SECRET002", "high", "Possible hard-coded credential",
                        f"A credential-like pattern matched ({pattern_name}). The matched value is hidden.",
                        "Verify the match, move credentials to environment variables or a secret manager, rotate exposed values, and review Git history.",
                        relative, number)
                    break

    deductions = {"critical": 30, "high": 18, "medium": 10, "low": 4}
    score = max(0, 100 - sum(deductions[f.severity] for f in findings))
    findings.sort(key=lambda f: (
        {"critical": 0, "high": 1, "medium": 2, "low": 3}[f.severity],
        f.rule_id, f.path or "",
    ))
    return AuditReport(str(root), score, scanned, findings)
