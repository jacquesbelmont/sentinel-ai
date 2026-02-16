# 📚 Sentinel-AI: Índice Master de Documentação

> **Guia completo de navegação do projeto**

---

## 🎯 Por Onde Começar?

### Se você é novo no projeto:
1. 📖 [README.md](../README.md) - Visão geral e features
2. 🚀 [QUICKSTART.md](../QUICKSTART.md) - Setup em 10 minutos
3. 🏗️ [ARCHITECTURE.md](architecture/ARCHITECTURE.md) - Entenda como funciona

### Se você vai desenvolver:
1. 📅 [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) - Plano de 6-8 semanas
2. 🤖 [AIOS_INTEGRATION.md](AIOS_INTEGRATION.md) - Usar aios-core
3. 📝 [CONTRIBUTING.md](../CONTRIBUTING.md) - Guia de contribuição

### Se você vai fazer deploy:
1. 🐳 [Docker Guide](deployment/docker.md)
2. ☁️ [Cloud Deployment](deployment/aws.md)
3. 📊 [Monitoring Setup](guides/observability.md)

---

## 📂 Estrutura de Documentação

### 📁 `/docs/` (Raiz)

| Arquivo | Descrição | Quando Ler |
|---------|-----------|------------|
| **QUICKSTART.md** | Setup rápido (< 10 min) | Primeira vez no projeto |
| **DEVELOPMENT_PLAN.md** | Cronograma de 6-8 semanas | Planejando desenvolvimento |
| **AIOS_INTEGRATION.md** | Integração com aios-core | Usar IA para acelerar dev |
| **INDEX.md** | Este arquivo | Navegação |

### 📁 `/docs/architecture/`

Documentação técnica aprofundada:

