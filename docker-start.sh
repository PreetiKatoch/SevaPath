#!/bin/bash
# Quick start script for Docker deployment

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}╔════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   NGO Donation Platform - Docker Setup    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo -e "${RED}Error: Docker is not installed${NC}"
    echo "Please install Docker from: https://www.docker.com/get-started"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Error: Docker Compose is not installed${NC}"
    echo "Please install Docker Compose"
    exit 1
fi

# Check if .env file exists
if [ ! -f .env ]; then
    echo -e "${YELLOW}Creating .env file from template...${NC}"
    cp .env.docker .env
    
    echo -e "${YELLOW}Generating secure keys...${NC}"
    
    # Generate SECRET_KEY
    SECRET_KEY=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))" 2>/dev/null || openssl rand -base64 32)
    sed -i.bak "s/your_secret_key_here_min_32_chars/$SECRET_KEY/" .env
    
    # Generate JWT_SECRET_KEY
    JWT_SECRET=$(python3 -c "import secrets; print(secrets.token_urlsafe(32))" 2>/dev/null || openssl rand -base64 32)
    sed -i.bak "s/your_jwt_secret_key_here/$JWT_SECRET/" .env
    
    # Generate ENCRYPTION_KEY
    ENCRYPTION_KEY=$(python3 -c "from cryptography.fernet import Fernet; print(Fernet.generate_key().decode())" 2>/dev/null || openssl rand -base64 32)
    sed -i.bak "s/your_encryption_key_here_base64_encoded/$ENCRYPTION_KEY/" .env
    
    # Generate DATABASE_PASSWORD
    DB_PASSWORD=$(python3 -c "import secrets; print(secrets.token_urlsafe(16))" 2>/dev/null || openssl rand -base64 16)
    sed -i.bak "s/your_secure_password_here/$DB_PASSWORD/g" .env
    
    rm -f .env.bak
    
    echo -e "${GREEN}✓ .env file created with secure keys${NC}"
    echo -e "${YELLOW}Please review and update .env file with your specific configuration${NC}"
fi

# Build images
echo -e "\n${YELLOW}Building Docker images...${NC}"
docker-compose build

# Start services
echo -e "\n${YELLOW}Starting services...${NC}"
docker-compose up -d

# Wait for services to be healthy
echo -e "\n${YELLOW}Waiting for services to be ready...${NC}"
sleep 10

# Check if backend is healthy
MAX_RETRIES=30
RETRY_COUNT=0
while [ $RETRY_COUNT -lt $MAX_RETRIES ]; do
    if curl -f http://localhost:8000/health &> /dev/null; then
        echo -e "${GREEN}✓ Backend is healthy${NC}"
        break
    fi
    RETRY_COUNT=$((RETRY_COUNT + 1))
    echo -e "${YELLOW}Waiting for backend... ($RETRY_COUNT/$MAX_RETRIES)${NC}"
    sleep 2
done

if [ $RETRY_COUNT -eq $MAX_RETRIES ]; then
    echo -e "${RED}Error: Backend failed to start${NC}"
    echo "Check logs with: docker-compose logs backend"
    exit 1
fi

# Run database migrations
echo -e "\n${YELLOW}Running database migrations...${NC}"
docker-compose exec -T backend alembic upgrade head

# Seed initial data (optional)
echo -e "\n${YELLOW}Seeding initial data...${NC}"
docker-compose exec -T backend python seed_planetary_mappings.py 2>/dev/null || echo "Seed script not found, skipping..."

# Show status
echo -e "\n${GREEN}╔════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║          Setup Complete! 🎉                ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"

echo -e "\n${GREEN}Services are running:${NC}"
docker-compose ps

echo -e "\n${GREEN}Access your application:${NC}"
echo -e "  Frontend:        ${YELLOW}http://localhost${NC}"
echo -e "  Backend API:     ${YELLOW}http://localhost:8000${NC}"
echo -e "  API Docs:        ${YELLOW}http://localhost:8000/docs${NC}"
echo -e "  PostgreSQL:      ${YELLOW}localhost:5432${NC}"
echo -e "  Redis:           ${YELLOW}localhost:6379${NC}"

echo -e "\n${GREEN}Useful commands:${NC}"
echo -e "  View logs:       ${YELLOW}docker-compose logs -f${NC}"
echo -e "  Stop services:   ${YELLOW}docker-compose stop${NC}"
echo -e "  Restart:         ${YELLOW}docker-compose restart${NC}"
echo -e "  Clean up:        ${YELLOW}docker-compose down -v${NC}"

echo -e "\n${GREEN}For more information, see DOCKER_DEPLOYMENT_GUIDE.md${NC}"
