# CloudOps — Infrastructure Monitoring & Incident Management

CloudOps is an asynchronous infrastructure monitoring
platform that detects service failures, tracks response
latency, manages incidents automatically, and exposes
operational metrics for observability.

Inspired by modern infrastructure monitoring and
site reliability engineering platforms.

## Key Features

- RESTful service registration and management
- Concurrent HTTP health checks using asyncio and HTTPX
- Configurable monitoring intervals and request timeouts
- Automatic outage detection and incident creation
- Duplicate incident prevention
- Automatic incident resolution upon service recovery
- Persistent health check and incident history
- Prometheus metrics instrumentation
- Provisioned Grafana monitoring dashboard
- Docker Compose deployment configuration
- GitHub Actions continuous integration
- Automated tests and reproducible performance benchmarks

## System Architecture

```mermaid
flowchart TD
    Client[Client / Swagger UI] --> API[FastAPI REST API]
    API --> DB[(PostgreSQL / SQLite)]
    Scheduler[Background Scheduler] --> Engine[Async Monitoring Engine]
    DB --> Scheduler
    Engine --> Services[Registered HTTP Services]
    Engine --> Incident[Incident Management]
    Incident --> DB
    Engine --> Metrics[Prometheus Metrics Endpoint]
    Incident --> Metrics
    Metrics --> Prometheus[Prometheus]
    Prometheus --> Grafana[Grafana Dashboard]
```

## Technology Stack

| Category | Technologies |
|---|---|
| Language | Python 3.12 |
| Backend | FastAPI, Uvicorn |
| Concurrency | asyncio, HTTPX |
| Database | PostgreSQL, SQLite |
| ORM | SQLAlchemy Async |
| Database Drivers | asyncpg, aiosqlite |
| Validation | Pydantic |
| Observability | Prometheus, Grafana |
| Logging | structlog |
| Containerization | Docker, Docker Compose |
| Testing | pytest, pytest-asyncio |
| CI | GitHub Actions |
| Dependency Management | uv |

## Performance Benchmark

A controlled local benchmark executed 20 HTTP health
checks against a simulated service with a two-second
response delay.

| Metric | Result |
|---|---:|
| Sequential execution | 40.14 seconds |
| Concurrent execution | 2.06 seconds |
| Speedup | 19.50x |
| Execution time reduction | 94.87% |
| Successful requests | 100% |

The monitoring engine uses bounded concurrency to
control simultaneous requests and reduce total
monitoring execution time.

See [Benchmark Documentation](docs/BENCHMARK.md)
for methodology and limitations.

## Incident Management

CloudOps tracks consecutive service failures and
automatically manages the incident lifecycle.

```mermaid
stateDiagram-v2
    [*] --> Unknown
    Unknown --> Healthy: Successful check
    Unknown --> Degraded: Failed check
    Healthy --> Degraded: First failure
    Degraded --> Down: Failure threshold reached
    Degraded --> Healthy: Successful check
    Down --> Down: Additional failures
    Down --> Healthy: Incident resolved
```

Default configuration:

- Monitoring interval: 15 seconds
- Request timeout: 5 seconds
- Failure threshold: 3 consecutive failures
- Maximum monitoring concurrency: 20

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | /health | Application health |
| POST | /api/v1/services | Register service |
| GET | /api/v1/services | List services |
| GET | /api/v1/services/{id} | Retrieve service |
| DELETE | /api/v1/services/{id} | Delete service |
| GET | /api/v1/health-checks | Health check history |
| GET | /api/v1/incidents | Incident history |
| GET | /metrics/ | Prometheus metrics |
| GET | /docs | Interactive API documentation |

## Project Structure

```text
cloudops/
├── app/
│   ├── api/
│   ├── core/
│   ├── db/
│   ├── models/
│   ├── schemas/
│   ├── services/
│   ├── monitoring/
│   └── main.py
├── demo_services/
├── infrastructure/
│   ├── prometheus/
│   └── grafana/
├── tests/
├── docs/
├── .github/workflows/
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── uv.lock
```

