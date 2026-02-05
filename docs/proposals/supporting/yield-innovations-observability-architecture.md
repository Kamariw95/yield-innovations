# Yield Innovations — Observability Architecture (Grafana / Prometheus / Loki / Tempo)

This document describes the **self-hosted observability stack** used to eliminate manual log inspection and provide end-to-end visibility for recommendation runs.

Stack:
- Grafana (dashboards, alerts, trace/log UI)
- Prometheus (metrics)
- Loki (logs)
- Promtail (log shipping)
- Tempo (distributed tracing)
- OpenTelemetry (instrumentation)

All components are **open source** and self-hosted.

---

## 1) Observability goals

For any recommendation run, the system must answer:
- Did the run succeed or fail?
- Which step failed (extraction / scoring / PDF)?
- How long did each step take?
- Which model calls were made and retried?
- What confidence was produced?
- What PDF was generated?

This is achieved via **correlated logs, metrics, and traces**.

---

## 2) Deployment topology

Recommended:
- **Separate observability droplet** (`yield-obs-01`)
- API + workers run on application droplet(s)

Why separate:
- Prevent PDF rendering or extraction from starving observability
- Stable log ingestion and dashboards
- Easier capacity planning

---

## 3) Components and responsibilities

### Grafana
- Central UI
- Dashboards for API, workers, queue depth
- Log search (via Loki)
- Trace inspection (via Tempo)
- Alerting (Slack/email)

### Prometheus
- Scrapes metrics from:
  - FastAPI (`/metrics`)
  - Workers
  - Redis (optional)
  - Node exporter
- Stores time-series metrics

### Loki
- Stores structured application logs
- Indexed by labels:
  - `service`
  - `environment`
  - `session_id`
  - `run_id`
  - `step`

### Promtail
- Runs on each droplet
- Tails Docker logs
- Ships logs to Loki

### Tempo
- Stores traces
- Receives spans from OpenTelemetry SDKs
- Enables trace → log correlation in Grafana

---

## 4) Correlation strategy (critical)

Standard fields across system:
- `session_id` — business session
- `run_id` — pipeline execution
- `trace_id` — observability trace
- `job_id` — queue job

These must appear in:
- logs
- trace attributes
- database tables

This enables:
- DB → Grafana trace lookup
- trace → logs → metrics navigation

---

## 5) OpenTelemetry instrumentation

### FastAPI
- Middleware creates root span per request
- Adds attributes:
  - `session_id`
  - `consultant_id`
- Exports spans to Tempo

### Workers
- Each job = span
- Each pipeline step = child span
- Each model call = nested span

### Model calls
Capture:
- model name
- provider
- latency
- token counts (if available)
- retries

---

## 6) Metrics to track

### API
- request count
- p50 / p95 latency
- error rate

### Workers
- jobs processed
- job failure rate
- step duration (extract / score / pdf)

### Queue
- queue depth
- job wait time

### System
- CPU
- memory
- disk usage

---

## 7) Log structure (JSON)

Every log line should include:
```json
{
  "level": "info",
  "service": "worker",
  "session_id": "...",
  "run_id": "...",
  "step": "extract_soil",
  "message": "Extraction completed",
  "duration_ms": 1832
}
```

---

## 8) Retention policy (initial)

- Logs: 7–14 days
- Traces: 7–14 days
- Metrics: 30 days

Retention enforced via Loki and Tempo config.

---

## 9) Security considerations

- Grafana not publicly exposed
- Access via VPN or IP allowlist
- Basic auth or SSO
- Secrets via env vars

---

## 10) Operational checklist

- [ ] OpenTelemetry SDK configured
- [ ] Prometheus scraping verified
- [ ] Loki receiving logs
- [ ] Tempo receiving traces
- [ ] Grafana dashboards imported
- [ ] Alerts configured
