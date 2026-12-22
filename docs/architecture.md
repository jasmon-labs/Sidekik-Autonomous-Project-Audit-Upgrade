# Sidekik architecture

## MVP flow

    User runs CLI
        |
        v
    Argument parser
        |
        v
    Read-only filesystem scanner
        |
        +--> Repository structure checks
        +--> Documentation/build/test/CI checks
        +--> Conservative secret-pattern checks
        |
        v
    Finding model and heuristic prioritization score
        |
        +--> Markdown renderer
        +--> JSON renderer

## Modules

- src/sidekik/cli.py: command-line parsing and output.
- src/sidekik/scanner.py: filesystem traversal, rules, findings, and score.
- src/sidekik/report.py: deterministic Markdown and JSON rendering.
- tests/: isolated temporary-directory tests.

## Safety boundaries

- The target project is read-only.
- The scanner does not import or execute target code.
- No network calls are made.
- Credential matches are never copied into finding text or reports.
- Large files and common generated/dependency directories are skipped.

## Known limitations

The first release uses structural checks and regular expressions. It does not parse every language, inspect Git history, resolve dependency vulnerabilities, assess license compatibility, or prove test quality. False positives and false negatives are expected.

Future automatic repairs must be opt-in, produce a diff, and require explicit approval before writing files.
