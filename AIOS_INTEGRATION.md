# 🤖 Integração Sentinel-AI + aios-core

> **Guia para usar aios-core como seu assistente de desenvolvimento ágil**

---

## 🎯 O que é aios-core?

**aios-core** é um framework de desenvolvimento auto-modificável alimentado por IA que vai:
- Acelerar o desenvolvimento através de agentes especializados
- Gerar código de alta qualidade seguindo padrões do projeto
- Automatizar tarefas repetitivas (testes, docs, refactoring)
- Fornecer expertise em domínios específicos

**GitHub**: https://github.com/jacquesbelmont/aios-core

---

## 🚀 Setup: aios-core + Sentinel-AI

### Passo 1: Instalar aios-core

```bash
# Clone aios-core
git clone https://github.com/jacquesbelmont/aios-core.git
cd aios-core

# Instalar dependências
# (Siga as instruções do README do aios-core)
```

### Passo 2: Configurar para Sentinel-AI

Crie um arquivo de configuração personalizado:

```bash
# sentinel-ai/.aios-config.yaml
project:
  name: "Sentinel-AI"
  type: "ai-engineering"
  description: "Enterprise Document Automation Platform"
  
  tech_stack:
    - python: 3.11+
    - framework: FastAPI
    - ai_libs:
        - langchain
        - langgraph
        - langsmith
    - databases:
        - postgresql
        - weaviate
        - redis
    - deployment:
        - docker
        - terraform
  
  code_standards:
    style: "black"
    linter: "ruff"
    type_checker: "mypy"
    test_framework: "pytest"
    coverage_minimum: 80

  agent_personas:
    - name: "ai_engineer"
      expertise:
        - "LangGraph agent orchestration"
        - "RAG pipeline optimization"
        - "Vector database design"
        - "LLM prompt engineering"
    
    - name: "backend_engineer"
      expertise:
        - "FastAPI best practices"
        - "Async Python patterns"
        - "Database optimization"
        - "API design"
    
    - name: "devops_engineer"
      expertise:
        - "Docker optimization"
        - "Terraform IaC"
        - "CI/CD pipelines"
        - "Monitoring & observability"
```

### Passo 3: Usar aios-core para Desenvolvimento

#### Exemplo 1: Gerar o TriageAgent

```bash
# Prompt para aios-core:
aios-core generate \
  --agent ai_engineer \
  --task "Create TriageAgent that classifies documents into fintech/healthcare/legal sectors" \
  --context "
    - Use LangChain ChatAnthropic
    - Claude 3.5 Sonnet model
    - Temperature 0.0 for consistency
    - Return Literal['fintech', 'healthcare', 'legal']
    - Include confidence score
    - Follow src/agents/triage/ structure
    - Include unit tests
  " \
  --output src/agents/triage/
```

**O que aios-core vai gerar**:
```
src/agents/triage/
├── __init__.py
├── agent.py              # Implementação do TriageAgent
├── schemas.py            # Pydantic models
├── prompts/
│   └── v1.txt           # System prompt versionado
└── tests/
    └── test_triage.py   # Testes unitários
```

#### Exemplo 2: Otimizar RAG Pipeline

```bash
aios-core optimize \
  --agent ai_engineer \
  --target src/rag/retrieval/search.py \
  --goal "Improve retrieval precision to >85% while keeping latency <100ms" \
  --suggestions "
    - Consider query rewriting
    - Evaluate different reranking models
    - Experiment with hybrid search alpha values
    - Add semantic caching
  "
```

#### Exemplo 3: Gerar Testes de Evals

```bash
aios-core generate-evals \
  --agent ai_engineer \
  --component "RAG Pipeline" \
  --metrics "precision,recall,mrr,ndcg" \
  --dataset tests/evals/datasets/retrieval.jsonl \
  --output tests/evals/test_rag_quality.py
```

---

## 🧠 Workflows Específicos com aios-core

### Workflow 1: Desenvolvimento de Novo Agente

**Você**: Quero criar o `FintechExtractionAgent`

**aios-core prompt**:
```
Create FintechExtractionAgent that:
1. Extracts structured data from financial documents
2. Uses Pydantic for output schema (parties, amounts, dates)
3. Implements confidence scoring
4. Includes validation logic
5. Follows the pattern from docs/architecture/ARCHITECTURE.md

Required outputs:
- src/agents/extraction/fintech_agent.py
- src/agents/extraction/schemas.py (FintechEntity)
- src/agents/extraction/prompts/fintech_v1.txt
- tests/agents/extraction/test_fintech_agent.py

Use Claude 3.5 Sonnet with structured output mode.
```

