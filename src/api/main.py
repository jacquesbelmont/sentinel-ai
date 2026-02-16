"""
FastAPI Application - Sentinel-AI
Sistema de Automação de Back-office para Documentos Regulatórios
"""

from contextlib import asynccontextmanager
from typing import AsyncGenerator

import sentry_sdk
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from prometheus_client import make_asgi_app

from src.core.config import get_settings

settings = get_settings()

# Inicializar Sentry se configurado
if settings.sentry_dsn:
    sentry_sdk.init(
        dsn=settings.sentry_dsn,
        environment=settings.sentry_environment,
        traces_sample_rate=settings.sentry_traces_sample_rate,
    )


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator:
    """Gerenciamento do ciclo de vida da aplicação."""
    # Startup
    print(f"🚀 Starting {settings.app_name} v{settings.app_version}")
    print(f"📊 Environment: {settings.app_env}")
    print(f"🔧 Debug mode: {settings.app_debug}")
    
    # Aqui você pode inicializar conexões com bancos de dados, etc.
    # await init_database()
    # await init_weaviate()
    
    yield
    
    # Shutdown
    print(f"👋 Shutting down {settings.app_name}")
    # Aqui você pode fechar conexões
    # await close_database()


# Criar aplicação FastAPI
app = FastAPI(
    title=settings.app_name,
    description="Sistema de Automação de Back-office para Documentos Regulatórios",
    version=settings.app_version,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# Configurar CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Adicionar métricas do Prometheus
metrics_app = make_asgi_app()
app.mount("/metrics", metrics_app)


# ============================================
# Health Check Endpoints
# ============================================

@app.get("/health", tags=["Health"])
async def health_check() -> JSONResponse:
    """Health check básico."""
    return JSONResponse(
        status_code=200,
        content={
            "status": "healthy",
            "app_name": settings.app_name,
            "version": settings.app_version,
            "environment": settings.app_env,
        },
    )


@app.get("/health/ready", tags=["Health"])
async def readiness_check() -> JSONResponse:
    """Readiness check - verifica se a aplicação está pronta."""
    # Aqui você verificaria conexões com bancos de dados, etc.
    return JSONResponse(
        status_code=200,
        content={
            "status": "ready",
            "checks": {
                "database": "ok",
                "weaviate": "ok",
                "anthropic": "ok",
            },
        },
    )


@app.get("/health/live", tags=["Health"])
async def liveness_check() -> JSONResponse:
    """Liveness check - verifica se a aplicação está viva."""
    return JSONResponse(
        status_code=200,
        content={"status": "alive"},
    )


# ============================================
# Root Endpoint
# ============================================

@app.get("/", tags=["Root"])
async def root() -> dict:
    """Endpoint raiz com informações da API."""
    return {
        "message": "🛡️ Sentinel-AI API",
        "version": settings.app_version,
        "docs": "/docs",
        "health": "/health",
    }


# ============================================
# Incluir Routers de Módulos
# ============================================

# from src.api.routes import documents, agents, analytics
# app.include_router(documents.router, prefix="/api/v1/documents", tags=["Documents"])
# app.include_router(agents.router, prefix="/api/v1/agents", tags=["Agents"])
# app.include_router(analytics.router, prefix="/api/v1/analytics", tags=["Analytics"])


if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        "src.api.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=settings.app_debug,
        workers=1 if settings.app_debug else settings.api_workers,
    )
