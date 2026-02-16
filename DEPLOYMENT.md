# Deployment Guide - Sentinel-AI

## 🎯 Overview

Este guia cobre deploy em diferentes ambientes: desenvolvimento local, staging, e produção em cloud (AWS/GCP/Azure).

## 📋 Pré-requisitos

### Todos os Ambientes
- Docker 24+
- Docker Compose 2.20+
- Python 3.11+
- Git

### Cloud (Produção)
- Terraform 1.5+
- kubectl 1.28+
- AWS CLI / GCP CLI / Azure CLI
- Conta na cloud provider

## 🏠 Ambiente Local

### Quick Start

```bash
# 1. Clone o repositório
git clone https://github.com/[seu-usuario]/sentinel-ai.git
cd sentinel-ai

# 2. Configure variáveis de ambiente
cp .env.example .env
# Edite .env com suas API keys

# 3. Inicie os serviços
docker-compose up -d

# 4. Verifique o status
docker-compose ps

# 5. Execute as migrações
docker-compose exec api alembic upgrade head

# 6. Acesse
# API: http://localhost:8000/docs
# Grafana: http://localhost:3001 (admin/admin)
# Prometheus: http://localhost:9090
```

### Verificação

```bash
# Health check
curl http://localhost:8000/health

# Teste básico
curl -X POST http://localhost:8000/api/v1/documents/upload \
  -H "Content-Type: multipart/form-data" \
  -F "file=@test_invoice.pdf"
```

### Troubleshooting Local

```bash
# Ver logs
docker-compose logs -f api

# Restart de serviço específico
docker-compose restart api

# Limpar tudo e recomeçar
docker-compose down -v
docker-compose up -d --build
```

## 🧪 Staging (AWS)

### Arquitetura Staging

```
┌─────────────────────────────────────────┐
│            AWS Staging                   │
│                                          │
│  ┌──────────────────────────────────┐  │
│  │     Application Load Balancer     │  │
│  └──────────────┬───────────────────┘  │
│                 │                       │
│         ┌───────┴────────┐             │
│         ▼                ▼             │
│  ┌──────────┐     ┌──────────┐        │
│  │  ECS Task│     │  ECS Task│        │
│  │  (API)   │     │  (API)   │        │
│  └──────────┘     └──────────┘        │
│         │                │             │
│         └────────┬───────┘             │
│                  ▼                     │
│  ┌─────────────────────────────────┐  │
│  │         RDS PostgreSQL           │  │
│  │      (db.t3.medium)              │  │
│  └─────────────────────────────────┘  │
│                                        │
│  ┌─────────────────────────────────┐  │
│  │     ElastiCache Redis            │  │
│  │     (cache.t3.micro)             │  │
│  └─────────────────────────────────┘  │
└─────────────────────────────────────────┘
```

### Setup Staging

```bash
# 1. Configurar AWS CLI
aws configure
# AWS Access Key ID: [sua key]
# AWS Secret Access Key: [seu secret]
# Default region: us-east-1

# 2. Inicializar Terraform
cd infra/terraform/staging
terraform init

# 3. Criar infraestrutura
terraform plan
terraform apply

# 4. Build e push da imagem
aws ecr get-login-password --region us-east-1 | \
  docker login --username AWS --password-stdin [ECR_URI]

docker build -t sentinel-ai:staging -f infra/docker/Dockerfile.api .
docker tag sentinel-ai:staging [ECR_URI]/sentinel-ai:staging
docker push [ECR_URI]/sentinel-ai:staging

# 5. Deploy no ECS
aws ecs update-service \
  --cluster sentinel-staging \
  --service sentinel-api \
  --force-new-deployment

# 6. Verificar deploy
aws ecs describe-services \
  --cluster sentinel-staging \
  --services sentinel-api
```

### Terraform - Staging

