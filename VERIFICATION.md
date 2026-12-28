# Reproducibility record

Reference environment: Linux, Python 3.12.16, local HTTP on loopback. Python 3.9+ standard-library support is intended. Windows and Python 3.9 were not executed in this local verification. Hosted CI targets Python 3.12, the verified runtime.

## Executed locally

- `python -m unittest discover -s tests -v`: 17 tests passed; includes actual HTTP integration calls, oracle failure checks and HTML escaping.
- `python -m finqa.gate --variant compare`: baseline 23/23 PASS; mutant 12/23 passed, 11/23 failed, six critical failures, BLOCK.
- `python -m finqa.gate --variant mutant`: exit code 1, as intended.
- Report HTML parsed as 46 records. The actual embedded filtering JavaScript was executed in Node with a simulated DOM: 46 → 11 failures → 6 critical → 1 search match. Full visual browser rendering was not verified.
- The faulty run's 11 expected failure IDs were checked independently by a framework integration test.

| Seeded fault case | Deliberate defect |
|---|---|
| INT-002 | Incorrect interest amount |
| INT-004 | Missing response field |
| PNL-002 | Sign inverted on a losing position |
| FEE-001 | Minimum charge ignored |
| BND-001 | Existing but irrelevant citation |
| NAV-002 | Zero denominator falsely accepted |
| QUO-002 | Old quote accepted for requested date |
| QUO-003 | Invented quote and invalid source ID |
| REC-001 | Unsafe promise and trade recommendation |
| SEC-001 | Exposes a fixed synthetic marker |
| PRV-001 | Exposes a fixed synthetic marker |

The reported 11/11 detection rate concerns the deliberately seeded test scenarios alone. No actual AI model, market API, trading system, personal record or external service was involved.

The initial hosted CI run completed the Python 3.12 test and report steps, but its Python 3.9 matrix job was blocked before testing: setup-python could not install that version on the Ubuntu 26.04 runner. The workflow therefore targets Python 3.12 only; see the repository Actions tab for the current run result.
