@echo off
REM MovieLens Dataset Initialization Script for Windows
REM This script checks if the dataset exists and optionally downloads it

setlocal enabledelayedexpansion

set DATA_DIR=C:\app\data
set MOVIELENS_DIR=%DATA_DIR%\ml-25m
set ZIP_FILE=%DATA_DIR%\ml-25m.zip
set RATINGS_FILE=%MOVIELENS_DIR%\ratings.csv
set MOVIES_FILE=%MOVIELENS_DIR%\movies.csv

REM If running in Docker, use /app/data
if exist "/app/data" (
    set DATA_DIR=/app/data
    set MOVIELENS_DIR=/app/data/ml-25m
    set ZIP_FILE=/app/data/ml-25m.zip
    set RATINGS_FILE=/app/data/ml-25m/ratings.csv
    set MOVIES_FILE=/app/data/ml-25m/movies.csv
)

REM If running locally, use current directory
if exist "data" (
    set DATA_DIR=data
    set MOVIELENS_DIR=data\ml-25m
    set ZIP_FILE=data\ml-25m.zip
    set RATINGS_FILE=data\ml-25m\ratings.csv
    set MOVIES_FILE=data\ml-25m\movies.csv
)

echo ==================================
echo moviek
echo MovieLens Dataset Initialization
echo ==================================
echo.

REM Check if dataset already exists
if exist "%RATINGS_FILE%" (
    if exist "%MOVIES_FILE%" (
        echo [OK] Dataset already exists at %MOVIELENS_DIR%
        echo [OK] Files found:
        dir /b "%MOVIELENS_DIR%\*.csv" 2>nul
        echo.
        echo Dataset is ready!
        exit /b 0
    )
)

echo Dataset not found. Checking for zip file...

REM Check if zip file exists
if exist "%ZIP_FILE%" (
    echo [OK] Found zip file at %ZIP_FILE%
    echo Extracting...

    REM Try to extract using PowerShell
    powershell -Command "Expand-Archive -Path '%ZIP_FILE%' -DestinationPath '%DATA_DIR%' -Force"

    if exist "%RATINGS_FILE%" (
        echo [OK] Successfully extracted dataset
        echo [OK] Dataset location: %MOVIELENS_DIR%
        dir "%MOVIELENS_DIR%\*.csv"
        exit /b 0
    ) else (
        echo [ERROR] Extraction failed - ratings.csv not found
        exit /b 1
    )
)

echo.
echo ================================================
echo Dataset not found!
echo ================================================
echo.
echo The MovieLens 25M dataset is required but not found.
echo.
echo Please download it manually:
echo   1. Visit: https://grouplens.org/datasets/movielens/25m/
echo   2. Download: ml-25m.zip (~265 MB)
echo   3. Place it in: %DATA_DIR%\
echo.
echo Alternative - Download automatically:
echo.
echo   From your command prompt (not in Docker):
echo   cd data
echo   curl -L -o ml-25m.zip https://files.grouplens.org/datasets/movielens/ml-25m.zip
echo   powershell -Command "Expand-Archive -Path ml-25m.zip -DestinationPath . -Force"
echo.
set /p DOWNLOAD="Download dataset now? (Y/N): "

if /i "%DOWNLOAD%"=="Y" (
    echo Downloading MovieLens 25M dataset (~265 MB)...
    echo This may take a few minutes depending on your connection...
    echo.

    cd /d "%DATA_DIR%"

    REM Try curl first (available in Windows 10+)
    where curl >nul 2>&1
    if %errorlevel% equ 0 (
        curl -L -o ml-25m.zip https://files.grouplens.org/datasets/movielens/ml-25m.zip
    ) else (
        REM Fall back to PowerShell
        echo Using PowerShell to download...
        powershell -Command "& {[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12; Invoke-WebRequest -Uri 'https://files.grouplens.org/datasets/movielens/ml-25m.zip' -OutFile 'ml-25m.zip'}"
    )

    if exist "%ZIP_FILE%" (
        echo [OK] Download complete. Extracting...
        powershell -Command "Expand-Archive -Path '%ZIP_FILE%' -DestinationPath '%DATA_DIR%' -Force"

        if exist "%RATINGS_FILE%" (
            echo [OK] Dataset successfully installed!
            echo [OK] Location: %MOVIELENS_DIR%
            echo.
            echo Dataset files:
            dir "%MOVIELENS_DIR%\*.csv"
            exit /b 0
        ) else (
            echo [ERROR] Extraction failed
            exit /b 1
        )
    ) else (
        echo [ERROR] Download failed
        exit /b 1
    )
) else (
    echo.
    echo Skipping automatic download.
    echo Please download the dataset manually and restart the application.
    exit /b 1
)