```hcl
# infra/terraform/staging/main.tf
terraform {
  required_version = ">= 1.5"
  
  backend "s3" {
    bucket = "sentinel-ai-terraform-state"
    key    = "staging/terraform.tfstate"
    region = "us-east-1"
  }
  
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

# VPC
module "vpc" {
  source = "terraform-aws-modules/vpc/aws"
  
  name = "sentinel-staging-vpc"
  cidr = "10.0.0.0/16"
  
  azs             = ["us-east-1a", "us-east-1b"]
  private_subnets = ["10.0.1.0/24", "10.0.2.0/24"]
  public_subnets  = ["10.0.101.0/24", "10.0.102.0/24"]
  
  enable_nat_gateway = true
  single_nat_gateway = true  # Staging pode usar single NAT
  
  tags = {
    Environment = "staging"
    Project     = "sentinel-ai"
  }
}

# RDS PostgreSQL
resource "aws_db_instance" "postgres" {
  identifier     = "sentinel-staging-db"
  engine         = "postgres"
  engine_version = "16.1"
  instance_class = "db.t3.medium"
  
  allocated_storage     = 100
  max_allocated_storage = 500
  storage_encrypted     = true
  
  db_name  = "sentinel_ai"
  username = var.db_username
  password = var.db_password
  
  vpc_security_group_ids = [aws_security_group.db.id]
  db_subnet_group_name   = aws_db_subnet_group.main.name
  
  backup_retention_period = 7
  backup_window          = "03:00-04:00"
  maintenance_window     = "Mon:04:00-Mon:05:00"
  
  skip_final_snapshot = true
  
  tags = {
    Environment = "staging"
  }
}

# ECS Cluster
resource "aws_ecs_cluster" "main" {
  name = "sentinel-staging"
  
  setting {
    name  = "containerInsights"
    value = "enabled"
  }
  
  tags = {
    Environment = "staging"
  }
}

# ECS Task Definition
resource "aws_ecs_task_definition" "api" {
  family                   = "sentinel-api"
  network_mode             = "awsvpc"
  requires_compatibilities = ["FARGATE"]
  cpu                      = "512"
  memory                   = "1024"
  execution_role_arn       = aws_iam_role.ecs_execution.arn
  task_role_arn            = aws_iam_role.ecs_task.arn
  
  container_definitions = jsonencode([
    {
      name  = "api"
      image = "${aws_ecr_repository.main.repository_url}:staging"
      
      portMappings = [
        {
          containerPort = 8000
          protocol      = "tcp"
        }
      ]
      
      environment = [
        {
          name  = "APP_ENV"
          value = "staging"
        },
        {
          name  = "DATABASE_URL"
          value = "postgresql://${var.db_username}:${var.db_password}@${aws_db_instance.postgres.endpoint}/sentinel_ai"
        }
      ]
      
      secrets = [
        {
          name      = "ANTHROPIC_API_KEY"
          valueFrom = "${aws_secretsmanager_secret.anthropic_key.arn}"
        }
      ]
      
      logConfiguration = {
        logDriver = "awslogs"
        options = {
          "awslogs-group"         = aws_cloudwatch_log_group.api.name
          "awslogs-region"        = var.aws_region
          "awslogs-stream-prefix" = "api"
        }
      }
    }
  ])
}

# Application Load Balancer
resource "aws_lb" "main" {
  name               = "sentinel-staging-alb"
  internal           = false
  load_balancer_type = "application"
  security_groups    = [aws_security_group.alb.id]
  subnets            = module.vpc.public_subnets
  
  tags = {
    Environment = "staging"
  }
}

# ECS Service
resource "aws_ecs_service" "api" {
  name            = "sentinel-api"
  cluster         = aws_ecs_cluster.main.id
  task_definition = aws_ecs_task_definition.api.arn
  desired_count   = 2
  launch_type     = "FARGATE"
  
  network_configuration {
    subnets          = module.vpc.private_subnets
    security_groups  = [aws_security_group.api.id]
    assign_public_ip = false
  }
  
  load_balancer {
    target_group_arn = aws_lb_target_group.api.arn
    container_name   = "api"
    container_port   = 8000
  }
  
  depends_on = [aws_lb_listener.http]
}
```

## 🚀 Produção (Kubernetes)

### Arquitetura Produção

```
┌─────────────────────────────────────────────────────────┐
│                   Kubernetes Cluster                     │
│                                                          │
│  ┌────────────────────────────────────────────────┐    │
│  │              Ingress Controller                 │    │
│  │         (NGINX / AWS ALB Controller)            │    │
│  └─────────────────┬───────────────────────────────┘    │
│                    │                                     │
│            ┌───────┴────────┐                           │
│            ▼                ▼                           │
│  ┌──────────────┐  ┌──────────────┐                   │
│  │   API Pod 1  │  │   API Pod 2  │  ...  (HPA)      │
│  │  ┌────────┐  │  │  ┌────────┐  │                   │
│  │  │  API   │  │  │  │  API   │  │                   │
│  │  └────────┘  │  │  └────────┘  │                   │
│  └──────────────┘  └──────────────┘                   │
│            │                │                           │
│            └────────┬───────┘                           │
│                     ▼                                   │
│  ┌─────────────────────────────────────────────┐      │
│  │          PostgreSQL StatefulSet              │      │
│  │    (Primary + Read Replica)                  │      │
│  └─────────────────────────────────────────────┘      │
│                                                         │
│  ┌─────────────────────────────────────────────┐      │
│  │          Redis Cluster                       │      │
│  │          (Master + Replicas)                 │      │
│  └─────────────────────────────────────────────┘      │
│                                                         │
│  ┌─────────────────────────────────────────────┐      │
│  │      Prometheus + Grafana                    │      │
│  └─────────────────────────────────────────────┘      │
└─────────────────────────────────────────────────────────┘
```

