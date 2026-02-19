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
import time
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
from utils.language_detector import LanguageDetector
from llm.groq_client import GroqClient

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
    allow_origins=["http://localhost:3000", "http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory storage for analysis jobs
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
    workflow: Optional[Dict[str, Any]] = None

# Helper: workflow step builder
def make_workflow_step(step_id, label, icon, status="pending", detail="", issues=0, duration=None):
    return {
        "id": step_id,
        "label": label,
        "icon": icon,
        "status": status,       # pending | running | completed | failed | skipped
        "detail": detail,
        "issues_found": issues,
        "duration": duration,
        "started_at": None,
        "finished_at": None,
    }

def init_workflow(repo_url=""):
    """Initialize the full workflow structure for an analysis job"""
    return {
        "phases": [
            {
                "id": "setup",
                "label": "Setup",
                "steps": [
                    make_workflow_step("clone",      "Clone Repository",   "git-branch"),
                    make_workflow_step("detect",     "Detect Languages",   "search"),
                    make_workflow_step("context",    "Build Context",      "settings"),
                ],
            },
            {
                "id": "analysis",
                "label": "Analysis",
                "steps": [
                    make_workflow_step("security",    "Security Scan",     "shield"),
                    make_workflow_step("quality",     "Quality Check",     "check-circle"),
                    make_workflow_step("performance", "Performance Audit", "zap"),
                    make_workflow_step("coverage",    "Coverage Check",    "layers"),
                ],
            },
            {
                "id": "report",
                "label": "Report",
                "steps": [
                    make_workflow_step("aggregate",  "Aggregate Results",  "bar-chart"),
                    make_workflow_step("generate",   "Generate Report",    "file-text"),
                ],
            },
        ],
        "files_total": 0,
        "files_done": 0,
        "current_file": "",
        "languages": {},
        "repo_url": repo_url,
    }

def _apply_step_update(wf, step_id, kwargs):
    """Apply update to a step within a workflow dict"""
    for phase in wf["phases"]:
        for step in phase["steps"]:
            if step["id"] == step_id:
                if kwargs.get("status") == "running" and step["started_at"] is None:
                    step["started_at"] = time.time()
                if kwargs.get("status") in ("completed", "failed"):
                    step["finished_at"] = time.time()
                    if step["started_at"]:
                        step["duration"] = round(step["finished_at"] - step["started_at"], 1)
                step.update(kwargs)
                return

def update_step(job_id, step_id, **kwargs):
    """Update a single workflow step on a job"""
    wf = analysis_jobs[job_id].get("workflow")
    if not wf:
        return
    _apply_step_update(wf, step_id, kwargs)

def update_wf_step_direct(wf, step_id, **kwargs):
    """Update a step directly on a workflow dict (before it's stored)"""
    _apply_step_update(wf, step_id, kwargs)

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


def run_analysis_task(job_id: str, target_path: str, groq_api_key: str):
    """Background task to run code analysis with granular workflow tracking.
    NOTE: This must be a regular (non-async) function so FastAPI runs it
    in a thread pool instead of on the event loop. The blocking agent.analyze()
    calls would otherwise block the entire event loop, preventing the polling
    endpoint from responding until the analysis finishes."""
    try:
        analysis_jobs[job_id]["status"] = "running"
        analysis_jobs[job_id]["progress"] = 5

        # ── STEP: Clone (already done before this function) ──
        update_step(job_id, "clone", status="completed", detail="Repository cloned")
        analysis_jobs[job_id]["progress"] = 10

        # ── STEP: Detect Languages ──
        update_step(job_id, "detect", status="running", detail="Scanning files…")
        analyzer = GitHubRepoAnalyzer()
        source_files = analyzer.get_source_files(target_path)
        if not source_files:
            raise Exception("No source files found in repository")

        lang_stats = LanguageDetector.get_language_stats(source_files)
        analysis_jobs[job_id]["workflow"]["languages"] = lang_stats
        analysis_jobs[job_id]["workflow"]["files_total"] = len(source_files)

        update_step(job_id, "detect", status="completed",
                    detail=f"{len(source_files)} files · {len(lang_stats)} languages")
        analysis_jobs[job_id]["progress"] = 15

        # ── STEP: Build Context ──
        update_step(job_id, "context", status="running", detail="Analyzing project structure…")
        context = ProjectContext(target_path)
        context_dict = context.to_dict()
        update_step(job_id, "context", status="completed",
                    detail=f"Project type: {context_dict.get('project_type', 'general')}")
        analysis_jobs[job_id]["progress"] = 20

        # ── STEP: Initialize agents ──
        llm_client = None
        try:
            llm_client = GroqClient(api_key=groq_api_key) if groq_api_key else GroqClient()
        except Exception as e:
            print(f"⚠️  LLM unavailable, continuing with static analysis only: {e}")

        security_agent  = SecurityAgent(groq_api_key=groq_api_key, use_llm=llm_client is not None, llm_client=llm_client)
        quality_agent   = QualityAgent(groq_api_key=groq_api_key, llm_client=llm_client, use_llm=llm_client is not None)
        perf_agent      = PerformanceAgent(groq_api_key=groq_api_key, llm_client=llm_client, use_llm=llm_client is not None)
        coverage_agent  = TestCoverageAgent(groq_api_key=groq_api_key, llm_client=llm_client, use_llm=llm_client is not None)

        total_files = len(source_files)
        all_issues = []

        # per-agent accumulators
        security_issues  = []
        quality_issues   = []
        perf_issues      = []
        coverage_issues  = []

        # Partial results so the frontend can show progressive counts
        agent_lists = {
            "security": security_issues,
            "quality": quality_issues,
            "performance": perf_issues,
            "coverage": coverage_issues,
        }

        def _update_partial_results():
            """Push partial results so the frontend agent cards update live."""
            sev_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
            for iss in all_issues:
                s = (iss.severity if hasattr(iss, 'severity') else iss.get("severity", "")).upper()
                if s == "CRITICAL": sev_counts["critical"] += 1
                elif s == "HIGH": sev_counts["high"] += 1
                elif s == "MEDIUM": sev_counts["medium"] += 1
                elif s == "LOW": sev_counts["low"] += 1
            analysis_jobs[job_id]["results"] = {
                "total_issues": len(all_issues),
                "critical": sev_counts["critical"],
                "high": sev_counts["high"],
                "medium": sev_counts["medium"],
                "low": sev_counts["low"],
                "files_analyzed": total_files,
                "languages": lang_stats,
                "by_agent": {k: len(v) for k, v in agent_lists.items()},
                "issues": [],          # full issues come at the end
                "suggestions": [],
            }

        # ── PHASE: Analysis (agent-by-agent, sequential) ──
        # Each agent scans ALL files before the next agent starts.
        # This gives clear per-agent progress in the pipeline UI.

        agents_config = [
            ("security",    "Security Scan",      security_agent,  security_issues),
            ("quality",     "Quality Check",      quality_agent,   quality_issues),
            ("performance", "Performance Audit",  perf_agent,      perf_issues),
            ("coverage",    "Coverage Check",     coverage_agent,  coverage_issues),
        ]

        # Progress: 20% (setup done) → 85% (analysis) = 65% for 4 agents = ~16% each
        agent_progress_share = 65 / len(agents_config)

        for agent_idx, (step_id, step_label, agent, issue_list) in enumerate(agents_config):
            agent_base_progress = 20 + int(agent_idx * agent_progress_share)

            update_step(job_id, step_id, status="running", detail=f"0/{total_files} files")
            analysis_jobs[job_id]["current_step"] = f"Running {step_label}"

            for idx, file_path in enumerate(source_files):
                file_name = Path(file_path).name
                file_progress = agent_base_progress + int(((idx + 1) / total_files) * agent_progress_share)

                analysis_jobs[job_id]["workflow"]["files_done"] = idx + 1
                analysis_jobs[job_id]["workflow"]["current_file"] = file_name
                analysis_jobs[job_id]["progress"] = file_progress
                analysis_jobs[job_id]["current_step"] = f"{step_label}: {file_name} ({idx+1}/{total_files})"

                try:
                    r = agent.analyze(file_path, context_dict)
                    if r and r.get("issues"):
                        issue_list.extend(r["issues"])
                        all_issues.extend(r["issues"])
                        print(f"  ✓ {step_label}: {len(r['issues'])} issues in {file_name}")
                    else:
                        print(f"  ✓ {step_label}: 0 issues in {file_name}")
                    update_step(job_id, step_id,
                                detail=f"{idx+1}/{total_files} files · {len(issue_list)} issues",
                                issues=len(issue_list))
                except Exception as e:
                    print(f"⚠️  {step_label} failed for {file_name}: {e}")

            # Mark this agent as completed
            update_step(job_id, step_id, status="completed",
                        detail=f"{len(issue_list)} issues found",
                        issues=len(issue_list))
            print(f"  ✅ {step_label} complete: {len(issue_list)} issues")

            # Push partial results so frontend agent-cards update live
            _update_partial_results()

            # Reset file counter for next agent (keep final count on last agent)
            if agent_idx < len(agents_config) - 1:
                analysis_jobs[job_id]["workflow"]["files_done"] = 0
                analysis_jobs[job_id]["workflow"]["current_file"] = ""
            else:
                analysis_jobs[job_id]["workflow"]["current_file"] = ""

        print(f"\n📊 Total issues found: {len(all_issues)}")

        # ── STEP: Aggregate ──
        update_step(job_id, "aggregate", status="running", detail="Combining results…")
        analysis_jobs[job_id]["progress"] = 90
        update_step(job_id, "aggregate", status="completed",
                    detail=f"{len(all_issues)} total issues across {total_files} files",
                    issues=len(all_issues))

        # ── STEP: Generate Report ──
        update_step(job_id, "generate", status="running", detail="Building report…")
        analysis_jobs[job_id]["progress"] = 95
        analysis_jobs[job_id]["current_step"] = "Generating report"

        report_gen = ReportGenerator(target_path)
        report_gen.add_file_results(target_path, all_issues)
        report_path = Path("reports") / f"{job_id}_report.json"
        report_path.parent.mkdir(exist_ok=True)
        report_data = report_gen.generate_json_report()
        report_data.setdefault("summary", {})["files_analyzed"] = total_files
        report_data["summary"]["languages"] = lang_stats
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2)

        update_step(job_id, "generate", status="completed", detail="Report saved")

        # ── DONE ──
        analysis_jobs[job_id]["status"] = "completed"
        analysis_jobs[job_id]["progress"] = 100
        analysis_jobs[job_id]["current_step"] = "Analysis complete"
        analysis_jobs[job_id]["workflow"]["current_file"] = ""
        summary = report_data.get("summary", {})
        analysis_jobs[job_id]["results"] = {
            "total_issues": summary.get("total_issues", len(all_issues)),
            "critical": summary.get("critical", 0),
            "high": summary.get("high", 0),
            "medium": summary.get("medium", 0),
            "low": summary.get("low", 0),
            "files_analyzed": total_files,
            "languages": lang_stats,
            "by_agent": summary.get("by_agent", {
                "security": len(security_issues),
                "quality": len(quality_issues),
                "performance": len(perf_issues),
                "coverage": len(coverage_issues),
            }),
            "llm_enhanced_issues": summary.get("llm_enhanced_issues", 0),
            "report_path": str(report_path),
            "issues": report_data.get("issues", []),
            "suggestions": report_data.get("suggestions", []),
        }

    except Exception as e:
        analysis_jobs[job_id]["status"] = "failed"
        analysis_jobs[job_id]["error"] = str(e)
        analysis_jobs[job_id]["progress"] = 0
        import traceback
        traceback.print_exc()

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
        
        # Create job with workflow tracking
        job_id = str(uuid.uuid4())
        workflow = init_workflow(str(request.repo_url))
        update_wf_step_direct(workflow, "clone", status="completed", detail="Repository cloned")
        analysis_jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "current_step": "Repository cloned",
            "created_at": datetime.now().isoformat(),
            "repo_url": str(request.repo_url),
            "target_path": local_path,
            "workflow": workflow,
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
        
        # Create job with workflow tracking
        job_id = str(uuid.uuid4())
        workflow = init_workflow("upload")
        update_wf_step_direct(workflow, "clone", status="completed", detail="Files uploaded")
        analysis_jobs[job_id] = {
            "job_id": job_id,
            "status": "queued",
            "progress": 0,
            "current_step": "Files uploaded",
            "created_at": datetime.now().isoformat(),
            "target_path": temp_dir,
            "workflow": workflow,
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

@app.get("/api/jobs/{job_id}")
async def get_job_status(job_id: str):
    """Get analysis job status including workflow tracking"""
    if job_id not in analysis_jobs:
        raise HTTPException(status_code=404, detail="Job not found")
    
    job = analysis_jobs[job_id]
    return {
        "job_id": job["job_id"],
        "status": job["status"],
        "progress": job["progress"],
        "current_step": job["current_step"],
        "results": job.get("results"),
        "error": job.get("error"),
        "workflow": job.get("workflow"),
    }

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
        report_data = json.load(f)

    if job.get("results"):
        merged = dict(report_data)
        merged.update(job["results"])
        merged["issues"] = job["results"].get("issues", report_data.get("issues", []))
        merged["suggestions"] = job["results"].get("suggestions", report_data.get("suggestions", []))
        return merged

    return report_data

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
