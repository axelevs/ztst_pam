#!/bin/bash

#############################################
# PAM System - Тестовый скрипт
# Проверяет работоспособность всей системы
#############################################

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

echo ""
echo "╔═══════════════════════════════════════════════════╗"
echo "║     PAM System - System Test                      ║"
echo "╚═══════════════════════════════════════════════════╝"
echo ""

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

test_endpoint() {
    local name=$1
    local url=$2
    local expected_code=${3:-200}

    echo -n "Testing $name... "

    response=$(curl -s -o /dev/null -w "%{http_code}" "$url" 2>/dev/null)

    if [ "$response" = "$expected_code" ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $response)"
        ((TESTS_PASSED++))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (Expected HTTP $expected_code, got $response)"
        ((TESTS_FAILED++))
        return 1
    fi
}

test_port() {
    local name=$1
    local host=$2
    local port=$3

    echo -n "Testing $name on port $port... "

    if nc -z "$host" "$port" 2>/dev/null || timeout 1 bash -c "cat < /dev/null > /dev/tcp/$host/$port" 2>/dev/null; then
        echo -e "${GREEN}✓ PASS${NC}"
        ((TESTS_PASSED++))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC}"
        ((TESTS_FAILED++))
        return 1
    fi
}

test_docker_service() {
    local service=$1

    echo -n "Testing Docker service: $service... "

    cd docker 2>/dev/null || cd ../docker 2>/dev/null

    if docker-compose ps | grep -q "$service.*Up"; then
        echo -e "${GREEN}✓ PASS${NC}"
        ((TESTS_PASSED++))
        cd - > /dev/null
        return 0
    else
        echo -e "${RED}✗ FAIL${NC}"
        ((TESTS_FAILED++))
        cd - > /dev/null
        return 1
    fi
}

echo -e "${BLUE}═══ Docker Services ═══${NC}"
test_docker_service "postgres"
test_docker_service "redis"
test_docker_service "backend"
test_docker_service "frontend"

echo ""
echo -e "${BLUE}═══ Network Ports ═══${NC}"
test_port "PostgreSQL" "localhost" 5432
test_port "Redis" "localhost" 6379
test_port "Backend API" "localhost" 8000
test_port "Frontend" "localhost" 3000
test_port "SSH Proxy" "localhost" 2222
test_port "RDP Proxy" "localhost" 13389

echo ""
echo -e "${BLUE}═══ HTTP Endpoints ═══${NC}"
test_endpoint "Backend Health" "http://localhost:8000/health"
test_endpoint "Backend Root" "http://localhost:8000/"
test_endpoint "API Docs" "http://localhost:8000/docs"
test_endpoint "Frontend" "http://localhost:3000/"

echo ""
echo -e "${BLUE}═══ Database Connectivity ═══${NC}"

cd docker 2>/dev/null || cd ../docker 2>/dev/null
echo -n "Testing PostgreSQL connection... "
if docker-compose exec -T postgres pg_isready -U pam_user -d pam_db > /dev/null 2>&1; then
    echo -e "${GREEN}✓ PASS${NC}"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAIL${NC}"
    ((TESTS_FAILED++))
fi

echo -n "Testing Redis connection... "
if docker-compose exec -T redis redis-cli ping 2>&1 | grep -q "PONG"; then
    echo -e "${GREEN}✓ PASS${NC}"
    ((TESTS_PASSED++))
else
    echo -e "${RED}✗ FAIL${NC}"
    ((TESTS_FAILED++))
fi
cd - > /dev/null

echo ""
echo "╔═══════════════════════════════════════════════════╗"
echo "║              Test Results                         ║"
echo "╚═══════════════════════════════════════════════════╝"
echo ""
echo -e "Total Tests: $((TESTS_PASSED + TESTS_FAILED))"
echo -e "${GREEN}Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Failed: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}🎉 All tests passed! System is healthy.${NC}"
    echo ""
    echo "You can now access:"
    echo "  - Frontend:    http://localhost:3000"
    echo "  - Backend API: http://localhost:8000"
    echo "  - API Docs:    http://localhost:8000/docs"
    exit 0
else
    echo -e "${RED}⚠️  Some tests failed. Check the logs above.${NC}"
    echo ""
    echo "Troubleshooting:"
    echo "  - Check logs: docker-compose logs"
    echo "  - Restart: docker-compose restart"
    echo "  - Rebuild: docker-compose up -d --build"
    exit 1
fi
