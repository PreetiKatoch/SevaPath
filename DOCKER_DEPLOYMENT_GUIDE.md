# Docker Deployment Guide

Complete guide for containerizing and deploying the NGO Donation Platform using Docker for both local development and AWS production environments.

## Table of Contents
1. [Prerequisites](#prerequisites)
2. [Local Development Setup](#local-development-setup)
3. [AWS Production Deployment](#aws-production-deployment)
4. [Configuration](#configuration)
5. [Troubleshooting](#troubleshooting)

---

## Prerequisites

### Required Software
- **Docker**: Version 20.10 or higher
- **Docker Compose**: Version 2.0 or higher
- **AWS CLI**: Version 2.x (for AWS deployment)
- **Git**: For version control

### Installation

#### Windows
```powershell
# Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Verify installation
docker --version
docker-compose --version
```

#### Linux
```bash
# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Verify installation
docker --version
docker-compose --version
```

#### macOS
```bash
# Install Docker Desktop
# Download from: https://www.docker.com/products/docker-desktop

# Or use Homebrew
brew install --cask docker
```

---

## Local Development Setup

### Step 1: Environment Configuration

1. **Copy the environment template:**
```bash
cp .env.docker .env
```

2. **Edit `.env` file with your configuration:**
```bash
# Minimum required configuration
DATABASE_PASSWORD=your_secure_password
SECRET_KEY=your_secret_key_min_32_characters
ENCRYPTION_KEY=your_base64_encoded_encryption_key
JWT_SECRET_KEY=your_jwt_secret_key
```

3. **Generate secure keys:**
```python
# Run this Python script to generate keys
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(32))"
python -c "import secrets; print('JWT_SECRET_KEY=' + secrets.token_urlsafe(32))"
python -c "from cryptography.fernet import Fernet; print('ENCRYPTION_KEY=' + Fernet.generate_key().decode())"
```

### Step 2: Build and Start Services

```bash
# Build all services
docker-compose build

# Start all services in detached mode
docker-compose up -d

# View logs
docker-compose logs -f

# Check service status
docker-compose ps
```

### Step 3: Initialize Database

```bash
# Run database migrations
docker-compose exec backend alembic upgrade head

# Seed initial data (optional)
docker-compose exec backend python seed_planetary_mappings.py
```

### Step 4: Access the Application

- **Frontend**: http://localhost:80
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs
- **PostgreSQL**: localhost:5432
- **Redis**: localhost:6379

### Step 5: Development Workflow

```bash
# Stop services
docker-compose stop

# Restart a specific service
docker-compose restart backend

# View logs for a specific service
docker-compose logs -f backend

# Execute commands in a container
docker-compose exec backend python manage.py

# Rebuild after code changes
docker-compose up -d --build

# Clean up everything
docker-compose down -v
```

---

## AWS Production Deployment

### Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                     AWS Cloud                            │
│                                                          │
│  ┌──────────────┐         ┌──────────────┐             │
│  │   Route 53   │────────▶│     ALB      │             │
│  │     DNS      │         │ Load Balancer│             │
│  └──────────────┘         └──────┬───────┘             │
│                                   │                      │
│                    ┌──────────────┴──────────────┐      │
│                    │                              │      │
│            ┌───────▼────────┐          ┌────────▼─────┐│
│            │   ECS/EC2      │          │   ECS/EC2    ││
│            │   Backend      │          │   Nginx      ││
│            │   Container    │          │   Container  ││
│            └───────┬────────┘          └──────────────┘│
│                    │                                     │
│         ┌──────────┼──────────┐                        │
│         │          │          │                         │
│    ┌────▼───┐ ┌───▼────┐ ┌──▼────┐                   │
│    │  RDS   │ │ElastiCache│ EFS  │                    │
│    │Postgres│ │  Redis   │Storage│                    │
│    └────────┘ └──────────┘ └──────┘                   │
└─────────────────────────────────────────────────────────┘
```

### Step 1: AWS Prerequisites

1. **Install and configure AWS CLI:**
```bash
# Install AWS CLI
curl "https://awscli.amazonaws.com/awscli-exe-linux-x86_64.zip" -o "awscliv2.zip"
unzip awscliv2.zip
sudo ./aws/install

# Configure AWS credentials
aws configure
# Enter: AWS Access Key ID
# Enter: AWS Secret Access Key
# Enter: Default region (e.g., us-east-1)
# Enter: Default output format (json)
```

2. **Set environment variables:**
```bash
export AWS_REGION=us-east-1
export AWS_ACCOUNT_ID=$(aws sts get-caller-identity --query Account --output text)
export AWS_ECR_REGISTRY=$AWS_ACCOUNT_ID.dkr.ecr.$AWS_REGION.amazonaws.com
```

### Step 2: Create AWS Resources

#### 2.1 Create ECR Repository
```bash
# Create ECR repository for Docker images
aws ecr create-repository \
    --repository-name ngo-donation-platform \
    --region $AWS_REGION

# Set lifecycle policy to keep only last 10 images
aws ecr put-lifecycle-policy \
    --repository-name ngo-donation-platform \
    --lifecycle-policy-text '{
        "rules": [{
            "rulePriority": 1,
            "description": "Keep last 10 images",
            "selection": {
                "tagStatus": "any",
                "countType": "imageCountMoreThan",
                "countNumber": 10
            },
            "action": {"type": "expire"}
        }]
    }'
```

#### 2.2 Create RDS PostgreSQL Database
```bash
# Create DB subnet group
aws rds create-db-subnet-group \
    --db-subnet-group-name ngo-db-subnet \
    --db-subnet-group-description "NGO Platform DB Subnet" \
    --subnet-ids subnet-xxxxx subnet-yyyyy

# Create RDS instance
aws rds create-db-instance \
    --db-instance-identifier ngo-postgres \
    --db-instance-class db.t3.micro \
    --engine postgres \
    --engine-version 15.3 \
    --master-username postgres \
    --master-user-password YOUR_SECURE_PASSWORD \
    --allocated-storage 20 \
    --storage-type gp3 \
    --vpc-security-group-ids sg-xxxxx \
    --db-subnet-group-name ngo-db-subnet \
    --backup-retention-period 7 \
    --preferred-backup-window "03:00-04:00" \
    --preferred-maintenance-window "mon:04:00-mon:05:00" \
    --multi-az \
    --publicly-accessible false
```

#### 2.3 Create ElastiCache Redis
```bash
# Create cache subnet group
aws elasticache create-cache-subnet-group \
    --cache-subnet-group-name ngo-cache-subnet \
    --cache-subnet-group-description "NGO Platform Cache Subnet" \
    --subnet-ids subnet-xxxxx subnet-yyyyy

# Create Redis cluster
aws elasticache create-cache-cluster \
    --cache-cluster-id ngo-redis \
    --cache-node-type cache.t3.micro \
    --engine redis \
    --engine-version 7.0 \
    --num-cache-nodes 1 \
    --cache-subnet-group-name ngo-cache-subnet \
    --security-group-ids sg-xxxxx \
    --preferred-maintenance-window "mon:05:00-mon:06:00"
```

#### 2.4 Create EFS for Storage
```bash
# Create EFS file system
aws efs create-file-system \
    --performance-mode generalPurpose \
    --throughput-mode bursting \
    --encrypted \
    --tags Key=Name,Value=ngo-storage

# Create mount targets in each subnet
aws efs create-mount-target \
    --file-system-id fs-xxxxx \
    --subnet-id subnet-xxxxx \
    --security-groups sg-xxxxx
```

### Step 3: Build and Push Docker Image

```bash
# Make scripts executable
chmod +x scripts/docker-build.sh
chmod +x scripts/docker-push-aws.sh

# Build production image
./scripts/docker-build.sh latest prod

# Push to AWS ECR
./scripts/docker-push-aws.sh latest
```

### Step 4: Deploy to ECS

#### 4.1 Create ECS Cluster
```bash
aws ecs create-cluster --cluster-name ngo-platform-cluster
```

#### 4.2 Create Task Definition

Create `ecs-task-definition.json`:
```json
{
  "family": "ngo-backend-task",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "512",
  "memory": "1024",
  "executionRoleArn": "arn:aws:iam::ACCOUNT_ID:role/ecsTaskExecutionRole",
  "taskRoleArn": "arn:aws:iam::ACCOUNT_ID:role/ecsTaskRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "ACCOUNT_ID.dkr.ecr.REGION.amazonaws.com/ngo-donation-platform:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {"name": "DATABASE_HOST", "value": "ngo-postgres.xxxxx.REGION.rds.amazonaws.com"},
        {"name": "REDIS_HOST", "value": "ngo-redis.xxxxx.cache.amazonaws.com"}
      ],
      "secrets": [
        {"name": "DATABASE_PASSWORD", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:db-password"},
        {"name": "SECRET_KEY", "valueFrom": "arn:aws:secretsmanager:REGION:ACCOUNT_ID:secret:app-secret"}
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ngo-backend",
          "awslogs-region": "REGION",
          "awslogs-stream-prefix": "backend"
        }
      },
      "mountPoints": [
        {
          "sourceVolume": "efs-storage",
          "containerPath": "/app/storage"
        }
      ]
    }
  ],
  "volumes": [
    {
      "name": "efs-storage",
      "efsVolumeConfiguration": {
        "fileSystemId": "fs-xxxxx",
        "transitEncryption": "ENABLED"
      }
    }
  ]
}
```

Register task definition:
```bash
aws ecs register-task-definition --cli-input-json file://ecs-task-definition.json
```

#### 4.3 Create ECS Service
```bash
aws ecs create-service \
    --cluster ngo-platform-cluster \
    --service-name ngo-backend-service \
    --task-definition ngo-backend-task \
    --desired-count 2 \
    --launch-type FARGATE \
    --network-configuration "awsvpcConfiguration={subnets=[subnet-xxxxx,subnet-yyyyy],securityGroups=[sg-xxxxx],assignPublicIp=DISABLED}" \
    --load-balancers "targetGroupArn=arn:aws:elasticloadbalancing:REGION:ACCOUNT_ID:targetgroup/ngo-backend/xxxxx,containerName=backend,containerPort=8000"
```

### Step 5: Configure Application Load Balancer

```bash
# Create ALB
aws elbv2 create-load-balancer \
    --name ngo-platform-alb \
    --subnets subnet-xxxxx subnet-yyyyy \
    --security-groups sg-xxxxx \
    --scheme internet-facing \
    --type application

# Create target group
aws elbv2 create-target-group \
    --name ngo-backend-tg \
    --protocol HTTP \
    --port 8000 \
    --vpc-id vpc-xxxxx \
    --target-type ip \
    --health-check-path /health \
    --health-check-interval-seconds 30

# Create listener
aws elbv2 create-listener \
    --load-balancer-arn arn:aws:elasticloadbalancing:REGION:ACCOUNT_ID:loadbalancer/app/ngo-platform-alb/xxxxx \
    --protocol HTTP \
    --port 80 \
    --default-actions Type=forward,TargetGroupArn=arn:aws:elasticloadbalancing:REGION:ACCOUNT_ID:targetgroup/ngo-backend-tg/xxxxx
```

### Step 6: Run Database Migrations

```bash
# Connect to ECS task
aws ecs execute-command \
    --cluster ngo-platform-cluster \
    --task TASK_ID \
    --container backend \
    --interactive \
    --command "/bin/bash"

# Inside container, run migrations
alembic upgrade head
```

---

## Configuration

### Environment Variables

#### Required Variables
```bash
# Database
DATABASE_URL=postgresql://user:pass@host:5432/dbname
DATABASE_HOST=postgres
DATABASE_PORT=5432
DATABASE_NAME=ngo_donation
DATABASE_USER=postgres
DATABASE_PASSWORD=secure_password

# Redis
REDIS_HOST=redis
REDIS_PORT=6379
REDIS_DB=0

# Security
SECRET_KEY=your_secret_key_min_32_chars
ENCRYPTION_KEY=base64_encoded_key
JWT_SECRET_KEY=your_jwt_secret

# Application
DEBUG=false
LOG_LEVEL=INFO
ALLOWED_ORIGINS=https://yourdomain.com
```

#### Optional Variables
```bash
# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email
SMTP_PASSWORD=app_password

# AWS
AWS_REGION=us-east-1
AWS_ACCESS_KEY_ID=your_key
AWS_SECRET_ACCESS_KEY=your_secret
S3_BUCKET_NAME=your-bucket

# Monitoring
SENTRY_DSN=your_sentry_dsn
```

### Docker Compose Profiles

```bash
# Development (all services)
docker-compose up

# Production (external DB/Redis)
docker-compose -f docker-compose.aws.yml up

# Only backend
docker-compose up backend

# Backend + Database
docker-compose up backend postgres
```

---

## Troubleshooting

### Common Issues

#### 1. Container Won't Start
```bash
# Check logs
docker-compose logs backend

# Check container status
docker-compose ps

# Inspect container
docker inspect ngo-backend
```

#### 2. Database Connection Failed
```bash
# Test database connectivity
docker-compose exec backend python -c "from src.database import engine; print(engine.connect())"

# Check PostgreSQL logs
docker-compose logs postgres

# Verify environment variables
docker-compose exec backend env | grep DATABASE
```

#### 3. Port Already in Use
```bash
# Find process using port
# Windows
netstat -ano | findstr :8000

# Linux/Mac
lsof -i :8000

# Change port in .env
BACKEND_PORT=8001
```

#### 4. Permission Denied on Storage
```bash
# Fix permissions
docker-compose exec backend chown -R appuser:appuser /app/storage

# Or in docker-compose.yml, add:
volumes:
  - ./storage:/app/storage:rw
```

#### 5. Slow Build Times
```bash
# Use BuildKit
export DOCKER_BUILDKIT=1

# Clean build cache
docker builder prune

# Use multi-stage builds (already in Dockerfile.prod)
```

### Health Checks

```bash
# Check backend health
curl http://localhost:8000/health

# Check all services
docker-compose ps

# View resource usage
docker stats
```

### Debugging

```bash
# Enter running container
docker-compose exec backend /bin/bash

# Run Python shell
docker-compose exec backend python

# Check Python packages
docker-compose exec backend pip list

# View environment
docker-compose exec backend env
```

---

## Maintenance

### Backup

```bash
# Backup database
docker-compose exec postgres pg_dump -U postgres ngo_donation > backup.sql

# Backup volumes
docker run --rm -v ngo-donation-platform_postgres_data:/data -v $(pwd):/backup alpine tar czf /backup/postgres-backup.tar.gz /data
```

### Updates

```bash
# Pull latest images
docker-compose pull

# Rebuild and restart
docker-compose up -d --build

# Run migrations
docker-compose exec backend alembic upgrade head
```

### Monitoring

```bash
# View logs
docker-compose logs -f --tail=100

# Monitor resources
docker stats

# Check disk usage
docker system df
```

---

## Security Best Practices

1. **Never commit `.env` files** - Use `.env.example` as template
2. **Use secrets management** - AWS Secrets Manager for production
3. **Enable SSL/TLS** - Use AWS Certificate Manager
4. **Restrict network access** - Use security groups
5. **Regular updates** - Keep base images updated
6. **Scan images** - Use `trivy` or AWS ECR scanning
7. **Non-root user** - Already configured in Dockerfile.prod
8. **Read-only filesystem** - Where possible
9. **Resource limits** - Set CPU/memory limits
10. **Audit logs** - Enable CloudWatch Logs

---

## Cost Optimization

### AWS Cost Estimates (Monthly)

- **ECS Fargate** (2 tasks, 0.5 vCPU, 1GB): ~$30
- **RDS PostgreSQL** (db.t3.micro): ~$15
- **ElastiCache Redis** (cache.t3.micro): ~$12
- **ALB**: ~$20
- **EFS**: ~$0.30/GB
- **Data Transfer**: Variable
- **Total**: ~$80-100/month

### Cost Saving Tips

1. Use **Spot Instances** for non-critical workloads
2. Enable **Auto Scaling** to match demand
3. Use **Reserved Instances** for predictable workloads
4. Implement **CloudWatch Alarms** for cost monitoring
5. Use **S3 Lifecycle Policies** for old data
6. Enable **RDS Auto Pause** for dev environments

---

## Next Steps

1. ✅ Set up local development environment
2. ✅ Test application locally
3. ✅ Configure AWS resources
4. ✅ Deploy to AWS
5. ⬜ Set up CI/CD pipeline
6. ⬜ Configure monitoring and alerts
7. ⬜ Implement backup strategy
8. ⬜ Set up staging environment
9. ⬜ Performance testing
10. ⬜ Security audit

---

## Support

For issues or questions:
- Check logs: `docker-compose logs`
- Review documentation: `/docs`
- AWS Support: https://console.aws.amazon.com/support

---

**Last Updated**: December 23, 2024
**Version**: 1.0.0
