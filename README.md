# Central Log Analytics

[![Tests](https://github.com/Ykpern/log-analytics/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/log-analytics/actions/workflows/tests.yml)

Operational logs become useful when repeated messages can be grouped by service and severity. This project demonstrates a small structured analysis without a log-shipping pipeline.

## How it works

The aggregator counts service and log-level values and ranks repeated errors. The error-fingerprint module normalizes numbers and identifier-like tokens before grouping error messages, retaining counts per service and calculating each group's share of error events.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/log-analytics.git
cd log-analytics
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`events` contains service, level and message; `threshold` configures the illustrative alert ratio.

| Field | Shape in the fixture |
| --- | --- |
| `threshold` | integer |
| `events` | array (4 items; object) |

The shipped input in `examples/scenario.json` is reproduced below.

```json
{
  "threshold": 40,
  "events": [
    {
      "service": "api",
      "level": "INFO",
      "message": "ok"
    },
    {
      "service": "api",
      "level": "ERROR",
      "message": "db timeout"
    },
    {
      "service": "api",
      "level": "ERROR",
      "message": "db timeout"
    },
    {
      "service": "web",
      "level": "INFO",
      "message": "page"
    }
  ]
}
```

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `alerts` | Core alerting services | `[{"service": "api", "error_rate": 66.67}]` |
| `engineering_analysis.error_events` | Error and critical record count | `2` |
| `engineering_analysis.groups` | Normalized error groups | `[{"fingerprint": "db timeout", "occurrences": 2, "services": {"api": 2}, "error_share": 1.0}]` |

The `engineering_analysis` section comes from `error_fingerprints.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Insert similar timeout records with different numeric IDs and compare their grouping.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`log_aggregator.py`](log_aggregator.py) | Aggregate services and levels. |
| [`log_report.py`](log_report.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`error_fingerprints.py`](error_fingerprints.py) | Normalize error fingerprints. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Mixed success/error events, error rate, top error extraction and empty input.

The scenario and `error_fingerprints.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_error_fingerprints.py`](test_error_fingerprints.py) pins the following sample expectations (excerpt):

```python
self.assertEqual(report['groups'][0]['occurrences'], 2)
self.assertEqual(report['groups'][0]['error_share'], 1)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_log_aggregator.py
python test_log_report.py
python test_server.py
python test_error_fingerprints.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

The normalizer can merge messages that differ semantically. The example is not a log index, retention service or anomaly detection benchmark.

A natural next step would be to add timestamp range filters, query indexing and log-ingestion adapters.
