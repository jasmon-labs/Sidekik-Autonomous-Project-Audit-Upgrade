# Sidekik

**A local-first project-audit companion that helps developers find weak spots in a repository and turn them into a prioritized improvement plan.**

Sidekik's first milestone is a lightweight command-line auditor. It inspects a project without uploading source code, flags common engineering and documentation gaps, and produces a readable report.

> Sidekik is an engineering aid, not a certification system. A clean report does not prove software is secure, correct, tested, or production-ready.

## Current status

**Milestone 1: local repository audit.** The MVP uses Python's standard library, does not execute target-project code, does not modify the scanned project, and makes no network calls.

## Quick start

Requires Python 3.10 or newer.

    git clone https://github.com/jasmon-labs/Sidekik-Autonomous-Project-Audit-Upgrade.git
    cd Sidekik-Autonomous-Project-Audit-Upgrade
    python -m pip install -e .
    sidekik audit /path/to/your/project

Export JSON:

    sidekik audit /path/to/your/project --format json --output sidekik-report.json

Run tests:

    python -m unittest discover -s tests -v

## Initial checks

| Area | Checks |
|---|---|
| Documentation | README, license presence, docs directory |
| Project setup | Common dependency/build manifests |
| Quality | Test directory and GitHub Actions workflow |
| Repository hygiene | Ignore rules and environment files |
| Secret hygiene | Conservative credential-pattern checks |

Findings include a rule ID, severity, explanation, location where applicable, and suggested next step. Secret-like values are never printed in reports.

## Design principles

1. **Local-first:** repository contents stay on the machine running the audit.
2. **Read-only:** no changes are made to the scanned project.
3. **Explainable:** every finding includes a reason and recommendation.
4. **Conservative:** heuristics are not presented as definitive security verdicts.
5. **Extensible:** checks should be modular and testable.

## Roadmap

- [x] Define product scope and safety boundaries
- [x] Implement local audit engine and report formatters
- [x] Add initial tests and CI workflow
- [ ] Add configurable rule profiles
- [ ] Explore optional AI-assisted remediation plans
- [ ] Add opt-in fixes with reviewable diffs and explicit approval

## Safety and limitations

Secret detection is heuristic and can miss secrets or produce false positives. The initial version does not validate application behavior, dependency vulnerabilities, license compatibility, Git history, or deployment security. Review findings before making changes.

## License

No license has been selected. Until one is added, do not assume the repository grants open-source reuse rights.
