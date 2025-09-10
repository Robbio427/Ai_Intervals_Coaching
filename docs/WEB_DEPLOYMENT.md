# AI Intervals Coach - Web Interface Deployment Guide

## Overview

The AI Intervals Coach now includes a modern web interface built with FastAPI that makes your training analysis accessible from any browser. This guide covers local development setup, Docker deployment, and cloud deployment options.

## Features

- 🎯 **Interactive Fitness Analysis**: Comprehensive training load analysis with CTL, ATL, and TSB metrics
- 📊 **Visual Charts**: Interactive charts showing fitness trends and power zone distribution
- 🏔️ **Climbing Analysis**: Power-to-weight ratios and climbing grade assessment
- 🏃‍♂️ **Endurance Assessment**: Long-distance capability analysis
- 🎯 **AI Recommendations**: Personalized training recommendations based on your data
- 📋 **Comprehensive Reports**: Detailed reports for gravel race preparation

## Quick Start

### Prerequisites

1. **Intervals.icu Account**: You need an active Intervals.icu account with training data
2. **API Credentials**: Get your API key and athlete ID from Intervals.icu settings
3. **Python 3.8+** or **Docker**

### Environment Setup

1. **Clone and navigate to the project**:
```bash
cd /Users/robertannen/ai-intervals-coach
```

2. **Create a `.env` file** with your Intervals.icu credentials:
```bash
echo "INTERVALS_API_KEY=your_api_key_here" > .env
echo "INTERVALS_ATHLETE_ID=your_athlete_id_here" >> .env
```

## Deployment Options

### Option 1: Local Development Setup

1. **Install dependencies**:
```bash
pip install -e .[web]
```

2. **Run the web server**:
```bash
# Using the CLI command
ai-coach-web

# Or directly with Python
python -m uvicorn ai_intervals_coach.web.app:app --host 0.0.0.0 --port 8000 --reload
```

3. **Access the interface**:
   - Open your browser to `http://localhost:8000`
   - Click "Analyze Fitness" to start

### Option 2: Docker (Recommended)

1. **Build and run with Docker Compose**:
```bash
docker-compose up --build
```

2. **Access the interface**:
   - Open your browser to `http://localhost:8000`

3. **For production with Nginx**:
```bash
docker-compose --profile production up --build
```
   - Access via `http://localhost` (port 80)

### Option 3: Docker Manual

1. **Build the image**:
```bash
docker build -t ai-intervals-coach .
```

2. **Run the container**:
```bash
docker run -d \
  --name ai-intervals-coach \
  -p 8000:8000 \
  -e INTERVALS_API_KEY=your_api_key_here \
  -e INTERVALS_ATHLETE_ID=your_athlete_id_here \
  ai-intervals-coach
```

## Cloud Deployment

### Heroku

1. **Install Heroku CLI** and login:
```bash
heroku login
```

2. **Create a new app**:
```bash
heroku create your-app-name
```

3. **Set environment variables**:
```bash
heroku config:set INTERVALS_API_KEY=your_api_key_here
heroku config:set INTERVALS_ATHLETE_ID=your_athlete_id_here
```

4. **Deploy**:
```bash
git add .
git commit -m "Add web interface"
git push heroku main
```

5. **Open your app**:
```bash
heroku open
```

### AWS ECS/Fargate

1. **Build and push to ECR**:
```bash
# Create ECR repository
aws ecr create-repository --repository-name ai-intervals-coach

# Get login token
aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <account-id>.dkr.ecr.us-east-1.amazonaws.com

# Build and tag
docker build -t ai-intervals-coach .
docker tag ai-intervals-coach:latest <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-intervals-coach:latest

# Push
docker push <account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-intervals-coach:latest
```

2. **Create ECS task definition** (example):
```json
{
  "family": "ai-intervals-coach",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "256",
  "memory": "512",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "ai-intervals-coach",
      "image": "<account-id>.dkr.ecr.us-east-1.amazonaws.com/ai-intervals-coach:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "INTERVALS_API_KEY",
          "value": "your_api_key_here"
        },
        {
          "name": "INTERVALS_ATHLETE_ID",
          "value": "your_athlete_id_here"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/ai-intervals-coach",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

### Google Cloud Run

1. **Build and push to Container Registry**:
```bash
# Configure Docker to use gcloud
gcloud auth configure-docker

# Build and tag
docker build -t gcr.io/your-project/ai-intervals-coach .

# Push
docker push gcr.io/your-project/ai-intervals-coach
```

2. **Deploy to Cloud Run**:
```bash
gcloud run deploy ai-intervals-coach \
  --image gcr.io/your-project/ai-intervals-coach \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --set-env-vars INTERVALS_API_KEY=your_api_key_here,INTERVALS_ATHLETE_ID=your_athlete_id_here
