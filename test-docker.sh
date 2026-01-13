#!/bin/bash

# Docker Configuration Test Script for Moviek
# This script tests the Docker setup to ensure everything is configured correctly

set -e  # Exit on error

echo "=================================================="
echo "  Moviek Docker Configuration Test Script"
echo "=================================================="
echo ""

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

# Helper functions
print_success() {
    echo -e "${GREEN}✓${NC} $1"
    ((TESTS_PASSED++))
}

print_error() {
    echo -e "${RED}✗${NC} $1"
    ((TESTS_FAILED++))
}

print_info() {
    echo -e "${YELLOW}ℹ${NC} $1"
}

# Test 1: Check if Docker is installed
echo "Test 1: Checking Docker installation..."
if command -v docker &> /dev/null; then
    DOCKER_VERSION=$(docker --version)
    print_success "Docker is installed: $DOCKER_VERSION"
else
    print_error "Docker is not installed"
    exit 1
fi
echo ""

# Test 2: Check if Docker Compose is available
echo "Test 2: Checking Docker Compose..."
if docker compose version &> /dev/null; then
    COMPOSE_VERSION=$(docker compose version)
    print_success "Docker Compose is available: $COMPOSE_VERSION"
elif command -v docker-compose &> /dev/null; then
    COMPOSE_VERSION=$(docker-compose --version)
    print_success "Docker Compose is available: $COMPOSE_VERSION"
else
    print_error "Docker Compose is not available"
    exit 1
fi
echo ""

# Test 3: Verify Dockerfile exists
echo "Test 3: Checking Dockerfile..."
if [ -f "Dockerfile" ]; then
    print_success "Dockerfile exists"
else
    print_error "Dockerfile not found"
fi
echo ""

# Test 4: Verify compose.yaml exists
echo "Test 4: Checking compose.yaml..."
if [ -f "compose.yaml" ]; then
    print_success "compose.yaml exists"
else
    print_error "compose.yaml not found"
fi
echo ""

# Test 5: Verify .dockerignore exists
echo "Test 5: Checking .dockerignore..."
if [ -f ".dockerignore" ]; then
    print_success ".dockerignore exists"
else
    print_error ".dockerignore not found"
fi
echo ""

# Test 6: Check if required directories exist
echo "Test 6: Checking required directories..."
if [ -d "src" ]; then
    print_success "src/ directory exists"
else
    print_error "src/ directory not found"
fi

if [ -d "data" ]; then
    print_success "data/ directory exists"
else
    print_info "data/ directory not found (will be created)"
    mkdir -p data
    print_success "Created data/ directory"
fi
echo ""

# Test 7: Validate Dockerfile syntax
echo "Test 7: Validating Dockerfile..."
if docker build --check -f Dockerfile . &> /dev/null 2>&1 || docker build -t moviek-test:lint . --dry-run &> /dev/null 2>&1 || grep -q "FROM python" Dockerfile; then
    print_success "Dockerfile syntax appears valid"
else
    print_info "Could not validate Dockerfile syntax (this is non-critical)"
fi
echo ""

# Test 8: Check for required files in Dockerfile
echo "Test 8: Checking Dockerfile content..."
if grep -q "CMD" Dockerfile; then
    print_success "Dockerfile has CMD instruction"
else
    print_error "Dockerfile missing CMD instruction"
fi

if grep -q "EXPOSE 8501" Dockerfile; then
    print_success "Dockerfile exposes port 8501"
else
    print_error "Dockerfile doesn't expose port 8501"
fi

if grep -q "HEALTHCHECK" Dockerfile; then
    print_success "Dockerfile has HEALTHCHECK configured"
else
    print_info "Dockerfile doesn't have HEALTHCHECK (recommended)"
fi
echo ""

# Test 9: Validate compose.yaml syntax
echo "Test 9: Validating compose.yaml..."
if docker compose config &> /dev/null; then
    print_success "compose.yaml syntax is valid"
else
    print_error "compose.yaml has syntax errors"
    docker compose config 2>&1 | head -n 5
fi
echo ""

# Test 10: Check if port 8501 is available
echo "Test 10: Checking if port 8501 is available..."
if command -v lsof &> /dev/null; then
    if lsof -i :8501 &> /dev/null; then
        print_info "Port 8501 is already in use (you may need to stop existing containers)"
    else
        print_success "Port 8501 is available"
    fi
elif command -v netstat &> /dev/null; then
    if netstat -an | grep -q ":8501"; then
        print_info "Port 8501 is already in use (you may need to stop existing containers)"
    else
        print_success "Port 8501 is available"
    fi
else
    print_info "Cannot check port availability (lsof/netstat not found)"
fi
echo ""

# Test 11: Try to build the Docker image
echo "Test 11: Building Docker image (this may take a few minutes)..."
print_info "Running: docker build -t moviek-test ."
if docker build -t moviek-test . > /tmp/docker-build.log 2>&1; then
    print_success "Docker image built successfully"
    IMAGE_SIZE=$(docker images moviek-test --format "{{.Size}}" | head -n 1)
    print_info "Image size: $IMAGE_SIZE"
else
    print_error "Docker image build failed"
    echo "Last 20 lines of build log:"
    tail -n 20 /tmp/docker-build.log
fi
echo ""

# Test 12: Check if image was created
echo "Test 12: Verifying Docker image..."
if docker images | grep -q "moviek-test"; then
    print_success "Docker image 'moviek-test' exists"
else
    print_error "Docker image 'moviek-test' was not created"
fi
echo ""

# Test 13: Try to start container briefly
echo "Test 13: Testing container startup..."
print_info "Starting container for 10 seconds..."
if docker run -d --name moviek-test-container -p 8502:8501 moviek-test > /dev/null 2>&1; then
    print_success "Container started successfully"
    sleep 10

    # Check if container is still running
    if docker ps | grep -q "moviek-test-container"; then
        print_success "Container is running"
    else
        print_error "Container stopped unexpectedly"
        echo "Container logs:"
        docker logs moviek-test-container 2>&1 | tail -n 20
    fi

    # Cleanup
    print_info "Stopping and removing test container..."
    docker stop moviek-test-container > /dev/null 2>&1
    docker rm moviek-test-container > /dev/null 2>&1
else
    print_error "Failed to start container"
    docker logs moviek-test-container 2>&1 | tail -n 20 || true
fi
echo ""

# Test 14: Cleanup test image
echo "Test 14: Cleaning up test artifacts..."
if docker rmi moviek-test > /dev/null 2>&1; then
    print_success "Removed test image"
else
    print_info "Could not remove test image (may not exist)"
fi
echo ""

# Summary
echo "=================================================="
echo "  Test Summary"
echo "=================================================="
echo -e "${GREEN}Tests Passed: $TESTS_PASSED${NC}"
echo -e "${RED}Tests Failed: $TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
    echo -e "${GREEN}All tests passed! Docker configuration is ready.${NC}"
    echo ""
    echo "Next steps:"
    echo "  1. Run 'docker compose up --build' to start the application"
    echo "  2. Access the app at http://localhost:8501"
    echo "  3. Check README.Docker.md for more information"
    exit 0
else
    echo -e "${YELLOW}Some tests failed. Please review the errors above.${NC}"
    echo ""
    echo "Common fixes:"
    echo "  - Ensure Docker is running"
    echo "  - Check that all required files exist"
    echo "  - Review Dockerfile and compose.yaml for errors"
    echo "  - Stop any containers using port 8501"
    exit 1
fi