**aios-core response**: Gera todos os arquivos + documentação inline

### Workflow 2: Refactoring de Código

**Você**: Meu código está com muita duplicação

**aios-core prompt**:
```
Refactor src/agents/ to reduce code duplication:
1. Identify common patterns across triage/extraction/validation agents
2. Extract shared logic into base classes
3. Create mixins for common functionality (confidence scoring, error handling)
4. Maintain 100% test coverage
5. Add type hints everywhere

Output:
- src/agents/base.py (BaseAgent class)
- src/agents/mixins.py (ConfidenceMixin, ValidationMixin)
- Updated agent implementations
- Migration guide
```

### Workflow 3: Adicionar Feature Nova

**Você**: Preciso adicionar suporte a imagens em documentos

**aios-core prompt**:
```
Add multimodal support to Sentinel-AI:
1. Extend DocumentPreprocessor to extract images from PDFs
2. Use Claude Vision or GPT-4V to analyze images
3. Merge text + image analysis results
4. Update database schema to store image metadata
5. Add tests with sample documents

Context:
- Current text-only pipeline in src/rag/ingestion/
- Weaviate schema in src/core/database/weaviate_schema.py
- Want to keep same API interface

Implement as a feature flag (ENABLE_MULTIMODAL=true)
```

### Workflow 4: Debugging e Otimização

**Você**: Meu retrieval está lento (200ms+)

**aios-core prompt**:
```
Debug and optimize RAG retrieval performance:

Current state:
- HybridRetriever in src/rag/retrieval/search.py
- Weaviate hybrid search with alpha=0.7
- Cohere reranking on top-20 results
- Current latency: 200-250ms

Goals:
- Target latency: <100ms
- Maintain >85% precision

Analyze:
1. Profile each step (embedding, search, reranking)
2. Identify bottlenecks
3. Suggest optimizations (caching, batch processing, etc.)
4. Implement top 3 optimizations
5. Benchmark before/after
```

---

## 📋 Checklist de Tarefas com aios-core

Use este checklist para cada feature/agente que você desenvolver:

### [ ] Fase 1: Design
- [ ] Descrever feature para aios-core com contexto do projeto
- [ ] Revisar arquitetura sugerida
- [ ] Validar contra ARCHITECTURE.md

### [ ] Fase 2: Implementação
- [ ] aios-core gera código base
- [ ] Revisar e ajustar manualmente
- [ ] Adicionar docstrings e type hints
- [ ] Formatar com black/ruff

### [ ] Fase 3: Testes
- [ ] aios-core gera testes unitários
- [ ] Adicionar edge cases
- [ ] Rodar pytest e verificar coverage (>80%)
- [ ] Adicionar integration tests se necessário

### [ ] Fase 4: Documentação
- [ ] aios-core gera docstrings
- [ ] Atualizar ARCHITECTURE.md se mudou decisões
- [ ] Adicionar exemplos de uso
- [ ] Atualizar CHANGELOG.md

### [ ] Fase 5: Review
- [ ] Code review (pode pedir para aios-core!)
- [ ] Performance check
- [ ] Security check
- [ ] Merge para main

---

## 🎓 Prompts de Exemplo (Copy-Paste Ready)

### 1. Criar API Endpoint

```
Create FastAPI endpoint for document processing:

Path: POST /api/v1/documents/process
Input: 
  - file: UploadFile
  - sector: Literal["fintech", "healthcare", "legal"]
Output:
  - document_id: UUID
  - status: str
  - confidence: float
  - processing_time_ms: int

Requirements:
1. Async handler
2. File validation (size, type)
3. Call LangGraph orchestrator
4. Save to PostgreSQL
5. Return structured response
6. Add error handling
7. Include OpenAPI docs

Location: src/api/routes/documents.py
Follow patterns in src/api/main.py
```

### 2. Implementar Database Model

```
Create SQLAlchemy model for Document:

Fields:
- id: UUID (primary key)
- file_name: str
- file_hash: str (SHA256)
- sector: Enum
- status: Enum (processing/approved/rejected/escalated)
- confidence_score: float
- extracted_data: JSON
- created_at: datetime
- processed_at: datetime

Requirements:
1. Use async SQLAlchemy
2. Add indexes on sector, status, created_at
3. JSON field for flexible extracted_data
4. Relationships to audit_logs table
5. Add __repr__ for debugging

Location: src/core/database/models.py
Follow patterns in docs/architecture/ARCHITECTURE.md
```

### 3. Criar Eval Test Suite

