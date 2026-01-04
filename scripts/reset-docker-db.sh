#!/bin/bash
# Reset Docker database - USE WITH CAUTION
# This script completely resets the database and re-runs migrations

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${RED}╔════════════════════════════════════════════╗${NC}"
echo -e "${RED}║   WARNING: Database Reset Script          ║${NC}"
echo -e "${RED}║   This will DELETE ALL DATA!               ║${NC}"
echo -e "${RED}╚════════════════════════════════════════════╝${NC}"
echo ""

# Confirm action
read -p "Are you sure you want to reset the database? (type 'yes' to confirm): " confirm
if [ "$confirm" != "yes" ]; then
    echo -e "${YELLOW}Aborted.${NC}"
    exit 0
fi

echo -e "\n${YELLOW}Step 1: Stopping containers...${NC}"
docker-compose stop backend

echo -e "\n${YELLOW}Step 2: Dropping database...${NC}"
docker-compose exec postgres psql -U postgres -c "DROP DATABASE IF EXISTS ngo_donation;"

echo -e "\n${YELLOW}Step 3: Creating fresh database...${NC}"
docker-compose exec postgres psql -U postgres -c "CREATE DATABASE ngo_donation;"

echo -e "\n${YELLOW}Step 4: Running init script...${NC}"
docker-compose exec postgres psql -U postgres -d ngo_donation -f /docker-entrypoint-initdb.d/init-db.sql

echo -e "\n${YELLOW}Step 5: Starting backend...${NC}"
docker-compose start backend

echo -e "\n${YELLOW}Step 6: Waiting for backend to be ready...${NC}"
sleep 5

echo -e "\n${YELLOW}Step 7: Running migrations...${NC}"
docker-compose exec backend alembic upgrade head

echo -e "\n${GREEN}╔════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Database Reset Complete! ✓               ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"

echo -e "\n${GREEN}Next steps:${NC}"
echo -e "  1. Seed test data: ${YELLOW}docker-compose exec backend python populate_test_ngos.py${NC}"
echo -e "  2. Create test donor: ${YELLOW}docker-compose exec backend python create_test_donor.py${NC}"
echo -e "  3. Verify setup: ${YELLOW}docker-compose exec backend python verify_setup.py${NC}"
