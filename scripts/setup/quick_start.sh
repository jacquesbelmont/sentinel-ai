#!/bin/bash

# =============================================================================
# SENTINEL-AI QUICK SETUP SCRIPT
# =============================================================================
# This script automates the initial setup of the Sentinel-AI project
# Run with: bash scripts/setup/quick_start.sh

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# ASCII Art Banner
echo -e "${BLUE}"
cat << "EOF"
   _____ ______ _   _ _______ _____ _   _ ______ _           ___  _____ 
  / ____|  ____| \ | |__   __|_   _| \ | |  ____| |         / _ \|_   _|
 | (___ | |__  |  \| |  | |    | | |  \| | |__  | |  ______| |_| | | |  
  \___ \|  __| | . ` |  | |    | | | . ` |  __| | | |______|  _  | | |  
  ____) | |____| |\  |  | |   _| |_| |\  | |____| |____    | | | |_| |_ 
 |_____/|______|_| \_|  |_|  |_____|_| \_|______|______|   |_| |_|_____|
                                                                          
EOF
echo -e "${NC}"
echo -e "${GREEN}Sentinel-AI - Enterprise Document Automation Platform${NC}"
echo -e "${BLUE}Version 1.0.0 | Setup Script${NC}"
echo ""

# =============================================================================
# Step 1: Check Prerequisites
# =============================================================================
echo -e "${YELLOW}[1/7] Checking prerequisites...${NC}"

command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Check Python
if ! command_exists python3; then
    echo -e "${RED}❌ Python 3.11+ is required but not installed.${NC}"
    exit 1
fi

PYTHON_VERSION=$(python3 --version | cut -d ' ' -f 2)
echo -e "${GREEN}✓ Python ${PYTHON_VERSION} found${NC}"

# Check Docker
if ! command_exists docker; then
    echo -e "${YELLOW}⚠️  Docker not found. Install Docker to use containerized setup.${NC}"
    USE_DOCKER=false
else
    echo -e "${GREEN}✓ Docker found${NC}"
    USE_DOCKER=true
fi

# Check Docker Compose
if $USE_DOCKER; then
    if ! command_exists docker-compose && ! docker compose version >/dev/null 2>&1; then
        echo -e "${YELLOW}⚠️  Docker Compose not found. Install to use containerized setup.${NC}"
        USE_DOCKER=false
    else
        echo -e "${GREEN}✓ Docker Compose found${NC}"
    fi
fi

# Check Poetry
if ! command_exists poetry; then
    echo -e "${YELLOW}⚠️  Poetry not found. Installing...${NC}"
    curl -sSL https://install.python-poetry.org | python3 -
    export PATH="$HOME/.local/bin:$PATH"
    
    if ! command_exists poetry; then
        echo -e "${RED}❌ Poetry installation failed. Please install manually: https://python-poetry.org/docs/${NC}"
        exit 1
    fi
fi

echo -e "${GREEN}✓ Poetry found${NC}"
echo ""

# =============================================================================
# Step 2: Environment Setup
# =============================================================================
echo -e "${YELLOW}[2/7] Setting up environment files...${NC}"

if [ ! -f .env ]; then
    echo -e "${BLUE}Creating .env file from template...${NC}"
    cp .env.example .env
    echo -e "${GREEN}✓ .env file created${NC}"
    echo -e "${YELLOW}⚠️  IMPORTANT: Edit .env file and add your API keys:${NC}"
    echo -e "   - ANTHROPIC_API_KEY"
    echo -e "   - OPENAI_API_KEY"
    echo -e "   - COHERE_API_KEY"
    echo ""
    read -p "Press ENTER to continue after updating .env file..." WAIT
else
    echo -e "${GREEN}✓ .env file already exists${NC}"
fi

# =============================================================================
# Step 3: Install Dependencies
# =============================================================================
echo -e "${YELLOW}[3/7] Installing Python dependencies...${NC}"
poetry install

if [ $? -eq 0 ]; then
    echo -e "${GREEN}✓ Dependencies installed successfully${NC}"
else
    echo -e "${RED}❌ Failed to install dependencies${NC}"
    exit 1
fi

echo ""

# =============================================================================
# Step 4: Create Directories
# =============================================================================
echo -e "${YELLOW}[4/7] Creating required directories...${NC}"

mkdir -p data/{raw,processed,vector_store,audit_logs}
mkdir -p data/samples/{fintech,healthcare,legal}
mkdir -p data/uploads
mkdir -p logs
mkdir -p tests/evals/results

echo -e "${GREEN}✓ Directories created${NC}"
echo ""

# =============================================================================
# Step 5: Setup Method Selection
# =============================================================================
echo -e "${YELLOW}[5/7] Choose setup method:${NC}"
echo "  1) Docker Compose (Recommended - includes PostgreSQL, Redis, Weaviate)"
echo "  2) Local Development (You manage databases separately)"
echo ""

if $USE_DOCKER; then
    read -p "Enter choice [1-2]: " SETUP_CHOICE
else
    echo -e "${YELLOW}Docker not available. Proceeding with local setup.${NC}"
    SETUP_CHOICE=2
fi

