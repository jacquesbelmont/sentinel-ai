# 🚀 Sentinel-AI - Guia de Início Rápido

> **Comece a desenvolver em menos de 10 minutos!**

---

## 📋 Pré-requisitos

Antes de começar, certifique-se de ter:

- ✅ Python 3.11 ou superior
- ✅ Docker & Docker Compose (recomendado)
- ✅ Git
- ✅ API Keys:
  - Anthropic (Claude)
  - OpenAI (Embeddings)
  - Cohere (Reranking)
  - LangSmith (opcional, para observabilidade)

---

## ⚡ Setup em 3 Passos

### Passo 1: Clone e Configure

```bash
# Clone o repositório
git clone https://github.com/your-username/sentinel-ai.git
cd sentinel-ai

# Copie o arquivo de ambiente
cp .env.example .env

# Edite .env e adicione suas API keys
nano .env  # ou use seu editor favorito
```

**Variáveis obrigatórias no .env**:
```bash
# Mínimo para começar
ANTHROPIC_API_KEY="sk-ant-api03-..."
OPENAI_API_KEY="sk-..."
COHERE_API_KEY="..."

# Use os valores padrão para desenvolvimento local
DATABASE_URL="postgresql+asyncpg://sentinel:sentinel123@localhost:5432/sentinel_db"
REDIS_URL="redis://localhost:6379/0"
WEAVIATE_URL="http://localhost:8080"
```

### Passo 2: Execute o Setup Automático

```bash
# Tornar o script executável
chmod +x scripts/setup/quick_start.sh

# Executar setup
bash scripts/setup/quick_start.sh
```

O script vai:
1. ✅ Verificar todas as dependências
2. ✅ Instalar Poetry e dependências Python
3. ✅ Criar estrutura de diretórios
4. ✅ Iniciar containers Docker (PostgreSQL, Redis, Weaviate)
5. ✅ Inicializar banco de dados

**Tempo esperado**: ~5 minutos

### Passo 3: Iniciar a API

```bash
# Opção 1: Modo desenvolvimento (hot reload)
poetry run uvicorn src.api.main:app --reload

# Opção 2: Com Docker Compose
docker-compose up api

# A API estará disponível em:
# http://localhost:8000
```

---

## ✅ Verificar se Tudo Está Funcionando

### 1. Health Check

```bash
curl http://localhost:8000/health
```

**Resposta esperada**:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "checks": {
    "database": "ok",
    "redis": "ok",
    "weaviate": "ok"
  }
}
```

### 2. Explorar a API

Abra no navegador:
```
http://localhost:8000/docs
```

Você verá a documentação interativa (Swagger UI) com todos os endpoints disponíveis.

### 3. Teste Básico (Upload de Documento)

```bash
# Preparar um documento de teste
echo "This is a sample financial invoice..." > /tmp/test_invoice.txt

# Processar o documento
curl -X POST "http://localhost:8000/api/v1/documents/process" \
  -F "file=@/tmp/test_invoice.txt" \
  -F "sector=fintech"
```

**Resposta esperada**:
```json
{
  "document_id": "uuid-here",
  "status": "processing",
  "message": "Document submitted for processing"
}
```

---

## 🧪 Rodar os Testes

```bash
# Todos os testes
poetry run pytest

# Com cobertura
poetry run pytest --cov=src --cov-report=html

# Apenas testes rápidos (sem evals)
poetry run pytest -m "not evals"

# Ver relatório de cobertura
open htmlcov/index.html  # macOS
# ou
xdg-open htmlcov/index.html  # Linux
```

---

## 📊 Acessar Dashboards de Monitoramento

### Prometheus (Métricas)
```
http://localhost:9090
```

### Grafana (Visualizações)
```
http://localhost:3000
Usuário: admin
Senha: admin
```

### pgAdmin (Banco de Dados)
```bash
# Iniciar pgAdmin (opcional)
docker-compose --profile tools up pgadmin

# Acesse: http://localhost:5050
# Email: admin@sentinel-ai.com
# Senha: admin
```

---

## 📁 Estrutura do Projeto

```
sentinel-ai/
├── src/                    # Código fonte
│   ├── agents/            # Agentes LangGraph
│   ├── api/               # FastAPI endpoints
│   ├── core/              # Config, database, logging
│   ├── rag/               # Pipeline RAG
│   └── mcp/               # MCP Server
├── tests/                 # Testes
│   ├── unit/             # Testes unitários
│   ├── integration/      # Testes de integração
│   └── evals/            # Avaliações de qualidade
├── docs/                  # Documentação
│   ├── architecture/     # Decisões técnicas
│   ├── api/              # Spec da API
│   └── guides/           # Guias de uso
├── infra/                 # Infraestrutura
│   ├── docker/           # Dockerfiles
│   ├── terraform/        # IaC para deploy
│   └── monitoring/       # Configs de monitoramento
├── data/                  # Dados e samples
│   ├── samples/          # Documentos de exemplo
│   └── uploads/          # Upload temporário
└── scripts/               # Scripts de automação
    └── setup/            # Scripts de setup
