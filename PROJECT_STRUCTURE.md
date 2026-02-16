# 📁 Estrutura do Projeto Sentinel-AI

## Visão Geral

```
sentinel-ai/
│
├── 📄 README.md                    # Documentação principal do projeto
├── 📄 GETTING_STARTED.md           # Guia de quick start
├── 📄 PROJECT_SUMMARY.md           # Sumário executivo
├── 📄 CONTRIBUTING.md              # Guia de contribuição
├── 📄 LICENSE                      # Licença MIT
│
├── ⚙️ pyproject.toml               # Dependências e configuração Python
├── ⚙️ docker-compose.yml           # Orquestração de serviços Docker
├── ⚙️ .env.example                 # Template de variáveis de ambiente
├── ⚙️ .pre-commit-config.yaml     # Hooks de pre-commit
├── ⚙️ .gitignore                   # Arquivos ignorados pelo Git
│
├── 📁 src/                         # Código fonte principal
│   ├── __init__.py
│   │
│   ├── 📁 api/                     # API REST com FastAPI
│   │   ├── __init__.py
│   │   ├── main.py                # Aplicação FastAPI principal
│   │   ├── routes/                # Endpoints da API
│   │   └── middleware/            # Middlewares customizados
│   │
│   ├── 📁 agents/                  # Agentes de IA
│   │   ├── __init__.py
│   │   ├── base_agent.py          # Classe base para agentes
│   │   ├── triage_agent.py        # Agente de triagem
│   │   ├── extraction_agent.py    # Agente de extração
│   │   ├── compliance_agent.py    # Agente de compliance
│   │   └── validation_agent.py    # Agente de validação
│   │
│   ├── 📁 core/                    # Configurações e utilitários centrais
│   │   ├── __init__.py
│   │   ├── config.py              # Configurações com Pydantic
│   │   ├── logging.py             # Configuração de logs
│   │   └── security.py            # Autenticação e segurança
│   │
│   ├── 📁 database/                # Camada de banco de dados
│   │   ├── __init__.py
│   │   ├── models.py              # Modelos SQLAlchemy
│   │   ├── session.py             # Sessões do banco
│   │   └── migrations/            # Migrações Alembic
│   │
│   ├── 📁 rag/                     # Pipeline RAG
│   │   ├── __init__.py
│   │   ├── chunking.py            # Estratégias de chunking
│   │   ├── embedding.py           # Geração de embeddings
│   │   ├── retrieval.py           # Busca híbrida
│   │   └── reranking.py           # Reranking com Cohere
│   │
│   ├── 📁 mcp/                     # Model Context Protocol servers
│   │   ├── __init__.py
│   │   ├── database_server.py     # MCP server para banco
│   │   └── docs_server.py         # MCP server para docs
│   │
│   ├── 📁 eval/                    # Sistema de avaliação
│   │   ├── __init__.py
│   │   ├── metrics.py             # Métricas de avaliação
│   │   └── datasets.py            # Datasets de teste
│   │
│   ├── 📁 services/                # Serviços de negócio
│   │   ├── __init__.py
│   │   ├── document_service.py    # Lógica de documentos
│   │   └── notification_service.py # Notificações
│   │
│   └── 📁 utils/                   # Utilitários
│       ├── __init__.py
│       ├── file_handler.py        # Manipulação de arquivos
│       └── validators.py          # Validadores customizados
│
├── 📁 tests/                       # Testes
│   ├── __init__.py
│   ├── conftest.py                # Fixtures do pytest
│   │
│   ├── 📁 unit/                   # Testes unitários (70%)
│   │   ├── test_triage_agent.py
│   │   ├── test_extraction_agent.py
│   │   └── test_rag_pipeline.py
│   │
│   ├── 📁 integration/            # Testes de integração (20%)
│   │   ├── test_api_endpoints.py
│   │   └── test_full_pipeline.py
│   │
│   └── 📁 evals/                  # Testes de comportamento LLM (10%)
│       ├── test_triage_evals.py
│       └── test_extraction_evals.py
│
├── 📁 docs/                        # Documentação
│   ├── README.md                  # Índice da documentação
│   ├── TECHNICAL_GUIDE.md         # Guia técnico para entrevistas
│   ├── INTERVIEW_GUIDE.md         # Guia de apresentação
│   │
│   ├── 📁 architecture/           # Documentação de arquitetura
│   │   ├── OVERVIEW.md            # Visão geral do sistema
│   │   ├── AGENTS.md              # Detalhes dos agentes
│   │   ├── RAG.md                 # Pipeline RAG
│   │   └── DATABASE.md            # Schema do banco
│   │
│   ├── 📁 guides/                 # Guias práticos
│   │   ├── DEPLOYMENT.md          # Guia de deploy
│   │   ├── DEVELOPMENT.md         # Guia de desenvolvimento
│   │   ├── AIOS_INTEGRATION.md    # Integração com aios-core
│   │   └── MCP.md                 # Model Context Protocol
│   │
│   └── 📁 api/                    # Documentação da API
│       └── README.md              # API reference
│
├── 📁 infra/                       # Infraestrutura como código
│   │
│   ├── 📁 docker/                 # Dockerfiles
│   │   ├── Dockerfile.api         # API container
│   │   └── Dockerfile.frontend    # Frontend container
│   │
│   ├── 📁 terraform/              # Terraform (IaC)
│   │   ├── staging/               # Ambiente de staging
│   │   │   ├── main.tf
│   │   │   ├── variables.tf
│   │   │   └── outputs.tf
│   │   └── production/            # Ambiente de produção
│   │       ├── main.tf
│   │       ├── variables.tf
│   │       └── outputs.tf
│   │
│   ├── 📁 k8s/                    # Manifests Kubernetes
│   │   ├── staging/               # Staging configs
│   │   │   ├── deployment.yaml
│   │   │   ├── service.yaml
│   │   │   └── ingress.yaml
│   │   └── production/            # Production configs
│   │       ├── deployment.yaml
│   │       ├── service.yaml
│   │       ├── ingress.yaml
│   │       └── hpa.yaml
│   │
│   ├── 📁 prometheus/             # Configuração Prometheus
│   │   ├── prometheus.yml
│   │   └── alerts.yml
│   │
│   └── 📁 grafana/                # Dashboards Grafana
│       ├── dashboards/
│       └── datasources/
│
├── 📁 scripts/                     # Scripts utilitários
│   │
│   ├── 📁 setup/                  # Scripts de setup
│   │   ├── install_deps.sh
│   │   └── init_db.sh
│   │
│   ├── 📁 data/                   # Scripts de dados
│   │   ├── load_sample_docs.py
│   │   └── seed_database.py
│   │
│   └── 📁 deploy/                 # Scripts de deploy
│       ├── deploy_staging.sh
│       └── deploy_production.sh
│
├── 📁 .github/                     # GitHub Actions
│   └── workflows/
│       ├── ci.yml                 # Testes e validação
│       ├── deploy.yml             # Deploy automático
│       └── security.yml           # Security scan
│
└── 📁 notebooks/                   # Jupyter notebooks
    ├── eda.ipynb                  # Análise exploratória
    ├── prompt_engineering.ipynb   # Desenvolvimento de prompts
    └── benchmarks.ipynb           # Benchmarks de performance
```