if [ "$SETUP_CHOICE" = "1" ] && $USE_DOCKER; then
    # =============================================================================
    # Docker Setup
    # =============================================================================
    echo -e "${YELLOW}[6/7] Starting Docker containers...${NC}"
    
    # Check if containers are already running
    if docker ps | grep -q "sentinel-postgres"; then
        echo -e "${YELLOW}⚠️  Containers already running. Recreating...${NC}"
        docker-compose down
    fi
    
    echo -e "${BLUE}Starting services (this may take a few minutes)...${NC}"
    docker-compose up -d
    
    # Wait for services to be healthy
    echo -e "${BLUE}Waiting for services to be ready...${NC}"
    sleep 10
    
    # Check service health
    MAX_ATTEMPTS=30
    ATTEMPT=0
    
    while [ $ATTEMPT -lt $MAX_ATTEMPTS ]; do
        if docker ps | grep -q "sentinel-postgres.*healthy" && \
           docker ps | grep -q "sentinel-redis.*healthy" && \
           docker ps | grep -q "sentinel-weaviate.*healthy"; then
            echo -e "${GREEN}✓ All services are healthy${NC}"
            break
        fi
        
        ATTEMPT=$((ATTEMPT + 1))
        echo -e "${YELLOW}Waiting for services... ($ATTEMPT/$MAX_ATTEMPTS)${NC}"
        sleep 2
    done
    
    if [ $ATTEMPT -eq $MAX_ATTEMPTS ]; then
        echo -e "${RED}❌ Services failed to start. Check logs with: docker-compose logs${NC}"
        exit 1
    fi
    
    echo ""
    echo -e "${GREEN}✓ Docker setup complete${NC}"
    echo ""
    echo -e "${BLUE}Services running:${NC}"
    echo "  - PostgreSQL: localhost:5432"
    echo "  - Redis: localhost:6379"
    echo "  - Weaviate: localhost:8080"
    echo "  - Prometheus: localhost:9090"
    echo "  - Grafana: localhost:3000 (admin/admin)"
    
elif [ "$SETUP_CHOICE" = "2" ]; then
    # =============================================================================
    # Local Setup
    # =============================================================================
    echo -e "${YELLOW}[6/7] Local setup selected${NC}"
    echo -e "${BLUE}Make sure you have the following services running:${NC}"
    echo "  - PostgreSQL (with pgvector extension)"
    echo "  - Redis"
    echo "  - Weaviate"
    echo ""
    echo -e "${YELLOW}Update your .env file with the correct connection strings.${NC}"
else
    echo -e "${RED}❌ Invalid choice${NC}"
    exit 1
fi

# =============================================================================
# Step 7: Initialize Database
# =============================================================================
echo -e "${YELLOW}[7/7] Initializing database schema...${NC}"

if [ "$SETUP_CHOICE" = "1" ]; then
    # Wait a bit more for PostgreSQL to be fully ready
    sleep 5
    
    echo -e "${BLUE}Running database migrations...${NC}"
    poetry run alembic upgrade head
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}✓ Database initialized${NC}"
    else
        echo -e "${RED}❌ Database initialization failed${NC}"
        echo -e "${YELLOW}You may need to run migrations manually: poetry run alembic upgrade head${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Run database migrations manually when ready: poetry run alembic upgrade head${NC}"
fi

echo ""

# =============================================================================
# Setup Complete
# =============================================================================
echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo -e "${GREEN}✅ SETUP COMPLETE!${NC}"
echo -e "${GREEN}═══════════════════════════════════════════════════════${NC}"
echo ""

echo -e "${BLUE}Next steps:${NC}"
echo ""
echo -e "1. Verify your .env file has all required API keys"
echo ""
echo -e "2. Start the development server:"
echo -e "   ${YELLOW}poetry run uvicorn src.api.main:app --reload${NC}"
echo ""
echo -e "3. Open API documentation:"
echo -e "   ${YELLOW}http://localhost:8000/docs${NC}"
echo ""
echo -e "4. Test the health endpoint:"
echo -e "   ${YELLOW}curl http://localhost:8000/health${NC}"
echo ""

if [ "$SETUP_CHOICE" = "1" ]; then
    echo -e "5. View logs:"
    echo -e "   ${YELLOW}docker-compose logs -f api${NC}"
    echo ""
    echo -e "6. Access monitoring:"
    echo -e "   - Grafana: ${YELLOW}http://localhost:3000${NC} (admin/admin)"
    echo -e "   - Prometheus: ${YELLOW}http://localhost:9090${NC}"
    echo ""
fi

echo -e "${BLUE}Documentation:${NC}"
echo -e "  - Architecture: ${YELLOW}docs/architecture/ARCHITECTURE.md${NC}"
echo -e "  - API Docs: ${YELLOW}http://localhost:8000/docs${NC}"
echo ""

echo -e "${BLUE}Useful commands:${NC}"
echo -e "  - Run tests: ${YELLOW}poetry run pytest${NC}"
echo -e "  - Format code: ${YELLOW}poetry run black src/ tests/${NC}"
echo -e "  - Lint code: ${YELLOW}poetry run ruff check src/ tests/${NC}"
echo -e "  - Type check: ${YELLOW}poetry run mypy src/${NC}"
echo ""

echo -e "${GREEN}Happy coding! 🚀${NC}"
echo ""
