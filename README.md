# AI Intervals Coach

An AI-powered coaching system that integrates with Intervals.icu to provide intelligent training guidance and insights based on your cycling/running data.

## Overview

This project combines the power of artificial intelligence with the comprehensive training data from Intervals.icu to deliver personalized coaching recommendations, performance analysis, and training optimization.

🌐 **NEW: Web Interface Available!** - Access your training analysis through a modern web browser interface. No command line required!

## Features

- **Data Integration**: Seamless connection to Intervals.icu API for training data retrieval
- **AI Analysis**: Intelligent analysis of training patterns, performance trends, and recovery metrics
- **Personalized Coaching**: AI-generated training recommendations based on your data
- **Performance Insights**: Advanced metrics and visualizations of your training progress
- **Automated Feedback**: Real-time coaching suggestions based on recent activities

## Project Structure

```
ai-intervals-coach/
├── src/                    # Source code
│   ├── api/               # Intervals.icu API integration
│   ├── ai/                # AI coaching logic and models
│   ├── analysis/          # Data analysis modules
│   └── utils/             # Utility functions
├── tests/                 # Unit and integration tests
├── docs/                  # Documentation
├── config/                # Configuration files
├── data/                  # Sample data and schemas
└── README.md             # This file
```

## Getting Started

### Web Interface (Recommended)

1. Clone this repository
2. Create `.env` file with your Intervals.icu credentials:
   ```bash
   INTERVALS_API_KEY=your_api_key_here
   INTERVALS_ATHLETE_ID=your_athlete_id_here
   ```
3. Run with Docker:
   ```bash
   docker-compose up --build
   ```
4. Open your browser to `http://localhost:8000`

### Command Line Interface

1. Install dependencies: `pip install -e .`
2. Configure your Intervals.icu API credentials (see Configuration below)
3. Run the CLI: `ai-coach`

For detailed deployment instructions, see [docs/WEB_DEPLOYMENT.md](docs/WEB_DEPLOYMENT.md)

## Configuration

Create a `.env` file with your Intervals.icu credentials:
```
INTERVALS_API_KEY=your_api_key_here
INTERVALS_ATHLETE_ID=your_athlete_id
```

## Contributing

Please read the contributing guidelines before submitting pull requests.

## License

[License information to be added]
