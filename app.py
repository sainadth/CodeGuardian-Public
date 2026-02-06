"""
CodeGuardian - FastAPI Web Application
Main entry point for the web interface
"""

from fastapi import FastAPI, HTTPException, BackgroundTasks, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, JSONResponse
from pydantic import BaseModel, HttpUrl
from typing import Optional, List, Dict, Any
import uvicorn
import asyncio
import os
import json
import tempfile
import shutil
from pathlib import Path
from datetime import datetime
import uuid
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

from agents.security_agent import SecurityAgent
from agents.quality_agent import QualityAgent
from agents.performance_agent import PerformanceAgent
from agents.coverage_agent import TestCoverageAgent
from core.context import ProjectContext
from utils.github_utils import GitHubRepoAnalyzer
from utils.report_generator import ReportGenerator
from utils.pdf_generator import generate_pdf_report

# Initialize FastAPI app
app = FastAPI(
    title="CodeGuardian API",
    description="Multi-Agent Code Review & Security Analysis System",
    version="1.0.0"
)

# Add exception handler for debugging
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    print(f"❌ UNHANDLED EXCEPTION: {type(exc).__name__}: {str(exc)}")
    import traceback
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": f"{type(exc).__name__}: {str(exc)}"}
    )

# CORS middleware for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:5173"],  # React dev servers
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for analysis jobs (replace with database in production)
analysis_jobs = {}

# Request/Response Models
class GitHubAnalysisRequest(BaseModel):
    repo_url: HttpUrl
    groq_api_key: Optional[str] = None

class LocalAnalysisRequest(BaseModel):
    groq_api_key: Optional[str] = None

class AnalysisResponse(BaseModel):
    job_id: str
    status: str
    message: str

class JobStatus(BaseModel):
    job_id: str
    status: str
    progress: int
    current_step: str
    results: Optional[Dict[str, Any]] = None
    error: Optional[str] = None

# Helper functions
def get_groq_api_key(provided_key: Optional[str] = None) -> str:
    """Get Groq API key from request or environment"""
    if provided_key:
        return provided_key
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="Groq API key not provided. Set GROQ_API_KEY environment variable or provide in request."
        )
    return api_key