| Arquivo | Descrição | Público-Alvo |
|---------|-----------|--------------|
| **ARCHITECTURE.md** | Arquitetura completa do sistema | Todos os devs |
| **agent-flow.md** | Fluxo detalhado dos agentes | AI Engineers |
| **rag-pipeline.md** | Pipeline RAG end-to-end | ML Engineers |
| **database-schema.md** | Modelos de dados | Backend Devs |
| **decisions/** | ADRs (Architecture Decision Records) | Tech Leads |

### 📁 `/docs/api/`

Especificações da API:

| Arquivo | Descrição | Quando Usar |
|---------|-----------|-------------|
| **openapi.yaml** | Especificação OpenAPI completa | Integração externa |
| **endpoints.md** | Descrição de cada endpoint | Desenvolvimento de features |
| **authentication.md** | Autenticação e autorização | Implementar segurança |
| **rate-limits.md** | Rate limiting e quotas | Produção |

### 📁 `/docs/deployment/`

Guias de infraestrutura e deploy:

| Arquivo | Descrição | Quando Usar |
|---------|-----------|-------------|
| **docker.md** | Setup Docker local | Desenvolvimento |
| **aws.md** | Deploy na AWS (ECS/Fargate) | Produção |
| **gcp.md** | Deploy no GCP (Cloud Run) | Produção |
| **kubernetes.md** | Deploy com K8s | Escala enterprise |
| **terraform/** | IaC para todas as plataformas | Automação |

### 📁 `/docs/guides/`

Tutoriais práticos:

| Arquivo | Descrição | Nível |
|---------|-----------|-------|
| **creating-agents.md** | Como criar um novo agente | Intermediário |
| **rag-optimization.md** | Otimizar pipeline RAG | Avançado |
| **prompt-engineering.md** | Best practices de prompts | Todos |
| **observability.md** | Setup de monitoring | DevOps |
| **security.md** | Boas práticas de segurança | Todos |
| **troubleshooting.md** | Resolver problemas comuns | Todos |

---

## 🗺️ Mapa Mental do Projeto

```
Sentinel-AI
│
├─── 🎯 OBJETIVO: Automatizar documentos regulatórios com IA
│
├─── 🏗️ ARQUITETURA
│    ├─ Multi-Agent System (LangGraph)
│    ├─ RAG Pipeline (Weaviate + Cohere)
│    └─ FastAPI + PostgreSQL
│
├─── 🤖 COMPONENTES PRINCIPAIS
│    ├─ TriageAgent (classifica documentos)
│    ├─ ExtractionAgents (extrai dados estruturados)
│    ├─ ComplianceAgent (valida regras)
│    ├─ ValidationAgent (verifica qualidade)
│    └─ DecisionAgent (aprova/rejeita/escala)
│
├─── 📊 OBSERVABILIDADE
│    ├─ LangSmith (tracing de LLM)
│    ├─ Prometheus (métricas)
│    └─ Grafana (dashboards)
│
└─── 🚀 DEPLOY
     ├─ Docker Compose (dev)
     ├─ AWS ECS (produção)
     └─ Kubernetes (escala)
```

---

## 📖 Guias por Persona

### 👨‍💻 AI Engineer

**Seu foco**: Agentes, RAG, Prompts

**Documentos essenciais**:
1. [ARCHITECTURE.md](architecture/ARCHITECTURE.md) - Seção "Arquitetura de Agentes"
2. [agent-flow.md](architecture/agent-flow.md)
3. [rag-pipeline.md](architecture/rag-pipeline.md)
4. [prompt-engineering.md](guides/prompt-engineering.md)
5. [AIOS_INTEGRATION.md](AIOS_INTEGRATION.md) - Acelerar com IA

**Tarefas comuns**:
- Criar novo agente → `guides/creating-agents.md`
- Otimizar retrieval → `guides/rag-optimization.md`
- Avaliar qualidade → `tests/evals/README.md`

### 🔧 Backend Engineer

**Seu foco**: API, Database, Performance

**Documentos essenciais**:
1. [ARCHITECTURE.md](architecture/ARCHITECTURE.md) - Seção "Modelo de Dados"
2. [api/endpoints.md](api/endpoints.md)
3. [database-schema.md](architecture/database-schema.md)
4. [deployment/docker.md](deployment/docker.md)

**Tarefas comuns**:
- Adicionar endpoint → `api/endpoints.md`
- Otimizar query → `architecture/database-schema.md`
- Setup local → `QUICKSTART.md`

### 🚀 DevOps Engineer

**Seu foco**: Deploy, Monitoring, CI/CD

**Documentos essenciais**:
1. [deployment/README.md](deployment/README.md)
2. [deployment/aws.md](deployment/aws.md)
3. [guides/observability.md](guides/observability.md)
4. [infra/terraform/](../infra/terraform/)

**Tarefas comuns**:
- Deploy AWS → `deployment/aws.md`
- Setup monitoring → `guides/observability.md`
- Troubleshoot → `guides/troubleshooting.md`

### 🎨 Product Manager

**Seu foco**: Features, ROI, Roadmap

**Documentos essenciais**:
1. [README.md](../README.md) - Visão geral e benchmarks
2. [DEVELOPMENT_PLAN.md](DEVELOPMENT_PLAN.md) - Roadmap
3. [api/endpoints.md](api/endpoints.md) - Features disponíveis

**Métricas importantes**:
- ROI: Redução de 85% em custos (README.md)
- Performance: 95% redução em tempo (README.md)
- Qualidade: 94% de precisão (ARCHITECTURE.md)

---

## 🎓 Learning Paths

### Path 1: "Aprender RAG do Zero"

**Duração**: 2-3 semanas

```
Semana 1: Fundamentos
├─ Ler: architecture/rag-pipeline.md
├─ Implementar: src/rag/ingestion/
└─ Testar: tests/unit/test_rag.py

Semana 2: Retrieval
├─ Ler: guides/rag-optimization.md
├─ Implementar: src/rag/retrieval/
└─ Avaliar: tests/evals/test_retrieval.py

Semana 3: Otimização
├─ Benchmark: Medir precisão e latência
├─ Otimizar: Chunking, reranking, caching
└─ Documentar: Aprendizados em CHANGELOG.md
```

### Path 2: "Dominar LangGraph"

**Duração**: 1-2 semanas

```
Semana 1: Básico
├─ Ler: architecture/agent-flow.md
├─ Implementar: TriageAgent
└─ Testar: Unit tests

Semana 2: Avançado
├─ Implementar: Multi-agent orchestration
├─ Adicionar: Human-in-the-loop
└─ Otimizar: Performance e custo
```

### Path 3: "Production-Ready Deployment"

**Duração**: 1 semana

```
Dia 1-2: Local Docker
├─ Seguir: QUICKSTART.md
└─ Validar: Todos os health checks

Dia 3-4: AWS Deploy
├─ Seguir: deployment/aws.md
├─ Setup: Terraform infrastructure
└─ Deploy: Container no ECS

Dia 5: Monitoring
├─ Setup: Prometheus + Grafana
├─ Configurar: Alertas
└─ Testar: Incident response

Dia 6-7: CI/CD
├─ Setup: GitHub Actions
├─ Adicionar: Testes automatizados
└─ Deploy: Auto-deploy em staging
```

---

## 🔍 Como Buscar Informação

### Por Tópico

| Tópico | Onde Encontrar |
|--------|----------------|
| **Agentes IA** | `architecture/agent-flow.md`, `guides/creating-agents.md` |
| **RAG** | `architecture/rag-pipeline.md`, `guides/rag-optimization.md` |
| **API** | `api/endpoints.md`, `api/openapi.yaml` |
| **Database** | `architecture/database-schema.md` |
| **Deploy** | `deployment/*.md` |
| **Monitoring** | `guides/observability.md` |
| **Testes** | `tests/evals/README.md` |
| **Segurança** | `guides/security.md` |

### Por Pergunta Comum

| Pergunta | Resposta Em |
|----------|-------------|
| "Como adicionar um novo agente?" | `guides/creating-agents.md` |
| "Como melhorar o retrieval?" | `guides/rag-optimization.md` |
| "Como fazer deploy em produção?" | `deployment/aws.md` ou `deployment/gcp.md` |
| "Como monitorar custos de LLM?" | `guides/observability.md` |
| "Como rodar testes de qualidade?" | `tests/evals/README.md` |
| "Por que escolheram X ao invés de Y?" | `architecture/decisions/` (ADRs) |

---

## 📝 Convenções de Documentação

### Formato dos Arquivos

- **Markdown**: Todos os docs em `.md`
- **Código**: Blocos com syntax highlighting
- **Diagramas**: Mermaid.js quando possível
- **Links**: Relativos, não absolutos

### Estrutura de um Doc

```markdown
# Título (verbo + substantivo)

> Breve descrição de uma linha

## Visão Geral
[Contexto e objetivo]

## Como Usar
[Instruções práticas]

## Exemplos
[Código funcionando]

## Troubleshooting
[Problemas comuns + soluções]

## Referências
[Links relacionados]
```

### Manutenção

- **Revisar**: Mensalmente
- **Atualizar**: Quando código mudar
- **Deprecar**: Marcar `[DEPRECATED]` no título
- **Versionar**: Adicionar data de última atualização

---

## 🚀 Quick Links

### Começar Agora
- [Setup de 10 minutos](../QUICKSTART.md)
- [Primeiro pull request](../CONTRIBUTING.md)

### Recursos Externos
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Weaviate Academy](https://weaviate.io/developers/academy)

### Comunidade
- [GitHub Issues](https://github.com/your-username/sentinel-ai/issues)
- [Discussions](https://github.com/your-username/sentinel-ai/discussions)
- [Changelog](../CHANGELOG.md)

---

## 📧 Suporte

**Documentação não clara?** Abra uma issue:
```
Título: [DOCS] [Nome do documento] é confuso na seção X
Descrição: [O que não ficou claro + sugestão de melhoria]
```

---

**Última atualização**: Fevereiro 2025

*Este índice é mantido pela comunidade. Contribuições são bem-vindas!*
