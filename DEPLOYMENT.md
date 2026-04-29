# 🚀 Deployment Guide

Complete guide for deploying Traffic & Accident Prediction System to production.

## Table of Contents
- [Local Development](#local-development)
- [Docker Deployment](#docker-deployment)
- [Heroku Deployment](#heroku-deployment)
- [AWS Deployment](#aws-deployment)
- [Google Cloud Deployment](#google-cloud-deployment)
- [Performance Optimization](#performance-optimization)
- [Monitoring & Logging](#monitoring--logging)

## Local Development

### Prerequisites
- Python 3.11+
- pip/conda
- Git

### Setup

```bash
# Clone repository
git clone https://github.com/yourusername/traffic-prediction-system.git
cd traffic-prediction-system

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create directories
mkdir -p data models logs

# Run training pipeline
python main.py
```

### Running Services

**Terminal 1 - Backend:**
```bash
python backend.py
# Runs on http://localhost:8000
# API Docs: http://localhost:8000/docs
```

**Terminal 2 - Frontend:**
```bash
streamlit run frontend.py
# Runs on http://localhost:8501
```

## Docker Deployment

### Build & Run

```bash
# Build image
docker build -t traffic-prediction:latest .

# Run backend
docker run -p 8000:8000 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  traffic-prediction:latest python backend.py

# Run frontend (in another terminal)
docker run -p 8501:8501 \
  -v $(pwd)/data:/app/data \
  -v $(pwd)/models:/app/models \
  traffic-prediction:latest streamlit run frontend.py
```

### Docker Compose

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

## Heroku Deployment

### Prerequisites
- Heroku CLI installed
- Heroku account

### Steps

1. **Create Heroku app:**
```bash
heroku create your-traffic-app
```

2. **Add buildpacks:**
```bash
heroku buildpacks:add heroku/python
```

3. **Set environment variables:**
```bash
heroku config:set PYTHONUNBUFFERED=1
heroku config:set DEBUG=False
```

4. **Deploy:**
```bash
git push heroku main
```

5. **Scale dynos:**
```bash
heroku ps:scale web=1 worker=1
```

6. **View logs:**
```bash
heroku logs --tail
```

### Procfile
Already included in repository:
```
web: gunicorn -w 4 -b 0.0.0.0:$PORT backend:app
worker: streamlit run frontend.py --server.port=$PORT --server.address=0.0.0.0
```

## AWS Deployment

### Using EC2

1. **Create EC2 instance:**
```bash
# Ubuntu 22.04 LTS t3.medium (recommended)
```

2. **SSH into instance:**
```bash
ssh -i your-key.pem ubuntu@your-instance-ip
```

3. **Install dependencies:**
```bash
sudo apt-get update
sudo apt-get install -y python3.11 python3.11-venv git docker.io

# Add user to docker group
sudo usermod -aG docker ubuntu
```

4. **Clone repository:**
```bash
git clone https://github.com/yourusername/traffic-prediction-system.git
cd traffic-prediction-system
```

5. **Run with Docker Compose:**
```bash
docker-compose up -d
```

### Using ECS/Fargate

1. **Create ECR repository:**
```bash
aws ecr create-repository --repository-name traffic-prediction --region us-east-1
```

2. **Build and push image:**
```bash
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com

docker build -t traffic-prediction:latest .
docker tag traffic-prediction:latest YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/traffic-prediction:latest
docker push YOUR_ACCOUNT_ID.dkr.ecr.us-east-1.amazonaws.com/traffic-prediction:latest
```

3. **Create ECS task definition and service** (via AWS Console or CLI)

### Using Lambda + API Gateway

For serverless predictions:

```python
# lambda_handler.py
from model_training import TrafficAccidentModel
import json

model = TrafficAccidentModel()
# Load model...

def lambda_handler(event, context):
    body = json.loads(event['body'])
    prediction = model.make_prediction(body)
    
    return {
        'statusCode': 200,
        'body': json.dumps(prediction)
    }
```

## Google Cloud Deployment

### Using Cloud Run

1. **Install gcloud CLI:**
```bash
curl https://sdk.cloud.google.com | bash
```

2. **Authenticate:**
```bash
gcloud auth login
gcloud config set project YOUR_PROJECT_ID
```

3. **Deploy backend:**
```bash
gcloud run deploy traffic-prediction-api \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 1Gi \
  --timeout 3600
```

4. **Deploy frontend:**
```bash
gcloud run deploy traffic-prediction-ui \
  --source . \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --memory 2Gi \
  --timeout 3600 \
  --set-env-vars BACKEND_URL=<backend-cloud-run-url>
```

### Using Compute Engine + Load Balancer

For higher traffic and persistent storage:

```bash
# Create VM instance
gcloud compute instances create traffic-prediction \
  --machine-type n1-standard-2 \
  --image-family ubuntu-2204-lts \
  --image-project ubuntu-os-cloud

# SSH and install Docker, etc.
# Run docker-compose up
```

## Performance Optimization

### Model Optimization

```python
# Use ONNX for faster inference
import onnx
import onnxruntime

# Convert model to ONNX
# Use for ~50% faster predictions
```

### Caching

```python
# Cache predictions for repeated locations
from functools import lru_cache
import redis

cache = redis.Redis(host='localhost', port=6379)

@cache.memoize(timeout=300)
def get_prediction(location_hash):
    # Return cached prediction
    pass
```

### Batch Processing

```python
# Process predictions asynchronously
from celery import Celery

celery_app = Celery('tasks')

@celery_app.task
def batch_predict(predictions_data):
    # Process batch predictions
    pass
```

### Database Optimization

```python
# Use PostgreSQL for large-scale deployment
# Create indexes on frequently queried columns
CREATE INDEX idx_location ON predictions(latitude, longitude);
CREATE INDEX idx_timestamp ON predictions(timestamp);
CREATE INDEX idx_risk_level ON predictions(risk_level);
```

## Monitoring & Logging

### Application Monitoring

```python
# Add to backend.py
from prometheus_client import Counter, Histogram, generate_latest
import time

prediction_count = Counter('predictions_total', 'Total predictions')
prediction_time = Histogram('prediction_seconds', 'Prediction time')

@app.get("/metrics")
def metrics():
    return generate_latest()
```

### Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/app.log'),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger(__name__)
```

### Health Checks

```bash
# Monitor endpoint
curl http://localhost:8000/health

# Response
{
  "status": "healthy",
  "version": "1.0.0",
  "models_loaded": true,
  "timestamp": "2024-01-15T10:30:00Z"
}
```

### Error Tracking

```python
# Sentry integration
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn="https://your-sentry-url",
    integrations=[FastApiIntegration()]
)
```

## Environment Variables

Create `.env` for production:

```bash
# Backend
API_PORT=8000
DEBUG=False
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql://user:pass@localhost/traffic_db

# APIs
OPENWEATHER_API_KEY=your_key
GOOGLE_MAPS_API_KEY=your_key

# Monitoring
SENTRY_DSN=your_sentry_dsn
DATADOG_API_KEY=your_key
```

## SSL/TLS Certificate

```bash
# Using Let's Encrypt with Certbot
sudo apt-get install certbot python3-certbot-nginx

sudo certbot certonly --standalone -d yourdomain.com

# Nginx configuration
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /etc/letsencrypt/live/yourdomain.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/yourdomain.com/privkey.pem;
    
    location / {
        proxy_pass http://localhost:8000;
    }
}
```

## Backup & Recovery

```bash
# Backup models and data
tar -czf backup_$(date +%Y%m%d).tar.gz models/ data/

# Backup database
pg_dump traffic_db > backup.sql

# Restore
psql traffic_db < backup.sql
```

## Scaling Strategies

### Horizontal Scaling (Multiple Instances)

```yaml
# docker-compose with replicas
services:
  backend:
    deploy:
      replicas: 3
```

### Load Balancing

```nginx
upstream backend {
    server backend1:8000;
    server backend2:8000;
    server backend3:8000;
}

server {
    location / {
        proxy_pass http://backend;
    }
}
```

### Database Connection Pooling

```python
# Use PgBouncer for PostgreSQL
# Connection pooling reduces database overhead
```

## Cost Optimization

1. **Use spot instances** (AWS/GCP) - 70% cheaper
2. **Auto-scaling** - Scale down during off-peak
3. **CDN caching** - Cloudflare/CloudFront for static assets
4. **Batch processing** - Process predictions in batches
5. **Model quantization** - Reduce model size

## Troubleshooting

### Backend won't start
```bash
# Check port availability
lsof -i :8000

# Check logs
docker-compose logs backend
```

### High memory usage
```bash
# Profile memory
python -m memory_profiler backend.py

# Use model pruning/quantization
```

### Slow predictions
```bash
# Enable caching
# Use model optimization
# Check database query performance
```

---

**Questions?** Open an issue on GitHub or contact support.
