# Central Log Analytics

Aggregate structured service logs with counts by severity, service, error rate and frequent error messages. Includes sample JSON-lines data.

## Run

```sh
python app.py sample.jsonl
```

## Test

```sh
python test_app.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Structured operational reporting

Read JSON-lines service logs, count severity and service values, and compute the most frequent error messages.

## Data contract and behavior

Each event includes level, service and message. Result includes total, error ratio and top errors.

## Repository structure

| File | Responsibility |
|---|---|
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Mixed success/error events, error rate, top error extraction and empty input.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Add timestamp range filters, query indexing and log-ingestion adapters.
