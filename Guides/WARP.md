# WARP.md

This file provides guidance to WARP (warp.dev) when working with code in this repository.

## Project Overview

AI Intervals Coach is a Python-based system that integrates with Intervals.icu to provide AI-powered training guidance for endurance athletes. The project analyzes training data to deliver personalized coaching recommendations, performance insights, and automated feedback.

## Development Commands

### Environment Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Install in development mode with dev dependencies
pip install -e ".[dev]"

# Install with AI features
pip install -e ".[ai]"

# Copy environment template and configure
cp .env.template .env
# Edit .env with your Intervals.icu credentials
```

### Testing
```bash
# Run all tests
pytest

# Run tests with coverage
pytest --cov=src/ai_intervals_coach

# Run specific test file
pytest tests/test_specific_module.py

# Run tests in verbose mode
pytest -v
```

### Code Quality
```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/

# Run all quality checks
black src/ tests/ && flake8 src/ tests/ && mypy src/
```

### Running the Application
```bash
# Run CLI command (once implemented)
ai-coach

# Run with Python module
python -m ai_intervals_coach

# Run with development settings
DEBUG=True python -m ai_intervals_coach
```

## Architecture Overview

### Core Components
- **API Layer** (`src/api/`): Intervals.icu API integration and data fetching
- **AI Engine** (`src/ai/`): Machine learning models and AI coaching logic
- **Analysis Module** (`src/analysis/`): Data processing and performance metrics calculation
- **Utilities** (`src/utils/`): Shared helper functions and common utilities

### Configuration System
- Primary config in `config/config.yaml` with application settings, API configurations, and coaching parameters
- Environment variables via `.env` file for sensitive credentials
- Supports different AI models (OpenAI, Anthropic) through optional dependencies

### Data Flow
1. **Data Ingestion**: Fetch training data from Intervals.icu API
2. **Analysis**: Process metrics (power, heart rate, cadence, speed, training stress)
3. **AI Processing**: Generate coaching recommendations based on patterns
4. **Output**: Deliver personalized feedback and training suggestions

### Key Configuration Areas
- **Intervals API**: Rate limiting (60 requests/minute), configurable lookback period (90 days default)
- **AI Settings**: Model selection, token limits, temperature control
- **Analysis Parameters**: Minimum activity requirements, metric selection
- **Coaching Logic**: Feedback frequency, recommendation types (training load, recovery, performance trends, goal progress)

## Environment Variables

Required for Intervals.icu integration:
- `INTERVALS_API_KEY`: Your Intervals.icu API key
- `INTERVALS_ATHLETE_ID`: Your athlete ID from Intervals.icu

Optional for AI features:
- `OPENAI_API_KEY`: For OpenAI integration
- `ANTHROPIC_API_KEY`: For Claude/Anthropic integration

## Development Notes

### Project Structure Expectations
The README indicates a planned structure with dedicated modules for API, AI, analysis, and utilities. When implementing new features:
- Follow the module organization outlined in the README
- Maintain separation between data fetching, analysis, and AI logic
- Use the centralized configuration system for all settings

### API Integration Patterns
- Respect rate limits (60 requests/minute with burst limit of 10)
- Implement proper error handling for API failures
- Cache frequently accessed data when appropriate
- Use the configured base URL and API version from config

### AI Model Integration
- Support multiple AI providers (OpenAI, Anthropic) through optional dependencies
- Configure models through the central config system
- Implement fallback strategies for AI service failures
- Respect token limits and temperature settings

### Data Analysis Approach
- Focus on key metrics: power, heart rate, cadence, speed, training stress
- Use configurable lookback periods for analysis
- Require minimum activity counts before generating insights
- Generate weekly feedback by default (configurable)

## Package Management

This project uses setuptools with:
- Source code in `src/ai_intervals_coach/`
- Console script entry point: `ai-coach`
- Optional dependency groups for development and AI features
- Support for Python 3.8+