```
Create comprehensive eval test suite for extraction agents:

Coverage:
- FintechExtractionAgent (20 test cases)
- HealthcareExtractionAgent (20 test cases)
- LegalExtractionAgent (20 test cases)

Metrics to evaluate:
- Entity extraction precision/recall
- Confidence score calibration
- Edge cases (missing data, ambiguous text)
- Performance (latency, cost)

Requirements:
1. Load test cases from JSONL files
2. Calculate metrics automatically
3. Assert minimum quality thresholds
4. Generate detailed report
5. Compare against baseline

Location: tests/evals/test_extraction_quality.py
Output report to: tests/evals/results/extraction_report.md
```

---

## 🔄 Ciclo de Desenvolvimento Recomendado

```mermaid
graph TD
    A[Escolher Feature] --> B[Descrever para aios-core]
    B --> C[aios-core gera código]
    C --> D[Revisar e ajustar]
    D --> E[Rodar testes]
    E --> F{Tests Pass?}
    F -->|Não| G[Debug com aios-core]
    G --> D
    F -->|Sim| H[Documentar]
    H --> I[Code Review]
    I --> J[Commit & Push]
```

**Tempo estimado por feature**:
- Sem aios-core: 4-8 horas
- Com aios-core: 1-2 horas ✅

---

## 🎯 Objetivos de Produtividade

Com aios-core, você deve conseguir:

| Semana | Features Completadas | Horas de Trabalho |
|--------|---------------------|-------------------|
| 1 | Setup + TriageAgent | 15-20h |
| 2 | 3 Extraction Agents | 15-20h |
| 3 | RAG Pipeline completo | 15-20h |
| 4 | Retrieval + Reranking | 15-20h |
| 5 | LangGraph Orchestration | 15-20h |
| 6 | MCP Server + Dashboard | 15-20h |
| 7 | Evals + Observability | 15-20h |
| 8 | Deploy + Polish | 15-20h |

**Total**: ~120-160 horas em 8 semanas = **15-20h por semana**

---

## 🛠️ Ferramentas Complementares

### Warp Terminal + aios-core

Warp tem integração nativa com AI. Use para:
- Auto-complete de comandos complexos
- Gerar scripts bash sob demanda
- Debugging de erros

### Windsurf + aios-core

Windsurf (IDE com IA) pode:
- Fazer pair programming
- Revisar seu código em tempo real
- Sugerir melhorias de performance

### Claude Code + MCP

Quando você terminar o MCP Server, Claude Code poderá:
- Processar documentos diretamente da linha de comando
- Gerar relatórios automáticos
- Fazer análises batch

---

## 📞 Como Pedir Ajuda

Se você ficar travado em algo:

**Formato de pergunta ideal para aios-core**:
```
Context: [O que você está fazendo]
Problem: [O erro ou desafio específico]
Attempted: [O que você já tentou]
Goal: [O que você quer alcançar]
Constraints: [Requisitos técnicos, padrões do projeto]

Example:
Context: Implementing FintechExtractionAgent
Problem: Claude is hallucinating monetary values
Attempted: 
  - Reduced temperature to 0.0
  - Added examples in prompt
  - Used structured output
Goal: Get >95% precision on amount extraction
Constraints: 
  - Must use Claude 3.5 Sonnet
  - Response time <5s
  - Follow prompt pattern in docs/
```

---

## 🎁 Templates Prontos

Salvei templates para você em `scripts/aios_templates/`:

```bash
scripts/aios_templates/
├── agent_template.md       # Template para criar novo agente
├── api_endpoint_template.md # Template para criar endpoint
├── eval_template.md        # Template para criar eval
└── optimization_template.md # Template para otimização
```

**Uso**:
```bash
# Copiar template
cat scripts/aios_templates/agent_template.md | pbcopy

# Preencher com seus requisitos específicos

# Colar no aios-core
aios-core execute --prompt "$(pbpaste)"
```

---

## 🚀 Resultado Final

Ao final de 8 semanas usando aios-core + este guia, você terá:

✅ Sistema completo de multi-agentes funcionando
✅ Pipeline RAG otimizado com métricas comprovadas
✅ Código enterprise-grade (80%+ coverage, type-safe)
✅ Documentação profissional
✅ Deploy automatizado
✅ Portfolio pronto para aplicar em vagas top-tier

**Diferencial competitivo**: Você não apenas construiu o sistema, mas também dominou ferramentas modernas de AI-assisted development (aios-core, Claude Code, Windsurf, MCP).

---

**Next Step**: Comece com a Semana 1 do plano de desenvolvimento! 🎯

*Este guia será atualizado conforme novas features do aios-core forem lançadas.*