async def run_analysis_task(job_id: str, target_path: str, groq_api_key: str):
    """Background task to run code analysis"""
    try:
        analysis_jobs[job_id]["status"] = "running"
        analysis_jobs[job_id]["current_step"] = "Initializing agents"
        analysis_jobs[job_id]["progress"] = 10
        
        # Initialize agents
        security_agent = SecurityAgent(groq_api_key)
        quality_agent = QualityAgent(groq_api_key)
        performance_agent = PerformanceAgent(groq_api_key)
        coverage_agent = TestCoverageAgent(groq_api_key)
        
        analysis_jobs[job_id]["current_step"] = "Scanning for source files"
        analysis_jobs[job_id]["progress"] = 15
        
        # Get all source files
        from utils.github_utils import GitHubRepoAnalyzer
        analyzer = GitHubRepoAnalyzer()
        source_files = analyzer.get_source_files(target_path)
        
        if not source_files:
            raise Exception("No source files found in repository")
        
        print(f"📊 Found {len(source_files)} files to analyze")
        
        analysis_jobs[job_id]["current_step"] = "Creating project context"
        analysis_jobs[job_id]["progress"] = 20
        
        # Create context
        context = ProjectContext(target_path)
        context_dict = context.to_dict()
        
        # Run agents on each file
        all_issues = []
        total_files = len(source_files)
        
        for idx, file_path in enumerate(source_files):
            file_name = Path(file_path).name
            progress = 20 + int((idx / total_files) * 70)  # 20-90% for file analysis
            
            # Security analysis (all files)
            analysis_jobs[job_id]["current_step"] = f"Security: {file_name} ({idx+1}/{total_files})"
            analysis_jobs[job_id]["progress"] = progress
            try:
                security_results = security_agent.analyze(file_path, context_dict)
                if security_results and 'issues' in security_results:
                    print(f"  ✓ Security: {len(security_results['issues'])} issues in {file_name}")
                    all_issues.extend(security_results['issues'])
            except Exception as e:
                print(f"⚠️  Security analysis failed for {file_name}: {e}")
            
            # Quality analysis (all files)
            analysis_jobs[job_id]["current_step"] = f"Quality: {file_name} ({idx+1}/{total_files})"
            try:
                quality_results = quality_agent.analyze(file_path, context_dict)
                if quality_results and 'issues' in quality_results:
                    print(f"  ✓ Quality: {len(quality_results['issues'])} issues in {file_name}")
                    all_issues.extend(quality_results['issues'])
            except Exception as e:
                print(f"⚠️  Quality analysis failed for {file_name}: {e}")
            
            # Performance analysis (all files)
            analysis_jobs[job_id]["current_step"] = f"Performance: {file_name} ({idx+1}/{total_files})"
            try:
                performance_results = performance_agent.analyze(file_path, context_dict)
                if performance_results and 'issues' in performance_results:
                    print(f"  ✓ Performance: {len(performance_results['issues'])} issues in {file_name}")
                    all_issues.extend(performance_results['issues'])
            except Exception as e:
                print(f"⚠️  Performance analysis failed for {file_name}: {e}")
            
            # Coverage analysis (all files)
            analysis_jobs[job_id]["current_step"] = f"Coverage: {file_name} ({idx+1}/{total_files})"
            try:
                coverage_results = coverage_agent.analyze(file_path, context_dict)
                if coverage_results and 'issues' in coverage_results:
                    print(f"  ✓ Coverage: {len(coverage_results['issues'])} issues in {file_name}")
                    all_issues.extend(coverage_results['issues'])
            except Exception as e:
                print(f"⚠️  Coverage analysis failed for {file_name}: {e}")
        
        print(f"\n📊 Total issues found: {len(all_issues)}")
        
        analysis_jobs[job_id]["current_step"] = "Generating report"
        analysis_jobs[job_id]["progress"] = 95
        
        # Generate report
        report_gen = ReportGenerator(target_path)
        report_gen.add_file_results(target_path, all_issues)
        
        # Save report
        report_path = Path("reports") / f"{job_id}_report.json"
        report_path.parent.mkdir(exist_ok=True)
        report_data = report_gen.generate_json_report(str(report_path))
        
        analysis_jobs[job_id]["status"] = "completed"
        analysis_jobs[job_id]["progress"] = 100
        analysis_jobs[job_id]["current_step"] = "Analysis complete"
        analysis_jobs[job_id]["results"] = {
            "total_issues": len(all_issues),
            "critical": len([i for i in all_issues if i.severity == "CRITICAL"]),
            "high": len([i for i in all_issues if i.severity == "HIGH"]),
            "medium": len([i for i in all_issues if i.severity == "MEDIUM"]),
            "low": len([i for i in all_issues if i.severity == "LOW"]),
            "report_path": str(report_path),
            "issues": [
                {
                    "title": issue.title,
                    "severity": issue.contextual_severity or issue.severity,
                    "category": issue.category,
                    "file": issue.file_path,
                    "line": issue.line_number,
                    "description": issue.description,
                    "recommendation": issue.recommendation,
                    "code_snippet": issue.code_snippet
                }
                for issue in all_issues
            ]
        }
        
    except Exception as e:
        analysis_jobs[job_id]["status"] = "failed"
        analysis_jobs[job_id]["error"] = str(e)
        analysis_jobs[job_id]["progress"] = 0

# API Routes
@app.get("/")
async def root():
    """API health check"""
    return {
        "name": "CodeGuardian API",
        "version": "1.0.0",
        "status": "running"
    }

