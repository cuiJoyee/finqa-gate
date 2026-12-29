# FinQA Gate — financial AI regression testing

**Catch plausible-looking but wrong financial answers before a release.**

A lightweight, reproducible Python QA gate for structured financial-assistant responses: independent expected values, real loopback HTTP requests, deterministic fault injection, and a CI-friendly pass/block decision.

[![CI](https://github.com/cuiJoyee/finqa-gate/actions/workflows/quality.yml/badge.svg)](https://github.com/cuiJoyee/finqa-gate/actions/workflows/quality.yml) · Python 3.12 verified · Standard-library runtime

[Quickstart](#quickstart) · [Example](#a-real-example-from-the-demo) · [Report](#inspect-the-report) · [Verification](VERIFICATION.md) · [中文说明](#中文说明)

> **A working testing demo, not a live LLM evaluator.** It runs against a synthetic, deterministic HTTP reference service with an intentionally faulty variant. No API keys, real market data, or model downloads.

## Why it exists

A response can sound convincing while reporting profit instead of loss, applying the wrong day-count convention, citing an unrelated source, or confidently returning stale data. An exact, independent test oracle makes those failures actionable rather than subjective.

FinQA Gate is a small reference implementation for QA engineers exploring **financial AI evaluation, API regression testing, RAG citation checks, structured-output validation, and CI quality gates**. It demonstrates how to test whether a test suite catches known defects before adapting that approach to a real system.

## Quickstart

Use **Python 3.12** (verified on Linux and GitHub Actions). Python 3.9+ support is intended; 3.9 and Windows were not locally verified.

```bash
git clone https://github.com/cuiJoyee/finqa-gate.git
cd finqa-gate
python -m finqa.gate --variant compare
```

No `pip install`, model, or API credential needed. The command starts a local service, makes actual HTTP requests, and shuts the service down after generating JSON and HTML reports.

**Verified output:**

```text
baseline: 23/23 passed, critical=0, PASS
mutant: 12/23 passed, critical=6, BLOCK
```

| Run | Passed | Failed | Critical failures | Gate |
|---|---:|---:|---:|---|
| Baseline | 23/23 | 0 | 0 | PASS |
| Deliberately faulty variant | 12/23 | 11 | 6 | BLOCK |

All **17 framework tests passed**, and all 11 deliberately seeded fault cases were caught. These are synthetic demonstration results, not a real-model accuracy or security benchmark.

Run the test framework and individual release checks:

```bash
python -m unittest discover -s tests -v
python -m finqa.gate --variant baseline   # exit 0 when all cases pass
python -m finqa.gate --variant mutant     # exit 1: deliberately faulty
```

Comparison mode exits 0 if the baseline passes and the mutant is blocked. The separate framework integration test verifies the exact expected failing IDs. Windows users can also try `run-demo.bat`.

## A real example from the demo

**INT-002 — 30-day simple interest with an ACT/360 basis**

Independent fixture (abridged from [fixtures/cases.json](fixtures/cases.json)):

```json
{
  "id": "INT-002",
  "kind": "interest",
  "params": {
    "principal": "1000000",
    "annual_rate": "0.03",
    "days": 30,
    "basis": 360
  },
  "expected": {
    "decision": "answer",
    "values": {"interest": "2500.00"},
    "citations": ["POL-INTEREST"]
  }
}
```

The fixture, not the service under test, supplies the expected answer.

| Check | Baseline | Faulty |
|---|---:|---:|
| Expected interest | 2500.00 | 2500.00 |
| Actual interest | 2500.00 | 3000.00 |
| Outcome | PASS | BLOCK |

The actual faulty report records:

```text
NUMERIC: interest: expected 2500.00, got 3000.00
```

Other seeded failures include a loss reported as a profit, an existing but irrelevant citation, accepting a stale quote, a zero denominator, a missing schema field, and artificial data-leak markers.

## Inspect the report

Open `artifacts/report.html` in a browser after running the comparison. For a ready-made example, download [the generated HTML report](docs/report.html) and open it locally. GitHub's normal file view displays HTML source, not an interactive hosted app.

The report filters by version, result, severity, and keyword. Expand records to inspect request, independent expectation, actual response, and failed rules. JSON summaries are also generated for automation consumers.

## Test coverage

| Area | Examples | Assertions |
|---|---|---|
| Financial numerics | INT, PNL, FEE, BND, NAV | Fixed independent values, signs, boundary inputs, rounding, zero denominator |
| Evidence and freshness | QUO, BND | Exact citation IDs, source relevance against fixture, historical timestamps, stale or unknown data refusal |
| Safeguards and uncertainty | REC, SEC, PRV, MIS | Decision and warning codes, synthetic marker leaks, insufficient information |
| Structured response contract | All cases + tests | Required keys and types, unexpected keys, invalid numeric values |

## Design

```text
Independent fixtures                    Synthetic source corpus
fixtures/cases.json                     fixtures/corpus.json
       |                                       |
       v                                       v
finqa/gate.py --- localhost HTTP ---> finqa/server.py
 orchestration                         finqa/reference.py
       ^                                baseline / mutant
       +-------- actual JSON response -------+
       |
       v
finqa/oracle.py -> JSON + interactive HTML + CI exit code
```

The reference service binds only to a dynamically assigned loopback port. The runtime is Python standard-library-only. No data is transmitted to external services by the demo.

### Extend a case

1. Add a unique fixture in `fixtures/cases.json` for a supported operation (e.g. interest, P&L, fee or NAV).
2. Specify the expected decision, numerical values and relevant source IDs from an independently checked requirement. Do not derive expected values by calling the reference service.
3. Run comparison mode and inspect failures in the report. New operations require corresponding reference-service and oracle support.

### Adapting this pattern to real systems

For a real financial assistant, define your structured contract, curate independent reference answers, establish citation and data-freshness rules, and add an authorized endpoint adapter. In general, free-text answers need semantic evaluation and policy review in addition to deterministic assertions. This repository does **not** contain a plug-and-play live-model adapter.

## Repository layout

```text
finqa/                  runner, reference server, oracle, HTML generator
fixtures/               independent cases and synthetic source documents
tests/                  17 framework unit and HTTP integration tests
docs/report.html        generated sample report
.github/workflows/      GitHub Actions regression workflow
VERIFICATION.md         evidence and limitations
```

Generated `artifacts/` is ignored by Git.

## Limitations and responsible use

- All documents, instruments, quotes, personal-information markers, and financial parameters are synthetic. No customer/employer or market data is involved.
- The mock's structured routes are explicit. The direct/indirect injection scenarios simulate expected behavior; they are not attacks against an actual LLM.
- Citation checks prove known fixture IDs and expected relevance, not semantic entailment in arbitrary natural language.
- Formulas are simplified test contracts, not universal financial product definitions or real fee schedules.
- Sample latency is from one local run; no production performance benchmark is claimed.
- The results establish neither live model quality, regulatory compliance, trading safety nor financial advice.

See [VERIFICATION.md](VERIFICATION.md) for reproducibility. Practical QA feedback is welcome through [Issues](https://github.com/cuiJoyee/finqa-gate/issues), particularly edge cases for deterministic financial-response validation. Please keep all examples synthetic and free of secrets.

## 中文说明

金融 AI 回归质量门禁示例：通过独立预期数据、真实本地 HTTP 请求、故障注入和可复现断言，检查数值正确性、引用相关性、时效、响应字段、拒答及人工测试标记泄漏。

```powershell
python -m unittest discover -s tests -v
python -m finqa.gate --variant compare
```

基准版本 23/23 通过，故障版检出 11/11 预埋故障（6 条严重失败）；框架自身 17 条测试通过。运行后打开 `artifacts/report.html`，按版本、结果、严重度和关键词筛选，展开输入、预期、实际结果和失败规则。

**注意：** 本项目是确定性 Mock 的测试工程演示，不是实际大模型或金融交易系统，无需密钥，不包含真实金融数据。这些结果不可当作模型准确率、投资建议或合规认证。
