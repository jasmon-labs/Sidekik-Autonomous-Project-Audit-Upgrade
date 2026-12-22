# Initial rule catalogue

| Rule | Default severity | What it detects | Suggested response |
|---|---|---|---|
| DOC001 | Medium | Missing conventional README | Explain the project and reproducible setup |
| LEGAL001 | Low | Missing standard license file | Select and add a license deliberately |
| GIT001 | Low | Missing .gitignore | Ignore local and generated files |
| BUILD001 | Medium | No recognized build/dependency manifest | Add the relevant manifest |
| TEST001 | Medium | No conventional test directory | Add automated tests |
| CI001 | Low | No GitHub Actions workflow | Automate checks on pushes and pull requests |
| DOC002 | Low | No docs directory | Document architecture and validation |
| SECRET001 | High | Environment file in repository tree | Check tracking and rotate exposed values |
| SECRET002 | High | Credential-like pattern in text | Verify, remove from source, rotate, review history |

## Severity meaning

- **Critical:** immediate, high-confidence risk requiring urgent human review.
- **High:** potentially serious issue that should be checked promptly.
- **Medium:** maintainability or reproducibility gap.
- **Low:** useful repository improvement.

The implementation currently emits High, Medium, and Low findings. Severity and score are heuristics, not a formal security assessment.
