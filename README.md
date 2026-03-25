# Data Pipeline Assignment

## Architecture
Flask → FastAPI → PostgreSQL

## Services

### 1. Mock Server (Flask)
- Serves customer data from JSON
- Supports pagination

### 2. Pipeline Service (FastAPI)
- Fetches data from Flask
- Performs bulk upsert into PostgreSQL
- Provides query APIs

### 3. PostgreSQL
- Stores customer data

## How to Run

```bash
docker compose up --build