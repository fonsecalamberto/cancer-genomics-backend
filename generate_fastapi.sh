#!/bin/bash

# Generate FastAPI code from OpenAPI specification
# Usage: ./generate_fastapi.sh [output_dir]

set -e  # Exit on error

# Default output directory
OUTPUT_DIR=${1:-"fastapi_server"}

echo "=== Cancer Genomics API FastAPI Generator ==="
echo

# Step 1: Bundle the OpenAPI specification
echo "Step 1: Bundling OpenAPI specification..."
if ! command -v redocly &> /dev/null; then
    echo "Redocly CLI not found. Installing..."
    npm install -g @redocly/cli
fi
redocly bundle openapi/openapi.yaml -o bundle.yaml
echo "✓ Bundle created: bundle.yaml"
echo

# Step 2: Generate FastAPI code
echo "Step 2: Generating FastAPI code..."
if ! command -v openapi-generator-cli &> /dev/null; then
    echo "OpenAPI Generator not found. Installing..."
    npm install -g @openapitools/openapi-generator-cli
fi
openapi-generator-cli generate \
    -i bundle.yaml \
    -g python-fastapi \
    -o $OUTPUT_DIR \
    --additional-properties=packageName=cancer_genomics_api
echo "✓ FastAPI code generated in $OUTPUT_DIR"
echo

# Step 3: Create implementation directories if they don't exist
echo "Step 3: Setting up implementation directory..."
mkdir -p $OUTPUT_DIR/src/openapi_server/impl
touch $OUTPUT_DIR/src/openapi_server/impl/__init__.py
echo "✓ Implementation directory created"
echo

# Step 4: Print usage instructions
echo "=== Setup Complete ==="
echo
echo "To run the server:"
echo "cd $OUTPUT_DIR"
echo "pip install -r requirements.txt"
echo "PYTHONPATH=src uvicorn cancer_genomics_api.main:app --host 0.0.0.0 --port 8080"
echo
echo "Then visit: http://localhost:8080/docs"
echo
echo "Remember to implement the API endpoints in $OUTPUT_DIR/src/openapi_server/impl/"
echo "See fastapi_implementation_guide.md for detailed instructions." 