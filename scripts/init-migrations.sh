#!/bin/bash
# Safe database migration script for Docker
# Handles both fresh setups and existing databases

set -e

# Colors
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

echo -e "${GREEN}╔════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Database Migration Script                ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"

# Check if backend container is running
if ! docker-compose ps backend | grep -q "Up"; then
    echo -e "${RED}Error: Backend container is not running${NC}"
    echo -e "${YELLOW}Start it with: docker-compose up -d backend${NC}"
    exit 1
fi

# Check if database is accessible
echo -e "\n${YELLOW}Checking database connection...${NC}"
if ! docker-compose exec backend python -c "from src.database import engine; engine.connect()" 2>/dev/null; then
    echo -e "${RED}Error: Cannot connect to database${NC}"
    echo -e "${YELLOW}Make sure PostgreSQL container is running and healthy${NC}"
    exit 1
fi
echo -e "${GREEN}✓ Database connection successful${NC}"

# Check current migration status
echo -e "\n${YELLOW}Checking migration status...${NC}"
CURRENT_VERSION=$(docker-compose exec -T backend alembic current 2>/dev/null | grep -oP '(?<=\(head\) )[0-9]+' || echo "none")

if [ "$CURRENT_VERSION" = "none" ]; then
    echo -e "${YELLOW}No migrations applied yet. This appears to be a fresh database.${NC}"
    
    # Check if ENUMs already exist (partial migration)
    ENUM_EXISTS=$(docker-compose exec -T postgres psql -U postgres -d ngo_donation -tAc "SELECT EXISTS (SELECT 1 FROM pg_type WHERE typname = 'languageenum');" 2>/dev/null || echo "f")
    
    if [ "$ENUM_EXISTS" = "t" ]; then
        echo -e "${YELLOW}⚠ Warning: Database has partial migration (ENUMs exist but tables don't)${NC}"
        echo -e "${YELLOW}This usually happens when a previous migration failed.${NC}"
        echo ""
        echo -e "${YELLOW}Options:${NC}"
        echo -e "  1. Reset database completely: ${GREEN}./scripts/reset-docker-db.sh${NC}"
        echo -e "  2. Try migration anyway (may fail): ${GREEN}docker-compose exec backend alembic upgrade head${NC}"
        echo ""
        read -p "Do you want to reset the database? (y/n): " reset_choice
        if [ "$reset_choice" = "y" ]; then
            ./scripts/reset-docker-db.sh
            exit 0
        fi
    fi
else
    echo -e "${GREEN}✓ Current migration version: $CURRENT_VERSION${NC}"
fi

# Run migrations
echo -e "\n${YELLOW}Running migrations...${NC}"
if docker-compose exec -T backend alembic upgrade head; then
    echo -e "${GREEN}✓ Migrations completed successfully${NC}"
else
    echo -e "${RED}✗ Migration failed${NC}"
    echo ""
    echo -e "${YELLOW}Common solutions:${NC}"
    echo -e "  1. Check logs: ${GREEN}docker-compose logs backend${NC}"
    echo -e "  2. Reset database: ${GREEN}./scripts/reset-docker-db.sh${NC}"
    echo -e "  3. Check if ENUMs exist: ${GREEN}docker-compose exec postgres psql -U postgres -d ngo_donation -c \"\\dT\"${NC}"
    exit 1
fi

# Verify migration
echo -e "\n${YELLOW}Verifying migration...${NC}"
NEW_VERSION=$(docker-compose exec -T backend alembic current 2>/dev/null | grep -oP '(?<=\(head\) )[0-9]+' || echo "none")
echo -e "${GREEN}✓ Current version: $NEW_VERSION${NC}"

# Check if tables were created
TABLE_COUNT=$(docker-compose exec -T postgres psql -U postgres -d ngo_donation -tAc "SELECT COUNT(*) FROM information_schema.tables WHERE table_schema = 'public' AND table_type = 'BASE TABLE';" 2>/dev/null || echo "0")
echo -e "${GREEN}✓ Tables created: $TABLE_COUNT${NC}"

echo -e "\n${GREEN}╔════════════════════════════════════════════╗${NC}"
echo -e "${GREEN}║   Migration Complete! ✓                    ║${NC}"
echo -e "${GREEN}╚════════════════════════════════════════════╝${NC}"

echo -e "\n${GREEN}Next steps:${NC}"
echo -e "  1. Seed test data: ${YELLOW}docker-compose exec backend python populate_test_ngos.py${NC}"
echo -e "  2. Create test donor: ${YELLOW}docker-compose exec backend python create_test_donor.py${NC}"
echo -e "  3. Verify setup: ${YELLOW}docker-compose exec backend python verify_setup.py${NC}"
