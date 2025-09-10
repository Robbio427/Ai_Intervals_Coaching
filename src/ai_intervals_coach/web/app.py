"""
FastAPI web application for AI Intervals Coach.
"""
import io
import base64
from typing import Dict, List, Optional
from datetime import datetime
import matplotlib
matplotlib.use('Agg')  # Use non-interactive backend
import matplotlib.pyplot as plt

from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
try:
    from pydantic import BaseModel
except ImportError:
    from pydantic.main import BaseModel

from ..config import Config
from ..athlete_analyzer import AthleteAnalyzer, FitnessAssessment
from ..intervals_client import IntervalsClient

# Pydantic models for API responses
class AnalysisRequest(BaseModel):
    days_back: int = 90

class FitnessAssessmentResponse(BaseModel):
    current_ctl: Optional[float]
    current_atl: Optional[float] 
    current_tsb: Optional[float]
    ctl_trend: str
    form_status: str
    readiness_level: str
    climbing_grade: str
    endurance_grade: str
    power_zone_distribution: Dict[str, float]
    training_recommendations: List[str]
    timestamp: str

class ChartResponse(BaseModel):
    chart_data: str  # Base64 encoded image
    chart_type: str

class HealthResponse(BaseModel):
    status: str
    timestamp: str
    version: str

# Global variable to store analyzer instance
analyzer_instance: Optional[AthleteAnalyzer] = None