```

---

## 🎓 Próximos Passos

### 1. Entender a Arquitetura

Leia os documentos essenciais:

```bash
# Arquitetura técnica completa
docs/architecture/ARCHITECTURE.md

# Plano de desenvolvimento (6-8 semanas)
docs/DEVELOPMENT_PLAN.md

# Integração com aios-core
docs/AIOS_INTEGRATION.md
```

### 2. Explorar os Agentes

Os agentes são o coração do sistema. Comece pelo mais simples:

```python
# src/agents/triage/agent.py
from src.agents.triage.agent import TriageAgent

# Classificar um documento
agent = TriageAgent()
sector = await agent.classify("This is an invoice for...")
print(sector)  # Output: "fintech"
```

### 3. Testar o RAG Pipeline

```python
# src/rag/ingestion/pipeline.py
from src.rag.ingestion.pipeline import IngestionPipeline

# Ingerir um documento
pipeline = IngestionPipeline()
doc_id = await pipeline.ingest_document(
    file_path="data/samples/fintech/invoice_01.pdf",
    sector="fintech"
)
```

### 4. Adicionar Seu Primeiro Agente

Siga o guia em `docs/guides/creating_agents.md` para criar um novo agente especializado.

---

## 🐛 Troubleshooting

### Problema: Docker containers não sobem

**Solução**:
```bash
# Verificar logs
docker-compose logs

# Limpar containers e volumes
docker-compose down -v

# Recriar tudo
docker-compose up -d --build
```

### Problema: Erro ao conectar no Weaviate

**Solução**:
```bash
# Verificar se o Weaviate está rodando
docker ps | grep weaviate

# Verificar health
curl http://localhost:8080/v1/.well-known/ready

# Reiniciar apenas o Weaviate
docker-compose restart weaviate
```

### Problema: Migrações do banco falharam

**Solução**:
```bash
# Dropar e recriar o banco
docker-compose down postgres
docker volume rm sentinel-ai_postgres_data
docker-compose up -d postgres

# Aguardar 10s e rodar migrações
sleep 10
poetry run alembic upgrade head
```

### Problema: API Keys inválidas

**Solução**:
```bash
# Verificar se as keys estão no .env
cat .env | grep API_KEY

# Testar Claude API manualmente
curl https://api.anthropic.com/v1/messages \
  -H "x-api-key: $ANTHROPIC_API_KEY" \
  -H "anthropic-version: 2023-06-01" \
  -H "content-type: application/json" \
  -d '{
    "model": "claude-3-5-sonnet-20241022",
    "max_tokens": 100,
    "messages": [{"role": "user", "content": "Hello"}]
  }'
```

---

## 📞 Suporte e Recursos

### Documentação
- **Arquitetura**: `docs/architecture/ARCHITECTURE.md`
- **API Docs**: `http://localhost:8000/docs`
- **Development Plan**: `docs/DEVELOPMENT_PLAN.md`

### Comunidade
- **Issues**: [GitHub Issues](https://github.com/your-username/sentinel-ai/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-username/sentinel-ai/discussions)

### Recursos de Aprendizado
- [LangGraph Docs](https://langchain-ai.github.io/langgraph/)
- [FastAPI Docs](https://fastapi.tiangolo.com/)
- [Weaviate Academy](https://weaviate.io/developers/academy)

---

## 🎯 Checklist de Primeira Vez

Antes de começar a desenvolver, certifique-se:

- [ ] Todos os containers estão rodando (postgres, redis, weaviate)
- [ ] Health check retorna `200 OK`
- [ ] API docs acessível em `/docs`
- [ ] Consegue rodar `poetry run pytest` sem erros
- [ ] Leu `docs/architecture/ARCHITECTURE.md`
- [ ] Leu `docs/DEVELOPMENT_PLAN.md`
- [ ] Configurou seu editor (VS Code, PyCharm, etc.)
- [ ] Instalou extensões recomendadas (Python, Docker, etc.)

---

## 🚀 Você Está Pronto!

Agora você tem:
- ✅ Ambiente completo funcionando
- ✅ Documentação técnica
- ✅ Plano de desenvolvimento de 6-8 semanas
- ✅ Ferramentas de monitoramento
- ✅ Framework de testes

**Próximo passo**: Comece pela **Semana 1** do plano de desenvolvimento!

```bash
# Abra o plano
code docs/DEVELOPMENT_PLAN.md

# Ou
cat docs/DEVELOPMENT_PLAN.md | less
```

---

**Happy coding! 🎉**

*Se tiver dúvidas, abra uma issue no GitHub ou consulte a documentação.*