### Setup Kubernetes

```bash
# 1. Criar cluster (AWS EKS exemplo)
eksctl create cluster \
  --name sentinel-production \
  --region us-east-1 \
  --node-type m5.xlarge \
  --nodes 3 \
  --nodes-min 3 \
  --nodes-max 10 \
  --managed

# 2. Configurar kubectl
aws eks update-kubeconfig --name sentinel-production --region us-east-1

# 3. Instalar NGINX Ingress
helm repo add ingress-nginx https://kubernetes.github.io/ingress-nginx
helm install ingress-nginx ingress-nginx/ingress-nginx

# 4. Instalar Cert-Manager (para SSL)
kubectl apply -f https://github.com/cert-manager/cert-manager/releases/download/v1.13.0/cert-manager.yaml

# 5. Deploy da aplicação
kubectl apply -f infra/k8s/production/
```

### Kubernetes Manifests

```yaml
# infra/k8s/production/deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: sentinel-api
  namespace: production
spec:
  replicas: 3
  selector:
    matchLabels:
      app: sentinel-api
  template:
    metadata:
      labels:
        app: sentinel-api
    spec:
      containers:
      - name: api
        image: [ECR_URI]/sentinel-ai:v0.1.0
        ports:
        - containerPort: 8000
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
        env:
        - name: APP_ENV
          value: "production"
        - name: DATABASE_URL
          valueFrom:
            secretKeyRef:
              name: sentinel-secrets
              key: database-url
        - name: ANTHROPIC_API_KEY
          valueFrom:
            secretKeyRef:
              name: sentinel-secrets
              key: anthropic-api-key
        livenessProbe:
          httpGet:
            path: /health/live
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health/ready
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: sentinel-api
  namespace: production
spec:
  selector:
    app: sentinel-api
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: sentinel-api-hpa
  namespace: production
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: sentinel-api
  minReplicas: 3
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
---
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: sentinel-ingress
  namespace: production
  annotations:
    cert-manager.io/cluster-issuer: "letsencrypt-prod"
    nginx.ingress.kubernetes.io/rate-limit: "100"
spec:
  ingressClassName: nginx
  tls:
  - hosts:
    - api.sentinel-ai.com
    secretName: sentinel-tls
  rules:
  - host: api.sentinel-ai.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: sentinel-api
            port:
              number: 80
```

## 🔄 CI/CD Pipeline

### GitHub Actions

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

env:
  AWS_REGION: us-east-1
  ECR_REPOSITORY: sentinel-ai

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      
      - name: Install dependencies
        run: |
          pip install -e ".[dev]"
      
      - name: Run tests
        run: |
          pytest tests/ -v --cov --cov-report=xml
      
      - name: Run evals
        run: |
          pytest tests/evals/ -v
        env:
          ANTHROPIC_API_KEY: ${{ secrets.ANTHROPIC_API_KEY }}
      
      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml

  build-and-push:
    needs: test
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v2
        with:
          aws-access-key-id: ${{ secrets.AWS_ACCESS_KEY_ID }}
          aws-secret-access-key: ${{ secrets.AWS_SECRET_ACCESS_KEY }}
          aws-region: ${{ env.AWS_REGION }}
      
      - name: Login to Amazon ECR
        id: login-ecr
        uses: aws-actions/amazon-ecr-login@v1
      
      - name: Build and push
        env:
          ECR_REGISTRY: ${{ steps.login-ecr.outputs.registry }}
          IMAGE_TAG: ${{ github.sha }}
        run: |
          docker build -t $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG -f infra/docker/Dockerfile.api .
          docker tag $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG $ECR_REGISTRY/$ECR_REPOSITORY:latest
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:$IMAGE_TAG
          docker push $ECR_REGISTRY/$ECR_REPOSITORY:latest

  deploy-staging:
    needs: build-and-push
    runs-on: ubuntu-latest
    environment: staging
    steps:
      - name: Deploy to ECS Staging
        run: |
          aws ecs update-service \
            --cluster sentinel-staging \
            --service sentinel-api \
            --force-new-deployment

  deploy-production:
    needs: deploy-staging
    runs-on: ubuntu-latest
    environment: production
    steps:
      - uses: actions/checkout@v3
      
      - name: Configure kubectl
        run: |
          aws eks update-kubeconfig --name sentinel-production --region $AWS_REGION
      
      - name: Deploy to Kubernetes
        run: |
          kubectl set image deployment/sentinel-api \
            api=${{ steps.login-ecr.outputs.registry }}/${{ env.ECR_REPOSITORY }}:${{ github.sha }} \
            -n production
          
          kubectl rollout status deployment/sentinel-api -n production
