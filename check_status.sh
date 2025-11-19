#!/bin/bash

# RemotionVideoCreationAgent - Status Check Script
# This script checks the status of all services

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  RemotionVideoCreationAgent Status${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Function to check if a service is running
check_service() {
    local service_name=$1
    local check_command=$2
    local port=$3

    printf "%-20s" "$service_name:"

    if eval "$check_command" >/dev/null 2>&1; then
        if [ ! -z "$port" ]; then
            echo -e "${GREEN}Running${NC} (port $port)"
        else
            echo -e "${GREEN}Running${NC}"
        fi
        return 0
    else
        echo -e "${RED}Not running${NC}"
        return 1
    fi
}

# Check services
ALL_RUNNING=true

check_service "Redis" "redis-cli ping" "6379" || ALL_RUNNING=false
check_service "FastAPI Server" "curl -s http://localhost:8000/health" "8000" || ALL_RUNNING=false
check_service "Celery Worker" "pgrep -f 'celery.*api.main'" "" || ALL_RUNNING=false

echo ""

# Check API endpoints
if curl -s http://localhost:8000/health >/dev/null 2>&1; then
    echo -e "${YELLOW}API Endpoints:${NC}"
    echo -e "  • Health:       ${BLUE}http://localhost:8000/health${NC}"
    echo -e "  • Docs:         ${BLUE}http://localhost:8000/docs${NC}"
    echo -e "  • Create Video: ${BLUE}POST http://localhost:8000/api/v1/videos/create${NC}"
fi

# Check configuration
echo -e "\n${YELLOW}Configuration:${NC}"

if [ -f ".env.local" ]; then
    if grep -q "FAL_KEY=" .env.local 2>/dev/null; then
        echo -e "  • fal.ai (Veo3):    ${GREEN}Configured${NC}"
    else
        echo -e "  • fal.ai (Veo3):    ${RED}Not configured${NC}"
    fi

    if grep -q "ELEVENLABS_API_KEY=" .env.local 2>/dev/null; then
        echo -e "  • ElevenLabs:       ${GREEN}Configured${NC}"
    else
        echo -e "  • ElevenLabs:       ${RED}Not configured${NC}"
    fi
else
    echo -e "  • Configuration:    ${RED}.env.local not found${NC}"
fi

# Summary
echo -e "\n${BLUE}========================================${NC}"
if [ "$ALL_RUNNING" = true ]; then
    echo -e "${GREEN}  System Status: READY${NC}"
    echo -e "\n${YELLOW}To create a video:${NC}"
    echo -e "  curl -X POST http://localhost:8000/api/v1/videos/create \\"
    echo -e "    -H \"Content-Type: application/json\" \\"
    echo -e "    -d '{\"webinar_url\":\"https://example.com/webinar\"}'"
else
    echo -e "${RED}  System Status: NOT READY${NC}"
    echo -e "\n${YELLOW}To start all services:${NC}"
    echo -e "  ${BLUE}./start_services.sh${NC}"
fi
echo -e "${BLUE}========================================${NC}"