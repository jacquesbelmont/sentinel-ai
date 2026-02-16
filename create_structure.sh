#!/bin/bash

# Criar estrutura de diretórios enterprise-grade
mkdir -p {src,tests,docs,infra,scripts,data,notebooks,.github/workflows}

# Source code structure
mkdir -p src/{agents,core,api,rag,mcp,models,utils}
mkdir -p src/agents/{orchestrator,compliance,extraction,validation}
mkdir -p src/rag/{ingestion,retrieval,embeddings,reranking}
mkdir -p src/api/{routes,schemas,middleware}
mkdir -p src/core/{config,database,observability}

# Tests structure
mkdir -p tests/{unit,integration,evals,fixtures}
mkdir -p tests/evals/{prompts,scenarios,metrics}

# Docs structure
mkdir -p docs/{architecture,api,deployment,guides}
mkdir -p docs/architecture/{diagrams,decisions}

# Data structure
mkdir -p data/{raw,processed,vector_store,audit_logs}
mkdir -p data/samples/{fintech,healthcare,legal}

# Infrastructure
mkdir -p infra/{docker,terraform,kubernetes}

# Scripts
mkdir -p scripts/{setup,migration,benchmark}

echo "✅ Estrutura de diretórios criada com sucesso!"