```

## 📊 Monitoring

### Prometheus Alerts

```yaml
# infra/prometheus/alerts.yml
groups:
  - name: sentinel_alerts
    interval: 30s
    rules:
      # API Health
      - alert: APIDown
        expr: up{job="sentinel-api"} == 0
        for: 1m
        labels:
          severity: critical
        annotations:
          summary: "API is down"
          description: "Sentinel API has been down for more than 1 minute"
      
      # High Latency
      - alert: HighLatency
        expr: histogram_quantile(0.95, rate(document_processing_seconds_bucket[5m])) > 10
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High processing latency"
          description: "P95 latency is {{ $value }}s (threshold: 10s)"
      
      # High Error Rate
      - alert: HighErrorRate
        expr: rate(documents_processed_total{status="error"}[5m]) / rate(documents_processed_total[5m]) > 0.05
        for: 5m
        labels:
          severity: warning
        annotations:
          summary: "High error rate"
          description: "Error rate is {{ $value | humanizePercentage }} (threshold: 5%)"
      
      # High Cost
      - alert: HighCostPerDocument
        expr: avg_over_time(document_cost_dollars[1h]) > 1.00
        for: 30m
        labels:
          severity: warning
        annotations:
          summary: "Cost per document exceeds budget"
          description: "Average cost is ${{ $value }} (budget: $0.50)"
```

## 🔐 Security Checklist

- [ ] **Secrets Management**: Usar AWS Secrets Manager / HashiCorp Vault
- [ ] **Network Security**: VPC com subnets privadas, Security Groups restritivos
- [ ] **Encryption**: TLS em trânsito, encryption at rest no RDS
- [ ] **IAM**: Princípio de menor privilégio
- [ ] **WAF**: AWS WAF na frente do ALB
- [ ] **DDoS Protection**: AWS Shield
- [ ] **Vulnerability Scanning**: Snyk/Trivy em imagens Docker
- [ ] **Compliance**: LGPD/GDPR - logs de auditoria, direito ao esquecimento

## 📈 Performance Optimization

### Database
```sql
-- Indices essenciais
CREATE INDEX idx_documents_created_at ON documents(created_at DESC);
CREATE INDEX idx_documents_status ON documents(status);
CREATE INDEX idx_audit_logs_document_id ON audit_logs(document_id);

-- Particionamento por data (para alto volume)
CREATE TABLE documents (
    id UUID PRIMARY KEY,
    created_at TIMESTAMP NOT NULL,
    ...
) PARTITION BY RANGE (created_at);
```

### Caching
```python
# Redis para cache de embeddings
CACHE_TTL = 86400  # 24 horas

async def get_embedding_cached(text: str) -> List[float]:
    cache_key = f"emb:{hashlib.md5(text.encode()).hexdigest()}"
    
    # Try cache
    cached = await redis.get(cache_key)
    if cached:
        return json.loads(cached)
    
    # Generate and cache
    embedding = await embed_model.aembed(text)
    await redis.setex(cache_key, CACHE_TTL, json.dumps(embedding))
    return embedding
```

## 🆘 Incident Response

### Rollback

```bash
# Kubernetes
kubectl rollout undo deployment/sentinel-api -n production

# ECS
aws ecs update-service \
  --cluster sentinel-production \
  --service sentinel-api \
  --task-definition sentinel-api:PREVIOUS_VERSION
```

### Debug Production

```bash
# Logs
kubectl logs -f deployment/sentinel-api -n production --tail=100

# Shell no pod
kubectl exec -it deployment/sentinel-api -n production -- /bin/bash

# Metrics
kubectl top pods -n production
kubectl top nodes
```

---

**Próximos Passos**: [Monitoring & Observability](MONITORING.md)