## Local Development

Requirements:

- Python 3.12
- uv
- Git

Clone the repository and install dependencies:

```bash
git clone https://github.com/SSANKPAL7699/cloudops.git
cd cloudops
uv sync --frozen
```

Configure a local SQLite database:

```bash
cp .env.example .env

export DATABASE_URL=sqlite+aiosqlite:///./cloudops.db

uv run python -m app.db.init_db

uv run python -m uvicorn app.main:app --reload
```

Open the interactive API documentation:

http://localhost:8000/docs

## Run the Demo

Start the simulated service in another terminal:

```bash
uv run python -m uvicorn demo_services.mock_service:app --port 8001
```

Register the demo service:

```bash
curl -X POST http://localhost:8000/api/v1/services \
  -H "Content-Type: application/json" \
  -d '{"name":"Demo API","url":"http://127.0.0.1:8001/health"}'
```

Simulate an outage:

```bash
curl -X PUT http://localhost:8001/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"failure"}'
```

Wait for three failed monitoring cycles.

Inspect incidents:

```bash
curl http://localhost:8000/api/v1/incidents
```

Restore the service:

```bash
curl -X PUT http://localhost:8001/mode \
  -H "Content-Type: application/json" \
  -d '{"mode":"healthy"}'
```

The next successful health check automatically
resolves the open incident.

## Docker Deployment

The Docker Compose configuration defines five services:

- CloudOps backend
- PostgreSQL
- Demo HTTP service
- Prometheus
- Grafana

Stop any conflicting local servers before starting:

```bash
docker compose up --build -d
```

When registering the containerized demo service,
use the internal Docker network URL:

```text
http://demo-service:8001/health
```

| Application | URL |
|---|---|
| CloudOps API | http://localhost:8000 |
| Swagger UI | http://localhost:8000/docs |
| Demo Service | http://localhost:8001/docs |
| Prometheus | http://localhost:9090 |
| Grafana | http://localhost:3000 |

Local Grafana credentials:

- Username: admin
- Password: cloudops_dev

## Testing

Run automated tests:

```bash
uv run python -m pytest tests/ -v
```

Verified local results: 18 tests passed.

Test coverage includes:

- HTTP status classification
- Connection failure handling
- Request timeout handling
- Concurrency limits
- Result ordering
- Incident creation
- Duplicate incident prevention
- Service recovery

Run the performance benchmark while the demo
service is running:

```bash
uv run python -m demo_services.benchmark
```

## Continuous Integration

GitHub Actions is configured to:

- Install locked dependencies
- Execute automated tests
- Initialize the database
- Validate Grafana dashboard JSON
- Validate Docker Compose configuration
- Build the application image
- Test PostgreSQL-backed service monitoring
- Verify Prometheus metrics

## Engineering Design Decisions

- Asynchronous I/O for network-bound monitoring workloads.
- Semaphore-based concurrency control to limit resource usage.
- Consecutive failure thresholds to reduce transient alerts.
- Transactional database updates for incident persistence.
- Modular architecture separating APIs, monitoring,
  business logic and database operations.
- Single-worker scheduling to avoid duplicate monitoring loops.

## Current Status and Limitations

Verified locally:

- SQLite-backed monitoring
- Automatic incident creation and resolution
- Live Prometheus metrics endpoint
- 18 automated tests
- Controlled concurrency benchmark
- Docker Compose configuration validation

Pending runtime verification:

- Full Docker deployment
- PostgreSQL integration through remote CI
- Live Grafana dashboard

CloudOps is a development-stage engineering project.
Authentication, SSRF protection, distributed scheduling,
database migrations, data retention and production
deployment are future improvements.

Run only in trusted local development environments.
Do not expose the unauthenticated API publicly.

## Author

Shreya Shirish Sankpal

MS Computer Science — Binghamton University, SUNY

GitHub: https://github.com/SSANKPAL7699
