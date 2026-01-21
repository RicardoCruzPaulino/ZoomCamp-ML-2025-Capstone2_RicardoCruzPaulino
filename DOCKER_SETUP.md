# Docker Setup for Forex Prediction Service

## Overview

The project includes a production-ready Docker image for the FastAPI prediction service with:
- Multi-stage build for optimal image size (2.58GB)
- Non-root user execution for security
- Health check monitoring
- All dependencies pre-installed

## Files

- **Dockerfile**: Multi-stage build configuration
- **.dockerignore**: Excludes unnecessary files from image context

## Building the Docker Image

```bash
docker build -t forex-predictor:latest .
```

Or with specific version tags:

```bash
docker build -t forex-predictor:latest -t forex-predictor:1.0.0 .
```

## Running a Container

### Basic Execution
```bash
docker run -p 8000:8000 forex-predictor:latest
```

### Detached Mode (Background)
```bash
docker run -d --name forex-service -p 8000:8000 forex-predictor:latest
```

### With Volume Mounting (for model persistence)
```bash
docker run -d \
  --name forex-service \
  -p 8000:8000 \
  -v $(pwd)/models:/app/models \
  forex-predictor:latest
```

### With Environment Variables
```bash
docker run -d \
  --name forex-service \
  -p 8000:8000 \
  -e LOG_LEVEL=info \
  forex-predictor:latest
```

## Testing the Container

### Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
    "status": "healthy",
    "model_loaded": true
}
```

### Single Prediction
```bash
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"data": [[0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75]]}'
```

### Batch Prediction
```bash
curl -X POST http://localhost:8000/batch-predict \
  -H "Content-Type: application/json" \
  -d '{
    "data": [
      [0.5, 1.2, 0.8, 0.3, 0.05, 0.2, 1.5, 0.4, 0.75],
      [0.4, 1.1, 0.7, 0.25, 0.04, 0.15, 1.4, 0.35, 0.70]
    ]
  }'
```

### API Documentation
Open in browser: `http://localhost:8000/docs` (Swagger UI)

## Container Management

### View Running Containers
```bash
docker ps
```

### View Logs
```bash
docker logs forex-service
```

### Follow Logs (Real-time)
```bash
docker logs -f forex-service
```

### Stop Container
```bash
docker stop forex-service
```

### Remove Container
```bash
docker rm forex-service
```

### Remove Image
```bash
docker rmi forex-predictor:latest
```

## Docker Compose

Create a `docker-compose.yml` file for easier management:

```yaml
version: '3.8'

services:
  forex-predictor:
    image: forex-predictor:latest
    container_name: forex-service
    ports:
      - "8000:8000"
    environment:
      - PYTHONUNBUFFERED=1
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/health"]
      interval: 30s
      timeout: 10s
      retries: 3
      start_period: 5s
```

### Using Docker Compose

```bash
# Start service
docker-compose up -d

# Stop service
docker-compose down

# View logs
docker-compose logs -f
```

## Image Details

- **Base Image**: python:3.12-slim
- **Python Version**: 3.12
- **Default Port**: 8000
- **User**: appuser (non-root, UID 1000)
- **Virtual Environment**: /opt/venv

## Health Check

The container includes a health check that:
- Runs every 30 seconds
- Has a 10-second timeout
- Requires 3 consecutive failures to mark unhealthy
- Starts checking after 5 seconds

Status can be viewed with:
```bash
docker ps --format "table {{.Names}}\t{{.Status}}"
```

## Production Deployment

For production deployment:

1. **Push to Registry**
```bash
docker tag forex-predictor:latest your-registry/forex-predictor:1.0.0
docker push your-registry/forex-predictor:1.0.0
```

2. **Use Docker Compose** or Kubernetes manifests
3. **Configure Volumes** for persistent storage
4. **Set up Logging** (e.g., with ELK stack)
5. **Monitor** using Docker/Kubernetes dashboards

## Troubleshooting

### Container Won't Start
```bash
docker logs forex-service
```

### Port Already in Use
```bash
docker run -p 8001:8000 forex-predictor:latest
```

### Permission Issues
Ensure the container user (appuser) has proper permissions to model files.

### High Memory Usage
The TensorFlow model is memory-intensive. Allocate sufficient memory:
```bash
docker run --memory="4g" -p 8000:8000 forex-predictor:latest
```

## Test Results

✅ All tests passed successfully:
- Root endpoint: ✓ Returns API information
- Health check: ✓ Reports healthy status with model loaded
- Single prediction: ✓ Returns accurate volatility prediction
- Batch prediction: ✓ Handles multiple samples efficiently
