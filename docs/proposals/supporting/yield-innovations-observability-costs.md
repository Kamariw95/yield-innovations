# Yield Innovations — Observability Cost Breakdown (DigitalOcean)

This document estimates the **monthly cost** of the observability stack and related infrastructure.

All costs exclude LLM API usage.

---

## 1) Observability infrastructure

### Observability droplet
- 2 vCPU / 4GB RAM
- Runs: Grafana, Prometheus, Loki, Tempo, Promtail

Estimated cost:
- **$24–$48 / month**

---

## 2) Storage costs

### Logs + traces
- 7–14 day retention
- Stored on droplet disk or attached volume

Estimated:
- 50–100GB disk
- **$5–$10 / month** (if using volume)

---

## 3) Application infrastructure (context)

### App + worker droplet
- 2 vCPU / 4GB RAM
- API + workers + Redis (local)

Estimated:
- **$24 / month**

### Managed Postgres
- Basic tier

Estimated:
- **$15–$30 / month**

### Spaces (uploads + PDFs)
- Low storage + egress

Estimated:
- **$5–$10 / month**

---

## 4) Total monthly infrastructure estimate

### MVP (low usage)

| Component | Monthly Cost |
|---------|---------------|
| App + worker droplet | $24 |
| Observability droplet | $24–$48 |
| Managed Postgres | $15–$30 |
| Spaces | $5–$10 |
| Backups / volumes | $5–$15 |
| **Total** | **~$75–$125** |

---

### Growth (higher usage)

| Component | Monthly Cost |
|---------|---------------|
| 2 API droplets | $48 |
| 2–3 worker droplets | $48–$72 |
| Observability droplet | $48 |
| Managed Postgres (mid tier) | $30–$60 |
| Managed Redis | $30–$60 |
| Spaces | $10–$20 |
| Load balancer | $12 |
| **Total** | **~$175–$300+** |

---

## 5) Cost control levers

- Reduce log verbosity
- Shorten retention window
- Archive old logs to Spaces
- Disable tracing for non-critical endpoints
- Sample traces (not 100%)

---

## 6) Proposal-ready summary

**Observability (self-hosted):**
- Open-source stack (Grafana, Prometheus, Loki, Tempo)
- 1 small droplet
- Expected cost: **$25–$50 / month**
- Eliminates manual log inspection
- Provides auditable recommendation traces

This cost scales slowly and predictably.
