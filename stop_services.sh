#!/bin/bash

# RemotionVideoCreationAgent - Stop Services Script
# This script stops all running services

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  Stopping RemotionVideoCreationAgent${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Stop FastAPI server
echo -e "${YELLOW}Stopping FastAPI server...${NC}"
pkill -f "python api/main.py" 2>/dev/null || true
echo -e "${GREEN}✓ FastAPI server stopped${NC}"

# Stop Celery workers
echo -e "${YELLOW}Stopping Celery workers...${NC}"
pkill -f "celery.*api.main" 2>/dev/null || true
echo -e "${GREEN}✓ Celery workers stopped${NC}"

# Stop Redis
echo -e "${YELLOW}Stopping Redis...${NC}"
if command_exists brew; then
    brew services stop redis 2>/dev/null || true
else
    redis-cli shutdown 2>/dev/null || true
fi
echo -e "${GREEN}✓ Redis stopped${NC}"

# Check if any services are still running
echo -e "\n${YELLOW}Verifying all services are stopped...${NC}"

SERVICES_RUNNING=false

if pgrep -f "python api/main.py" >/dev/null 2>&1; then
    echo -e "${RED}⚠ FastAPI server is still running${NC}"
    SERVICES_RUNNING=true
fi

if pgrep -f "celery.*api.main" >/dev/null 2>&1; then
    echo -e "${RED}⚠ Celery worker is still running${NC}"
    SERVICES_RUNNING=true
fi

if pgrep -f "redis-server" >/dev/null 2>&1; then
    echo -e "${YELLOW}⚠ Redis might still be running (could be system service)${NC}"
fi

if [ "$SERVICES_RUNNING" = false ]; then
    echo -e "${GREEN}✓ All services stopped successfully!${NC}"
else
    echo -e "${YELLOW}Some services may still be running. You can force stop with:${NC}"
    echo -e "  ${BLUE}pkill -9 -f 'python api/main.py'${NC}"
    echo -e "  ${BLUE}pkill -9 -f 'celery.*api.main'${NC}"
fi

echo -e "\n${BLUE}========================================${NC}"
echo -e "${GREEN}  Services stopped${NC}"
echo -e "${BLUE}========================================${NC}"