@app.post("/api/analyze/github", response_model=AnalysisResponse)
async def analyze_github_repo(request: GitHubAnalysisRequest, background_tasks: BackgroundTasks):
    """Analyze a GitHub repository"""
    try:
        print(f"📥 Received analysis request for: {request.repo_url}")
        
        groq_api_key = get_groq_api_key(request.groq_api_key)
        print(f"✅ API key validated")
        
        # Validate GitHub URL
        if not GitHubRepoAnalyzer.is_valid_github_url(str(request.repo_url)):
            raise HTTPException(status_code=400, detail="Invalid GitHub repository URL")
        
        print(f"✅ URL validated")
        
        # Clone repository
        analyzer = GitHubRepoAnalyzer()
        local_path = analyzer.clone_repo(str(request.repo_url))
        
        print(f"✅ Repository cloned to: {local_path}")
        
        # Create job
        job_id = str(uuid.uuid4())
        analysis_jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "current_step": "Repository cloned",
            "created_at": datetime.now().isoformat(),
            "repo_url": str(request.repo_url),
            "target_path": local_path
        }
        
        print(f"✅ Job created with ID: {job_id}")
        print(f"📊 Current jobs in memory: {len(analysis_jobs)}")
        
        # Start background task
        background_tasks.add_task(run_analysis_task, job_id, local_path, groq_api_key)
        
        print(f"✅ Background task started")
        
        return AnalysisResponse(
            job_id=job_id,
            status="queued",
            message=f"Analysis started for {request.repo_url}"
        )
        
    except HTTPException:
        raise
    except Exception as e:
        print(f"❌ Error in analyze_github_repo: {str(e)}")
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/analyze/upload", response_model=AnalysisResponse)
async def analyze_uploaded_files(
    background_tasks: BackgroundTasks,
    files: List[UploadFile] = File(...),
    groq_api_key: Optional[str] = None
):
    """Analyze uploaded files"""
    try:
        api_key = get_groq_api_key(groq_api_key)
        
        # Create temporary directory
        temp_dir = tempfile.mkdtemp(prefix="codeguardian_")
        
        # Save uploaded files
        for file in files:
            file_path = Path(temp_dir) / file.filename
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, "wb") as f:
                content = await file.read()
                f.write(content)
        
        # Create job
        job_id = str(uuid.uuid4())
        analysis_jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "current_step": "Files uploaded",
            "created_at": datetime.now().isoformat(),
            "target_path": temp_dir
        }
        
        # Start background task
        background_tasks.add_task(run_analysis_task, job_id, temp_dir, api_key)
        
        return AnalysisResponse(
            job_id=job_id,
            status="queued",
            message=f"Analysis started for {len(files)} uploaded files"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/jobs/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Get analysis job status"""
    if job_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    return analysis_jobs[job_id]

@app.get("/api/jobs")
async def list_jobs():
    """List all analysis jobs"""
    return {
        "jobs": list(analysis_jobs.values())
    }

@app.get("/api/report/{job_id}")
async def get_report(job_id: str):
    """Get analysis report"""
    if job_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = analysis_jobs[job_id]
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail="Analysis not completed yet")
    
    report_path = Path("reports") / f"{job_id}_report.json"
    if not report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    with open(report_path, "r") as f:
        return json.load(f)

@app.delete("/api/jobs/{job_id}")
async def delete_job(job_id: str):
    """Delete an analysis job"""
    if job_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Delete report if exists
    report_path = Path("reports") / f"{job_id}_report.json"
    if report_path.exists():
        report_path.unlink()
    
    # Delete PDF if exists
    pdf_path = Path("reports") / f"{job_id}_report.pdf"
    if pdf_path.exists():
        pdf_path.unlink()
    
    # Remove from memory
    del analysis_jobs[job_id]
    
    return {"message": "Job deleted successfully"}

@app.get("/api/report/{job_id}/pdf")
async def download_pdf_report(job_id: str):
    """Download PDF report for a completed analysis"""
    if job_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = analysis_jobs[job_id]
    if job["status"] != "completed":
        raise HTTPException(status_code=400, detail="Analysis not completed yet")
    
    # Check if JSON report exists
    json_report_path = Path("reports") / f"{job_id}_report.json"
    if not json_report_path.exists():
        raise HTTPException(status_code=404, detail="Report not found")
    
    # Generate PDF (or use existing)
    pdf_path = Path("reports") / f"{job_id}_report.pdf"
    
    if not pdf_path.exists():
        try:
            print(f"📄 Generating PDF report for job {job_id}...")
            
            # Load JSON report
            with open(json_report_path, "r") as f:
                report_data = json.load(f)
            
            # Generate PDF
            generate_pdf_report(report_data, str(pdf_path))
            
            print(f"✅ PDF report generated: {pdf_path}")
        except Exception as e:
            print(f"❌ PDF generation failed: {e}")
            import traceback
            traceback.print_exc()
            raise HTTPException(status_code=500, detail=f"PDF generation failed: {str(e)}")
    
    # Return PDF file
    return FileResponse(
        path=str(pdf_path),
        media_type="application/pdf",
        filename=f"codeguardian_report_{job_id}.pdf",
        headers={
            "Content-Disposition": f"attachment; filename=codeguardian_report_{job_id}.pdf"
        }
    )

# Serve React frontend in production
if os.path.exists("frontend/dist"):
    app.mount("/", StaticFiles(directory="frontend/dist", html=True), name="frontend")

if __name__ == "__main__":
    print("🚀 Starting CodeGuardian FastAPI Server...")
    print("📚 API Documentation: http://localhost:8000/docs")
    print("🔍 Interactive API: http://localhost:8000/redoc")
    
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
