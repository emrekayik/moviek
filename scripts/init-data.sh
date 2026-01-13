#!/bin/bash
# MovieLens Dataset Initialization Script
# This script checks if the dataset exists and optionally downloads it

set -e

DATA_DIR="/app/data"
MOVIELENS_DIR="${DATA_DIR}/ml-25m"
ZIP_FILE="${DATA_DIR}/ml-25m.zip"
RATINGS_FILE="${MOVIELENS_DIR}/ratings.csv"
MOVIES_FILE="${MOVIELENS_DIR}/movies.csv"

echo "=================================="
echo "MovieLens Dataset Initialization"
echo "=================================="
echo ""

# Check if dataset already exists
if [ -f "$RATINGS_FILE" ] && [ -f "$MOVIES_FILE" ]; then
    echo "✓ Dataset already exists at $MOVIELENS_DIR"
    echo "✓ Files found:"
    ls -lh "$MOVIELENS_DIR"/*.csv 2>/dev/null || echo "  - CSV files present"
    echo ""
    echo "Dataset is ready!"
    exit 0
fi

echo "Dataset not found. Checking for zip file..."

# Check if zip file exists
if [ -f "$ZIP_FILE" ]; then
    echo "✓ Found zip file at $ZIP_FILE"
    echo "Extracting..."
    cd "$DATA_DIR"
    unzip -q "$ZIP_FILE"

    if [ -f "$RATINGS_FILE" ]; then
        echo "✓ Successfully extracted dataset"
        echo "✓ Dataset location: $MOVIELENS_DIR"
        ls -lh "$MOVIELENS_DIR"/*.csv
        exit 0
    else
        echo "✗ Extraction failed - ratings.csv not found"
        exit 1
    fi
fi

echo ""
echo "================================================"
echo "Dataset not found!"
echo "================================================"
echo ""
echo "The MovieLens 25M dataset is required but not found."
echo ""
echo "Please download it manually:"
echo "  1. Visit: https://grouplens.org/datasets/movielens/25m/"
echo "  2. Download: ml-25m.zip (~265 MB)"
echo "  3. Place it in: ${DATA_DIR}/"
echo ""
echo "Alternative - Download automatically:"
echo ""
echo "  # From your host machine (not in Docker):"
echo "  cd data"
echo "  curl -O https://files.grouplens.org/datasets/movielens/ml-25m.zip"
echo "  unzip ml-25m.zip"
echo ""
echo "Or let the script download it for you (requires curl):"
read -p "Download dataset now? (y/N) " -n 1 -r
echo ""

if [[ $REPLY =~ ^[Yy]$ ]]; then
    echo "Downloading MovieLens 25M dataset (~265 MB)..."
    echo "This may take a few minutes depending on your connection..."

    cd "$DATA_DIR"

    if command -v curl &> /dev/null; then
        curl -L -o ml-25m.zip https://files.grouplens.org/datasets/movielens/ml-25m.zip
    elif command -v wget &> /dev/null; then
        wget -O ml-25m.zip https://files.grouplens.org/datasets/movielens/ml-25m.zip
    else
        echo "✗ Neither curl nor wget found. Cannot download automatically."
        exit 1
    fi

    if [ -f "$ZIP_FILE" ]; then
        echo "✓ Download complete. Extracting..."
        unzip -q ml-25m.zip

        if [ -f "$RATINGS_FILE" ]; then
            echo "✓ Dataset successfully installed!"
            echo "✓ Location: $MOVIELENS_DIR"
            echo ""
            echo "Dataset files:"
            ls -lh "$MOVIELENS_DIR"/*.csv
            exit 0
        else
            echo "✗ Extraction failed"
            exit 1
        fi
    else
        echo "✗ Download failed"
        exit 1
    fi
else
    echo ""
    echo "Skipping automatic download."
    echo "Please download the dataset manually and restart the application."
    exit 1
fi