```

### Digital Ocean App Platform

1. **Create `app.yaml`**:
```yaml
name: ai-intervals-coach
services:
- name: web
  source_dir: /
  github:
    repo: your-username/ai-intervals-coach
    branch: main
  run_command: python -m uvicorn ai_intervals_coach.web.app:app --host 0.0.0.0 --port 8080
  environment_slug: python
  instance_count: 1
  instance_size_slug: basic-xxs
  envs:
  - key: INTERVALS_API_KEY
    value: your_api_key_here
    type: SECRET
  - key: INTERVALS_ATHLETE_ID
    value: your_athlete_id_here
    type: SECRET
  http_port: 8080
```

2. **Deploy**:
```bash
doctl apps create app.yaml
```

## API Endpoints

The web interface exposes several REST API endpoints:

- **GET /** - Main web interface
- **GET /api/health** - Health check
- **POST /api/analyze** - Analyze fitness data
- **GET /api/charts** - Generate fitness charts
- **GET /api/report** - Generate comprehensive report

### Example API Usage

```bash
# Health check
curl http://localhost:8000/api/health

# Analyze fitness (last 90 days)
curl -X POST http://localhost:8000/api/analyze \
  -H "Content-Type: application/json" \
  -d '{"days_back": 90}'

# Generate charts
curl http://localhost:8000/api/charts
```

## Configuration

### Environment Variables

- `INTERVALS_API_KEY` (required) - Your Intervals.icu API key
- `INTERVALS_ATHLETE_ID` (required) - Your athlete ID from Intervals.icu
- `INTERVALS_BASE_URL` - API base URL (default: https://intervals.icu/api/v1)

### Configuration File

Edit `config/config.yaml` to customize:

```yaml
web:
  host: "0.0.0.0"
  port: 8000
  debug: false
  cors_origins:
    - "*"

intervals:
  api_version: v1
  base_url: https://intervals.icu/api/v1
  rate_limit:
    requests_per_minute: 60

analysis:
  lookback_days: 90
  min_activities: 10
```

## Troubleshooting

### Common Issues

1. **"INTERVALS_API_KEY environment variable is required"**
   - Ensure your `.env` file is in the project root
   - Check that the API key is correct and not expired

2. **"No training data found"**
   - Verify your athlete ID is correct
   - Ensure you have activities in Intervals.icu
   - Check that your API key has the correct permissions

3. **Charts not displaying**
   - This is usually a temporary issue with matplotlib
   - Refresh the page and try again

4. **Port already in use**
   - Change the port in docker-compose.yml or when running locally
   - Kill any existing processes on port 8000

### Logs and Debugging

**Docker logs**:
```bash
docker-compose logs -f ai-intervals-coach
```

**Local debugging**:
```bash
# Run with debug mode
python -m uvicorn ai_intervals_coach.web.app:app --host 0.0.0.0 --port 8000 --reload --log-level debug
```

## Security Considerations

### For Production Deployment

1. **Environment Variables**: Never commit API keys to version control
2. **CORS**: Restrict CORS origins in production
3. **HTTPS**: Use HTTPS in production (configure reverse proxy)
4. **Rate Limiting**: The app includes built-in rate limiting for Intervals.icu API
5. **Secrets Management**: Use proper secrets management (AWS Secrets Manager, Azure Key Vault, etc.)

### Example Production Setup

```yaml
# docker-compose.prod.yml
version: '3.8'
services:
  ai-intervals-coach:
    build: .
    environment:
      - INTERVALS_API_KEY=${INTERVALS_API_KEY}
      - INTERVALS_ATHLETE_ID=${INTERVALS_ATHLETE_ID}
    restart: unless-stopped
    
  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
      - "80:80"
    volumes:
      - ./nginx.prod.conf:/etc/nginx/conf.d/default.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - ai-intervals-coach
```

## Performance Optimization

1. **Caching**: Results are cached in memory during a session
2. **Rate Limiting**: Built-in rate limiting respects Intervals.icu API limits
3. **Container Resources**: Adjust Docker memory/CPU limits for your needs
4. **Load Balancing**: Use multiple container instances behind a load balancer for high traffic

## Next Steps

- Set up monitoring and alerting
- Add user authentication for multi-user deployments
- Integrate with additional data sources
- Add more AI-powered insights
- Create mobile-responsive design improvements

## Support

For issues or questions:
1. Check the logs for error details
2. Verify your Intervals.icu credentials and permissions
3. Ensure you have recent training data in Intervals.icu
4. Check GitHub issues for similar problems
