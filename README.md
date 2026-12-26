# Central Log Analytics

Operational logs become useful when repeated messages can be grouped by service and severity. This project demonstrates a small structured analysis without a log-shipping pipeline.

[![Tests](https://github.com/Ykpern/log-analytics/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/log-analytics/actions/workflows/tests.yml)

## Two repeated errors, one fingerprint

The sample API emits an OK record and two database timeout errors. Its error ratio exceeds the configured threshold, and both errors land in one fingerprint group with a 100% share of error events.

| Measurement | Result | Report field |
| --- | --- | --- |
| Core alerting services | `[{"service": "api", "error_rate": 66.67}]` | `alerts` |
| Error and critical record count | `2` | `engineering_analysis.error_events` |
| Normalized error groups | `[{"fingerprint": "db timeout", "occurrences": 2, "services": {"api": 2}, "error_share": 1.0}]` | `engineering_analysis.groups` |

`events` contains service, level and message; `threshold` configures the illustrative alert ratio.

Fixture: [`examples/scenario.json`](examples/scenario.json). Fields — `threshold`: integer; `events`: array (4 items; object).

## Grouping is not merely matching whole strings

The aggregator counts service and log-level values and ranks repeated errors. The error-fingerprint module normalizes numbers and identifier-like tokens before grouping error messages, retaining counts per service and calculating each group's share of error events.

Normalize variable tokens before counting repeated problems. A per-service error ratio uses all records for that service as the denominator, while fingerprint share uses only errors; the two metrics answer different questions.

### Normalized error fingerprints

The fingerprint report examines error and critical records, normalizes variable tokens and groups counts by normalized message and service.

```mermaid
flowchart TD
    START["Initialize error fingerprint counters"] --> A
    A["Structured log record"] --> B{"Error or critical severity?"}
    B -->|No| C["Skip error fingerprinting"]
    B -->|Yes| D["Lowercase message"]
    D --> E["Replace identifier-like and numeric tokens"]
    E --> F["Normalize whitespace"]
    F --> G["Increment fingerprint and service counter"]
    G --> H{"More log records?"}
    C --> H
    H -->|Yes| A
    H -->|No| I["Compute occurrence share for each group"]
    I --> J["Rank groups by count and fingerprint"]
    J --> K["Error concentration summary"]
```

## Interpretation limits

The normalizer can merge messages that differ semantically. The example is not a log index, retention service or anomaly detection benchmark.

Further work: Add timestamp range filters, query indexing and log-ingestion adapters.

## Repeat the experiment

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/log-analytics.git
cd log-analytics
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Implementation entry points

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`log_aggregator.py`](log_aggregator.py) | Aggregate services and levels | `aggregate` |
| [`log_report.py`](log_report.py) | Error concentration report (scenario orchestration) | `base_run`, `run` |
| [`error_fingerprints.py`](error_fingerprints.py) | Normalize error fingerprints | `fingerprint`, `analyze` |

## Follow-up experiment

Insert similar timeout records with different numeric IDs and compare their grouping.

<details>
<summary>Run multiple inputs — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>

## Reproduce the checks

[`test_error_fingerprints.py`](test_error_fingerprints.py) checks the sample invariants, including:

```python
self.assertEqual(report['groups'][0]['occurrences'], 2)
self.assertEqual(report['groups'][0]['error_share'], 1)
```

Core checks: Mixed success/error events, error rate, top error extraction and empty input.

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_log_aggregator.py
python test_log_report.py
python test_server.py
python test_error_fingerprints.py
python test_client.py
python test_batch_runner.py
```
