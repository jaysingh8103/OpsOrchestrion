# Monitoring & Observability

OpsOrchestrion is designed with an "Observability First" mindset. The platform provides a comprehensive monitoring stack using **Prometheus**, **Grafana**, and **Structured Logging** to ensure full visibility into autonomous operations, agent decisions, and system health.

## Table of Contents
- [Architecture](#architecture)
- [Metrics (Prometheus)](#metrics-prometheus)
- [Dashboards (Grafana)](#dashboards-grafana)
- [Structured Logging](#structured-logging)
- [Distributed Tracing](#distributed-tracing)
- [Alerting](#alerting)

---

## Architecture

The observability stack consists of three main pillars:

1.  **Metrics**: Time-series data collected by Prometheus for aggregation and alerting.
2.  **Logs**: Structured JSON logs emitted by the application for debugging and auditing.
3.  **Traces**: Correlation IDs tracking requests across the entire lifecycle of an event.

All components run as Docker containers and are pre-configured in `docker-compose.yml`.

| Component | URL | Default Creds | Purpose |
|-----------|-----|---------------|---------|
| **Prometheus** | `http://localhost:9090` | N/A | Metric collection & storage |
| **Grafana** | `http://localhost:3000` | `admin` / `admin` | Visualization dashboards |
| **API Metrics** | `http://localhost:8000/metrics` | N/A | Raw metrics endpoint |

---

## Metrics (Prometheus)

The platform exposes Prometheus-compatible metrics at `/metrics`. These are automatically scraped by the Prometheus container.

### Key Metrics

#### Event Processing
-   `opsorchestrion_events_total` (Counter): Total number of events received.
    -   Labels: `event_type` (e.g., `ci_failure`, `infra_drift`), `source`.
-   `opsorchestrion_event_duration_seconds` (Histogram): Time taken to process an event from ingestion to resolution.
    -   Labels: `event_type`.

#### Business Metrics
-   `opsorchestrion_autonomous_resolution_rate`: Percentage of incidents resolved without human intervention.
-   `opsorchestrion_risk_score_average`: Average risk score of processed events.

### Query Examples

**Rate of Incoming Events (per minute):**
```promql
rate(opsorchestrion_events_total[1m])
```

**95th Percentile Processing Time:**
```promql
histogram_quantile(0.95, sum(rate(opsorchestrion_event_duration_seconds_bucket[5m])) by (le))
```

---

## Dashboards (Grafana)

Grafana is pre-configured to visualize the metrics collected by Prometheus.

### Default Dashboards

1.  **Platform Overview**: High-level health, total events, and system uptime.
2.  **Incident Command**: Detailed view of active incidents, current risk levels, and agent activities.
3.  **Agent Performance**: Metrics specific to agent execution (tool usage, success rates).

To access:
1.  Navigate to `http://localhost:3000`.
2.  Login with `admin` / `admin`.
3.  Go to **Dashboards** > **Browse**.

---

## Structured Logging

We use **structlog** to produce structured, context-rich logs. This allows for easy filtering and analysis in log management systems.

### Format

**Development**: Colorized, human-readable console output.
**Production**: JSON content for ingestion by Splunk, ELK, or Datadog.

### Log Context
Every log entry automatically includes:
-   `timestamp`: ISO 8601 time.
-   `level`: Severity (INFO, ERROR, WARNING).
-   `service`: Service name.
-   `correlation_id`: Unique ID for the request trace.
-   `event_id`: (If applicable) ID of the event being processed.

### Example Log Entry

```json
{
  "timestamp": "2023-10-27T10:00:00.123Z",
  "level": "info",
  "event": "risk_assessment_completed",
  "correlation_id": "550e8400-e29b-41d4-a716-446655440000",
  "event_id": "evt_12345",
  "risk_score": 25,
  "action": "auto_execute",
  "agent": "ci_cd_agent"
}
```

---

## Distributed Tracing

To debug complex, multi-agent workflows, we implement distributed tracing via **Correlation IDs**.

1.  **Ingestion**: A `correlation_id` is assigned (or extracted from headers) when an event hits the API.
2.  **Propagation**: This ID is passed to every function, agent, and tool execution via context variables.
3.  **Logging**: All logs are tagged with this ID.

### Tracing a Request

To trace an event from start to finish, simply grep the logs for its correlation ID:

```bash
docker-compose logs | grep "550e8400-e29b-41d4-a716-446655440000"
```

---

## Alerting

Prometheus Alertmanager can be configured to send notifications based on metric thresholds.

### Recommended Alerts

1.  **High Error Rate**: `rate(opsorchestrion_events_failed_total[5m]) > 0.1`
2.  **Processing Latency Spike**: P95 latency > 5 seconds.
3.  **Agent Unresponsive**: No heartbeats from agent workers for 2 minutes.

Configure these in `monitoring/alertmanager.yml` (if enabled).
