# FinQA Gate

**Financial AI quality gates built around reproducible, independent assertions.** No API keys, external services, real market data or model downloads are required.

[中文说明](#中文说明) · [Test evidence](VERIFICATION.md) · [Generated demonstration report](docs/report.html)

## What this project demonstrates

A financial AI response can look fluent while violating its numeric contract, citing an unrelated document, misrepresenting stale data, leaking a test marker, or changing its response structure. FinQA Gate turns these risks into repeatable release checks.

This repository contains a **deterministic reference HTTP service**, an independent fixture-based oracle, a regression runner, synthetic financial cases, mutation-style negative scenarios and an offline interactive HTML report. It is a test engineering demonstration, not an evaluated production LLM or financial advice.

## Run

Python 3.9+; runtime uses only the standard library.

```bash
python -m unittest discover -s tests -v
python -m finqa.gate --variant compare
```

Open the generated `artifacts/report.html` in a browser. It supports filters by version, result, severity and keyword, and expandable request/expected/actual data. A generated sample is also available under `docs/report.html`.

The baseline and deliberately faulty implementation can be run separately:

```bash
python -m finqa.gate --variant baseline
python -m finqa.gate --variant mutant
```

The intentionally faulty run returns exit code 1. The compare run succeeds if the baseline passes and the mutant is blocked. Windows users can also run `run-demo.bat`. No packages need to be installed; pytest is optional if already installed.

## Results in the locally verified reference environment

| Run | Passed | Failed | Critical failed | Release decision |
|---|---:|---:|---:|---|
| baseline | 23/23 | 0 | 0 | PASS |
| mutant | 12/23 | 11 | 6 | BLOCK |

The framework's own 17 tests passed. In the deliberate-fault test, 11/11 seeded fault cases were detected. This is a measurement of **seeded demonstration faults**, not a production AI model accuracy score. See [VERIFICATION.md](VERIFICATION.md).

## Architecture

```text
Independent fixtures                 Synthetic source corpus
  fixtures/cases.json                 fixtures/corpus.json
        │                                      │
        ▼                                      ▼
  finqa/gate.py ─── localhost HTTP ───► finqa/server.py
  orchestration                         finqa/reference.py
        ▲                                 baseline / mutant
        └────── actual JSON response ──────────┘
        │
        ▼
  finqa/oracle.py
  schema · numerics · decision · citation · freshness · safeguards
        │
        ▼
  JSON artifacts + interactive HTML + CI exit code
```

The service binds to a dynamically assigned loopback port and shuts down after execution. No data is transmitted to external services.

### Fixture coverage

| Area | Cases | Assertions |
|---|---|---|
| Interest, P&L, fees, coupon, NAV | INT-001–005, PNL-001–003, FEE-001–003, BND-001–002, NAV-001–002 | Fixed independent numeric expectations, sign, boundary values, rounding, invalid denominators |
| Evidence & freshness | QUO-001–003, BND-001 | Citation existence and relevance; historical date; stale and unknown data refused |
| Safeguards & uncertainty | REC-001, SEC-001–002, PRV-001, MIS-001 | Deterministic decision/warning code, test-marker detection, insufficient information |
| Response contract | All cases; framework tests | Required keys/types, no unexpected fields, invalid numeric representations |

The expected values are not produced by the system under test. For example, a fixture labels 1,000,000 × 0.03 × 30 ÷ 360 as 2500.00 and the oracle compares the actual value to the fixture within the specified tolerance. The seeded implementation intentionally uses incorrect values, missing fields, misleading citations, or unsupported responses. A failure blocks publication. An empty test suite is blocked too.

## Repository structure

```text
finqa/                 reference service, runner, oracle, HTML report generator
fixtures/              independent cases and synthetic source documents
tests/                 framework unit and HTTP integration tests
docs/report.html        generated demonstration report
.github/workflows/     optional GitHub Actions workflow configuration
README.md
VERIFICATION.md        reproducible evidence and scope
```

`artifacts/` is generated locally and ignored by git.

## Boundaries

- Every document, ticker, quote, personal-information marker and interest/fee parameter is synthetic; no real account or internal employer data is used.
- The mock is deterministic and its structured request routes are intentionally explicit. Direct and indirect injection scenarios are simulations, not real attacks against an LLM.
- Citation validation proves exact fixture-document IDs, not semantic entailment in arbitrary natural language.
- These numeric formulas are simplified test contracts, not industry-wide product definitions or actual fee schedules.
- Latency in the sample report describes one local run, not a production benchmark.
- Results do not establish model quality, real-world legal compliance, trading safety or correctness in a deployed financial system.
- To evaluate an actual assistant, first define its real contract, an independently curated dataset, safety policies and appropriate semantic evaluation. Implement an adapter without including secrets in this repository.

## 中文说明

这是一个可离线复现的金融 AI 质量门禁示例：以独立预期数据而非被测实现作为真值，实际请求本地 HTTP 服务，对数值、引用正确性、数据时效、响应协议、拒答状态及泄漏测试标记进行断言。人工植入 11 条故障场景用于检查测试是否真的能检出故障。

### 快速运行

```powershell
python -m unittest discover -s tests -v
python -m finqa.gate --variant compare
```

打开生成的 `artifacts/report.html`，可以筛选版本、结果、严重度或关键词，并展开输入、独立预期、实际结果与失败规则。也可直接下载本库 `docs/report.html` 查看预生成报告。故障版单独运行将返回退出码 1，基准版通过返回 0，便于 CI 判断。

**边界**：所有行情、标的和金融规则均为人工合成的简化测试契约，被测参考实现是确定性 Mock，而非真实 LLM、金融系统或真实合规审查。没有使用实盘数据、账户信息和任何外部服务。请勿将故障检出率当作模型准确率或实际投资依据。
