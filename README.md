# Sentinel AI | Regulatory Document Automation

**Multi-agent architecture for AI-assisted regulatory document processing and audit-oriented workflows.**

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-238636)

## Business problem

Regulated organizations need to process documents consistently while maintaining human oversight and traceability. Sentinel AI explores how document retrieval, model orchestration and structured back-office workflows could support that process.

## Documented architecture

| Area | Technologies considered in the project |
|---|---|
| Application | Python, FastAPI, LangGraph, MCP |
| Retrieval and storage | Weaviate, PostgreSQL |
| AI integrations | Cohere, Anthropic Claude |
| Observability | LangSmith, Prometheus, Grafana |
| Infrastructure | Docker, Terraform, Kubernetes, GitHub Actions |

The table describes the design and planned stack, not a guarantee that every integration is fully implemented or deployed.

## Getting started

```bash
git clone https://github.com/jacquesbelmont/sentinel-ai.git
cd sentinel-ai
cp .env.example .env
docker compose up -d
```

Review [Getting started](GETTING_STARTED.md) and [Quickstart](QUICKSTART.md) before running. Configure only your own credentials and use synthetic documents.

## Technical documentation

- [Architecture](ARCHITECTURE.md) and [development plan](DEVELOPMENT_PLAN.md)
- [Technical guide](TECHNICAL_GUIDE.md)
- [Deployment](DEPLOYMENT.md)
- [AIOS integration](AIOS_INTEGRATION.md)
- `src/` and `tests/` — implementation and test scaffolding.

## Scope and validation

This is an engineering portfolio project. Earlier documentation included illustrative estimates for automation, accuracy, costs and throughput; those numbers should not be treated as measured benchmarks without reproducible datasets, baselines and logs. No regulatory compliance certification or deployment is asserted.

## License

[MIT](LICENSE).

[Author: Jacques Belmont](https://github.com/jacquesbelmont)