def create_app() -> FastAPI:
    """Create and configure the FastAPI application."""
    app = FastAPI(
        title="AI Intervals Coach",
        description="An AI-powered coaching system that integrates with Intervals.icu",
        version="0.1.0"
    )
    
    # Configure CORS
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],  # In production, specify your domains
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    # Mount static files for frontend
    try:
        app.mount("/static", StaticFiles(directory="src/ai_intervals_coach/web/static"), name="static")
    except RuntimeError:
        # Directory might not exist yet, we'll create it later
        pass
    
    @app.get("/", response_class=HTMLResponse)
    async def read_root():
        """Serve the main web interface."""
        return """
        <!DOCTYPE html>
        <html>
        <head>
            <title>AI Intervals Coach</title>
            <style>
                body { font-family: Arial, sans-serif; max-width: 1200px; margin: 0 auto; padding: 20px; }
                .header { text-align: center; margin-bottom: 30px; }
                .section { margin: 20px 0; padding: 20px; border: 1px solid #ddd; border-radius: 8px; }
                .metrics-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(250px, 1fr)); gap: 15px; }
                .metric-box { padding: 15px; background: #f5f5f5; border-radius: 5px; }
                .recommendations { background: #e8f5e8; }
                .button { background: #007bff; color: white; padding: 10px 20px; border: none; border-radius: 5px; cursor: pointer; }
                .button:hover { background: #0056b3; }
                .loading { display: none; text-align: center; }
                .error { color: red; }
                .success { color: green; }
                .chart-container { text-align: center; margin: 20px 0; }
                .chart-container img { max-width: 100%; height: auto; }
            </style>
        </head>
        <body>
            <div class="header">
                <h1>🚴‍♂️ AI Intervals Coach</h1>
                <p>Your AI-powered training analysis and coaching system</p>
            </div>
            
            <div class="section">
                <h2>Fitness Analysis</h2>
                <p>Get comprehensive analysis of your training data from Intervals.icu</p>
                <label>Analysis Period: 
                    <select id="days-select">
                        <option value="30">Last 30 days</option>
                        <option value="60">Last 60 days</option>
                        <option value="90" selected>Last 90 days</option>
                        <option value="120">Last 120 days</option>
                    </select>
                </label>
                <button class="button" onclick="analyzeData()">Analyze Fitness</button>
                <div id="loading" class="loading">Loading analysis...</div>
            </div>
            
            <div id="results" style="display: none;">
                <div class="section">
                    <h2>Current Fitness Status</h2>
                    <div class="metrics-grid">
                        <div class="metric-box">
                            <h3>Training Load</h3>
                            <p><strong>CTL (Fitness):</strong> <span id="ctl">-</span></p>
                            <p><strong>ATL (Fatigue):</strong> <span id="atl">-</span></p>
                            <p><strong>TSB (Form):</strong> <span id="tsb">-</span></p>
                        </div>
                        <div class="metric-box">
                            <h3>Form & Readiness</h3>
                            <p><strong>Form Status:</strong> <span id="form-status">-</span></p>
                            <p><strong>Readiness Level:</strong> <span id="readiness">-</span></p>
                            <p><strong>CTL Trend:</strong> <span id="ctl-trend">-</span></p>
                        </div>
                        <div class="metric-box">
                            <h3>Performance Analysis</h3>
                            <p><strong>Climbing Grade:</strong> <span id="climbing-grade">-</span></p>
                            <p><strong>Endurance Grade:</strong> <span id="endurance-grade">-</span></p>
                        </div>
                    </div>
                </div>
                
                <div class="section">
                    <h2>Power Zone Distribution</h2>
                    <div id="power-zones" class="metrics-grid">
                        <!-- Power zone data will be inserted here -->
                    </div>
                </div>
                
                <div class="section recommendations">
                    <h2>🎯 Training Recommendations</h2>
                    <div id="recommendations-list">
                        <!-- Recommendations will be inserted here -->
                    </div>
                </div>
                
                <div class="section">
                    <h2>📊 Charts</h2>
                    <button class="button" onclick="generateCharts()">Generate Charts</button>
                    <div id="charts-container" class="chart-container">
                        <!-- Charts will be inserted here -->
                    </div>
                </div>
                
                <div class="section">
                    <h2>📋 Full Report</h2>
                    <button class="button" onclick="generateReport()">Generate Comprehensive Report</button>
                    <div id="report-container">
                        <!-- Report will be inserted here -->
                    </div>
                </div>
            </div>
            
            <div id="error-message" class="error" style="display: none;"></div>
            
            <script>
                async function analyzeData() {
                    const daysBack = document.getElementById('days-select').value;
                    const loading = document.getElementById('loading');
                    const results = document.getElementById('results');
                    const errorDiv = document.getElementById('error-message');
                    
                    loading.style.display = 'block';
                    results.style.display = 'none';
                    errorDiv.style.display = 'none';
                    
                    try {
                        const response = await fetch('/api/analyze', {
                            method: 'POST',
                            headers: { 'Content-Type': 'application/json' },
                            body: JSON.stringify({ days_back: parseInt(daysBack) })
                        });
                        
                        if (!response.ok) {
                            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
                        }
                        
                        const data = await response.json();
                        displayResults(data);
                        results.style.display = 'block';
                    } catch (error) {
                        errorDiv.textContent = `Error: ${error.message}. Please check your Intervals.icu credentials.`;
                        errorDiv.style.display = 'block';
                    } finally {
                        loading.style.display = 'none';
                    }
                }
                
                function displayResults(data) {
                    document.getElementById('ctl').textContent = data.current_ctl || 'N/A';
                    document.getElementById('atl').textContent = data.current_atl || 'N/A';
                    document.getElementById('tsb').textContent = data.current_tsb || 'N/A';
                    document.getElementById('form-status').textContent = data.form_status;
                    document.getElementById('readiness').textContent = data.readiness_level;
                    document.getElementById('ctl-trend').textContent = data.ctl_trend;
                    document.getElementById('climbing-grade').textContent = data.climbing_grade;
                    document.getElementById('endurance-grade').textContent = data.endurance_grade;
                    
                    // Power zones
                    const powerZonesDiv = document.getElementById('power-zones');
                    powerZonesDiv.innerHTML = '';
                    for (const [zone, percentage] of Object.entries(data.power_zone_distribution)) {
                        const div = document.createElement('div');
                        div.className = 'metric-box';
                        div.innerHTML = `<h4>${zone}</h4><p>${percentage.toFixed(1)}%</p>`;
                        powerZonesDiv.appendChild(div);
                    }
                    
                    // Recommendations
                    const recommendationsDiv = document.getElementById('recommendations-list');
                    recommendationsDiv.innerHTML = '';
                    data.training_recommendations.forEach((rec, index) => {
                        const p = document.createElement('p');
                        p.innerHTML = `<strong>${index + 1}.</strong> ${rec}`;
                        recommendationsDiv.appendChild(p);
                    });
                }
                
                async function generateCharts() {
                    const chartsContainer = document.getElementById('charts-container');
                    chartsContainer.innerHTML = '<p>Generating charts...</p>';
                    
                    try {
                        const response = await fetch('/api/charts');
                        const data = await response.json();
                        
                        chartsContainer.innerHTML = '';
                        data.forEach(chart => {
                            const div = document.createElement('div');
                            div.innerHTML = `
                                <h3>${chart.chart_type.replace('_', ' ').toUpperCase()}</h3>
                                <img src="data:image/png;base64,${chart.chart_data}" alt="${chart.chart_type}">
                            `;
                            chartsContainer.appendChild(div);
                        });
                    } catch (error) {
                        chartsContainer.innerHTML = `<p class="error">Error generating charts: ${error.message}</p>`;
                    }
                }
                
                async function generateReport() {
                    const reportContainer = document.getElementById('report-container');
                    reportContainer.innerHTML = '<p>Generating comprehensive report...</p>';
                    
                    try {
                        const response = await fetch('/api/report');
                        const data = await response.json();
                        
                        reportContainer.innerHTML = `<pre style="white-space: pre-wrap; font-family: inherit;">${data.report}</pre>`;
                    } catch (error) {
                        reportContainer.innerHTML = `<p class="error">Error generating report: ${error.message}</p>`;
                    }
                }
            </script>
        </body>
        </html>
        """
    
    @app.get("/api/health", response_model=HealthResponse)
    async def health_check():
        """Health check endpoint."""
        return HealthResponse(
            status="healthy",
            timestamp=datetime.now().isoformat(),
            version="0.1.0"
        )
    
    @app.post("/api/analyze", response_model=FitnessAssessmentResponse)
    async def analyze_fitness(request: AnalysisRequest):
        """Analyze athlete's fitness data."""
        global analyzer_instance
        
        try:
            # Initialize analyzer if not already done
            if analyzer_instance is None:
                config = Config()
                analyzer_instance = AthleteAnalyzer(config)
            
            # Load data and analyze
            analyzer_instance.load_data(request.days_back)
            assessment = analyzer_instance.analyze_fitness_level()
            
            # Convert to response format - Power zone distribution
            from ..athlete_analyzer import PowerZone
            power_zone_dist = {
                "Zone 1 (Active Recovery)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE1),
                "Zone 2 (Endurance)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE2),
                "Zone 3 (Tempo)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE3),
                "Zone 4 (Threshold)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE4),
                "Zone 5 (VO2 Max)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE5),
                "Zone 6 (Anaerobic)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE6),
                "Zone 7 (Neuromuscular)": assessment.power_zone_distribution.get_zone_percentage(PowerZone.ZONE7),
            }
            
            return FitnessAssessmentResponse(
                current_ctl=assessment.current_ctl,
                current_atl=assessment.current_atl,
                current_tsb=assessment.current_tsb,
                ctl_trend=assessment.ctl_trend,
                form_status=assessment.form_status,
                readiness_level=assessment.readiness_level.value,
                climbing_grade=assessment.climbing_analysis.get_climbing_grade(),
                endurance_grade=assessment.endurance_analysis.endurance_grade,
                power_zone_distribution=power_zone_dist,
                training_recommendations=assessment.training_recommendations,
                timestamp=datetime.now().isoformat()
            )
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Analysis failed: {str(e)}")
    
    @app.get("/api/charts")
    async def generate_charts():
        """Generate fitness charts."""
        global analyzer_instance
        
        if analyzer_instance is None:
            raise HTTPException(status_code=400, detail="No analysis data available. Run analysis first.")
        
        try:
            charts = analyzer_instance.generate_fitness_charts()
            chart_responses = []
            
            for chart_type, plt_obj in charts.items():
                # Convert matplotlib plot to base64 image
                buffer = io.BytesIO()
                plt_obj.savefig(buffer, format='png', dpi=150, bbox_inches='tight')
                buffer.seek(0)
                image_base64 = base64.b64encode(buffer.read()).decode()
                plt_obj.close()  # Close the plot to free memory
                
                chart_responses.append(ChartResponse(
                    chart_data=image_base64,
                    chart_type=chart_type
                ))
            
            return chart_responses
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Chart generation failed: {str(e)}")
    
    @app.get("/api/report")
    async def generate_comprehensive_report():
        """Generate comprehensive fitness report."""
        global analyzer_instance
        
        if analyzer_instance is None:
            raise HTTPException(status_code=400, detail="No analysis data available. Run analysis first.")
        
        try:
            report = analyzer_instance.generate_comprehensive_report()
            return {"report": report}
            
        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Report generation failed: {str(e)}")
    
    return app

# Create the app instance
app = create_app()

def main():
    """Entry point for the web application."""
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

if __name__ == "__main__":
    main()
