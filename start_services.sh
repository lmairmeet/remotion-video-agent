#!/bin/bash

# RemotionVideoCreationAgent - Local Services Startup Script
# This script starts all required services for the video generation system

set -e  # Exit on error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project directory
PROJECT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
cd "$PROJECT_DIR"

echo -e "${BLUE}========================================${NC}"
echo -e "${BLUE}  RemotionVideoCreationAgent Startup${NC}"
echo -e "${BLUE}========================================${NC}\n"

# Function to check if a command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Function to check if a port is in use
port_in_use() {
    lsof -i :$1 >/dev/null 2>&1
}

# Function to cleanup on exit
cleanup() {
    echo -e "\n${YELLOW}Shutting down services...${NC}"

    # Kill background processes
    if [ ! -z "$CELERY_PID" ]; then
        kill $CELERY_PID 2>/dev/null || true
    fi

    if [ ! -z "$API_PID" ]; then
        kill $API_PID 2>/dev/null || true
    fi

    # Stop Redis if we started it
    if [ "$REDIS_STARTED" = "true" ]; then
        if command_exists brew; then
            brew services stop redis 2>/dev/null || true
        else
            redis-cli shutdown 2>/dev/null || true
        fi
    fi

    echo -e "${GREEN}Services stopped.${NC}"
    exit 0
}

# Set trap for cleanup on script exit
trap cleanup INT TERM EXIT

# Check dependencies
echo -e "${YELLOW}Checking dependencies...${NC}"

if ! command_exists redis-cli; then
    echo -e "${RED}Error: Redis is not installed.${NC}"
    echo "Install with: brew install redis"
    exit 1
fi

if ! command_exists python3; then
    echo -e "${RED}Error: Python 3 is not installed.${NC}"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo -e "${YELLOW}Virtual environment not found. Creating...${NC}"
    python3 -m venv venv
fi

# Activate virtual environment
echo -e "${GREEN}✓ Activating virtual environment${NC}"
source venv/bin/activate

# Install/update dependencies if needed
if [ ! -f ".deps_installed" ] || [ "requirements.txt" -nt ".deps_installed" ]; then
    echo -e "${YELLOW}Installing/updating dependencies...${NC}"
    pip install -r requirements.txt
    touch .deps_installed
fi

# Start Redis
echo -e "\n${YELLOW}Starting Redis...${NC}"
REDIS_STARTED=false

if port_in_use 6379; then
    echo -e "${GREEN}✓ Redis is already running on port 6379${NC}"
else
    if command_exists brew; then
        brew services start redis
    else
        redis-server --daemonize yes
    fi
    REDIS_STARTED=true

    # Wait for Redis to start
    for i in {1..10}; do
        if redis-cli ping >/dev/null 2>&1; then
            echo -e "${GREEN}✓ Redis started successfully${NC}"
            break
        fi
        sleep 1
    done
fi

# Check if API port is available
if port_in_use 8000; then
    echo -e "${RED}Error: Port 8000 is already in use.${NC}"
    echo "Please stop the existing service or change the port in .env.local"
    exit 1
fi

# Start Celery Worker in background
echo -e "\n${YELLOW}Starting Celery Worker...${NC}"
celery -A api.main:celery_app worker --loglevel=info > logs/celery.log 2>&1 &
CELERY_PID=$!
echo -e "${GREEN}✓ Celery Worker started (PID: $CELERY_PID)${NC}"

# Give Celery time to start
sleep 2

# Start FastAPI server (foreground)
echo -e "\n${YELLOW}Starting FastAPI Server...${NC}"
echo -e "${GREEN}✓ Server will be available at: ${BLUE}http://localhost:8000${NC}"
echo -e "${GREEN}✓ API Documentation: ${BLUE}http://localhost:8000/docs${NC}"
echo -e "${GREEN}✓ Health Check: ${BLUE}http://localhost:8000/health${NC}"
echo -e "\n${YELLOW}Press Ctrl+C to stop all services${NC}\n"
echo -e "${BLUE}========================================${NC}\n"

# Create logs directory if it doesn't exist
mkdir -p logs

# Store API PID for cleanup
python api/main.py 2>&1 | tee logs/api.log &
API_PID=$!

# Wait for API server to be fully started
echo -e "${YELLOW}Waiting for API server to start...${NC}"
for i in {1..30}; do
    if curl -s http://localhost:8000/health >/dev/null 2>&1; then
        echo -e "${GREEN}✓ API server is ready!${NC}\n"
        break
    fi
    sleep 1
done

echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}  All services are running!${NC}"
echo -e "${BLUE}========================================${NC}\n"

echo -e "${YELLOW}Service Status:${NC}"
echo -e "  • Redis:        ${GREEN}Running${NC} (port 6379)"
echo -e "  • API Server:   ${GREEN}Running${NC} (http://localhost:8000)"
echo -e "  • Celery:       ${GREEN}Running${NC} (background worker)"
echo -e "  • Logs:         ${BLUE}./logs/${NC}"

echo -e "\n${YELLOW}Quick Test:${NC}"
echo -e "  curl -X POST http://localhost:8000/api/v1/videos/create \\"
echo -e "    -H \"Content-Type: application/json\" \\"
echo -e "    -d '{\"webinar_url\":\"https://example.com/webinar\"}'"

echo -e "\n${YELLOW}Monitoring:${NC}"
echo -e "  • API Logs:     ${BLUE}tail -f logs/api.log${NC}"
echo -e "  • Celery Logs:  ${BLUE}tail -f logs/celery.log${NC}"

# Keep the script running
wait $API_PID