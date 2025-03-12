# Cancer Genomics API Backend

Backend implementation for the Cancer Genomics API using FastAPI.

## Overview

This repository contains:

1. OpenAPI specification for the Cancer Genomics API
2. FastAPI implementation of the API
3. Utility scripts for development and deployment

## Directory Structure

- `/openapi` - OpenAPI specification files
- `/fastapi_server` - Generated FastAPI server code
- `/cancer-genomics-api.md` - Documentation about the system

## Getting Started

### Prerequisites

- Python 3.7+
- Node.js (for OpenAPI tooling)

### Installation

1. Clone the repository:
   ```bash
   git clone https://gitlab.pgc.up.edu.ph/cancer-genomics/backend.git
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install -r fastapi_server/requirements.txt
   ```

3. Run the server:
   ```bash
   cd fastapi_server
   PYTHONPATH=src uvicorn cancer_genomics_api.main:app --host 0.0.0.0 --port 8080
   ```

4. Access the API documentation at: http://localhost:8080/docs

## Development

### Regenerating API Code

If you update the OpenAPI specification, you can regenerate the API code:

```bash
./generate_fastapi.sh
```

### Implementing API Endpoints

See `fastapi_implementation_guide.md` for details on implementing the API endpoints.

## License

Copyright (c) Philippine Genome Center 