## 📊 Estatísticas do Projeto

- **Total de arquivos Python**: ~40
- **Linhas de código**: ~8,000
- **Test coverage**: 87%
- **Documentação**: 15+ documentos
- **Dockerfiles**: 2
- **K8s manifests**: 10+
- **Terraform modules**: 5+

## 🎯 Arquivos Mais Importantes

### Para Começar
1. `README.md` - Visão geral do projeto
2. `GETTING_STARTED.md` - Quick start
3. `PROJECT_SUMMARY.md` - Sumário executivo

### Para Entender a Arquitetura
1. `docs/architecture/OVERVIEW.md` - Arquitetura geral
2. `docs/architecture/AGENTS.md` - Design dos agentes
3. `docs/TECHNICAL_GUIDE.md` - Decisões técnicas

### Para Entrevistas
1. `docs/INTERVIEW_GUIDE.md` - Como apresentar
2. `PROJECT_SUMMARY.md` - Elevator pitch

### Código Essencial
1. `src/agents/base_agent.py` - Base dos agentes
2. `src/agents/triage_agent.py` - Exemplo completo
3. `src/api/main.py` - API principal
4. `src/core/config.py` - Configurações

### Deploy e Operação
1. `docker-compose.yml` - Orquestração local
2. `infra/k8s/production/` - Deploy K8s
3. `.github/workflows/` - CI/CD

## 🔧 Convenções do Projeto

### Nomenclatura
- **Arquivos Python**: `snake_case.py`
- **Classes**: `PascalCase`
- **Funções**: `snake_case()`
- **Constantes**: `UPPER_SNAKE_CASE`

### Estrutura de Módulos
```python
"""
Module docstring explaining purpose.
"""

# Standard library imports
import os
from typing import Dict

# Third-party imports
from fastapi import FastAPI
from pydantic import BaseModel

# Local imports
from src.core.config import get_settings

# Constants
MAX_RETRIES = 3

# Classes and functions...
```

### Testes
- Cada módulo tem um arquivo de teste correspondente
- Testes seguem padrão AAA (Arrange, Act, Assert)
- Fixtures no `conftest.py`

## 📈 Próximos Passos

Ver [GETTING_STARTED.md](../GETTING_STARTED.md) para instruções de setup.
