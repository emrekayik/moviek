@echo off
REM Docker Configuration Test Script for Moviek (Windows)
REM This script tests the Docker setup to ensure everything is configured correctly

setlocal enabledelayedexpansion
echo ==================================================
echo   Moviek Docker Configuration Test Script
echo ==================================================
echo.

set TESTS_PASSED=0
set TESTS_FAILED=0

REM Test 1: Check if Docker is installed
echo Test 1: Checking Docker installation...
docker --version >nul 2>&1
if %errorlevel% equ 0 (
    docker --version
    echo [PASS] Docker is installed
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] Docker is not installed
    set /a TESTS_FAILED+=1
    goto summary
)
echo.

REM Test 2: Check if Docker Compose is available
echo Test 2: Checking Docker Compose...
docker compose version >nul 2>&1
if %errorlevel% equ 0 (
    docker compose version
    echo [PASS] Docker Compose is available
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] Docker Compose is not available
    set /a TESTS_FAILED+=1
    goto summary
)
echo.

REM Test 3: Verify Dockerfile exists
echo Test 3: Checking Dockerfile...
if exist "Dockerfile" (
    echo [PASS] Dockerfile exists
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] Dockerfile not found
    set /a TESTS_FAILED+=1
)
echo.

REM Test 4: Verify compose.yaml exists
echo Test 4: Checking compose.yaml...
if exist "compose.yaml" (
    echo [PASS] compose.yaml exists
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] compose.yaml not found
    set /a TESTS_FAILED+=1
)
echo.

REM Test 5: Verify .dockerignore exists
echo Test 5: Checking .dockerignore...
if exist ".dockerignore" (
    echo [PASS] .dockerignore exists
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] .dockerignore not found
    set /a TESTS_FAILED+=1
)
echo.

REM Test 6: Check if required directories exist
echo Test 6: Checking required directories...
if exist "src" (
    echo [PASS] src\ directory exists
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] src\ directory not found
    set /a TESTS_FAILED+=1
)

if exist "data" (
    echo [PASS] data\ directory exists
    set /a TESTS_PASSED+=1
) else (
    echo [INFO] data\ directory not found (will be created)
    mkdir data
    echo [PASS] Created data\ directory
    set /a TESTS_PASSED+=1
)
echo.

REM Test 7: Check for required content in Dockerfile
echo Test 7: Checking Dockerfile content...
findstr /C:"CMD" Dockerfile >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Dockerfile has CMD instruction
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] Dockerfile missing CMD instruction
    set /a TESTS_FAILED+=1
)

findstr /C:"EXPOSE 8501" Dockerfile >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Dockerfile exposes port 8501
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] Dockerfile doesn't expose port 8501
    set /a TESTS_FAILED+=1
)

findstr /C:"HEALTHCHECK" Dockerfile >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Dockerfile has HEALTHCHECK configured
    set /a TESTS_PASSED+=1
) else (
    echo [INFO] Dockerfile doesn't have HEALTHCHECK (recommended)
)
echo.

REM Test 8: Validate compose.yaml syntax
echo Test 8: Validating compose.yaml...
docker compose config >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] compose.yaml syntax is valid
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] compose.yaml has syntax errors
    docker compose config
    set /a TESTS_FAILED+=1
)
echo.

REM Test 9: Check if port 8501 is available
echo Test 9: Checking if port 8501 is available...
netstat -an | findstr ":8501" >nul 2>&1
if %errorlevel% equ 0 (
    echo [INFO] Port 8501 is already in use (you may need to stop existing containers)
) else (
    echo [PASS] Port 8501 is available
    set /a TESTS_PASSED+=1
)
echo.

REM Test 10: Try to build the Docker image
echo Test 10: Building Docker image (this may take a few minutes)...
echo [INFO] Running: docker build -t moviek-test .
docker build -t moviek-test . >docker-build.log 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Docker image built successfully
    set /a TESTS_PASSED+=1
    for /f "tokens=*" %%i in ('docker images moviek-test --format "{{.Size}}"') do (
        echo [INFO] Image size: %%i
    )
) else (
    echo [FAIL] Docker image build failed
    set /a TESTS_FAILED+=1
    echo Last 20 lines of build log:
    powershell -Command "Get-Content docker-build.log -Tail 20"
)
echo.

REM Test 11: Check if image was created
echo Test 11: Verifying Docker image...
docker images | findstr "moviek-test" >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Docker image 'moviek-test' exists
    set /a TESTS_PASSED+=1
) else (
    echo [FAIL] Docker image 'moviek-test' was not created
    set /a TESTS_FAILED+=1
)
echo.

REM Test 12: Try to start container briefly
echo Test 12: Testing container startup...
echo [INFO] Starting container for 10 seconds...
docker run -d --name moviek-test-container -p 8502:8501 moviek-test >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Container started successfully
    set /a TESTS_PASSED+=1
    timeout /t 10 /nobreak >nul

    REM Check if container is still running
    docker ps | findstr "moviek-test-container" >nul 2>&1
    if %errorlevel% equ 0 (
        echo [PASS] Container is running
        set /a TESTS_PASSED+=1
    ) else (
        echo [FAIL] Container stopped unexpectedly
        set /a TESTS_FAILED+=1
        echo Container logs:
        docker logs moviek-test-container 2>&1
    )

    REM Cleanup
    echo [INFO] Stopping and removing test container...
    docker stop moviek-test-container >nul 2>&1
    docker rm moviek-test-container >nul 2>&1
) else (
    echo [FAIL] Failed to start container
    set /a TESTS_FAILED+=1
    docker logs moviek-test-container 2>&1
)
echo.

REM Test 13: Cleanup test image
echo Test 13: Cleaning up test artifacts...
docker rmi moviek-test >nul 2>&1
if %errorlevel% equ 0 (
    echo [PASS] Removed test image
    set /a TESTS_PASSED+=1
) else (
    echo [INFO] Could not remove test image (may not exist)
)
echo.

REM Summary
:summary
echo ==================================================
echo   Test Summary
echo ==================================================
echo Tests Passed: %TESTS_PASSED%
echo Tests Failed: %TESTS_FAILED%
echo.

if %TESTS_FAILED% equ 0 (
    echo All tests passed! Docker configuration is ready.
    echo.
    echo Next steps:
    echo   1. Run 'docker compose up --build' to start the application
    echo   2. Access the app at http://localhost:8501
    echo   3. Check README.Docker.md for more information
    exit /b 0
) else (
    echo Some tests failed. Please review the errors above.
    echo.
    echo Common fixes:
    echo   - Ensure Docker Desktop is running
    echo   - Check that all required files exist
    echo   - Review Dockerfile and compose.yaml for errors
    echo   - Stop any containers using port 8501
    exit /b 1
)
