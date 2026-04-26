"""
Analysis Runner - Multi-agent code analysis pipeline with workflow tracking.
Extracted from app.py to keep the API layer thin and make the pipeline testable.
"""

import json
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path
from typing import Dict, Any, List, Tuple, Set

from agents.security_agent import SecurityAgent
from agents.quality_agent import QualityAgent
from agents.performance_agent import PerformanceAgent
from agents.coverage_agent import TestCoverageAgent
from agents.orchestrator_agent import OrchestratorAgent
from agents.verification_agent import VerificationAgent
from agents.review_agent import ReviewAgent
from core.context import ProjectContext
from core.issue import Issue
from utils.github_utils import GitHubRepoAnalyzer
from utils.report_generator import ReportGenerator
from utils.language_detector import LanguageDetector
from llm.groq_client import GroqClient
from llm.llm_tracer import TracedLLMClient, set_trace_job_id


def apply_step_update(wf: dict, step_id: str, kwargs: dict):
    """Apply update to a step within a workflow dict."""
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


class AnalysisRunner:
    """Runs the full analysis pipeline, updating job state as it progresses."""

    def __init__(self, job: dict, job_id: str, target_path: str, groq_api_key: str):
        self.job = job
        self.job_id = job_id
        self.target_path = target_path
        self.groq_api_key = groq_api_key
        self._dep_issues: list = []
        self.llm_client = None

    def run(self):
        """Execute the full analysis pipeline."""
        try:
            self.job["status"] = "running"
            self.job["progress"] = 5

            source_files, lang_stats, context_dict = self._step_setup()
            all_issues, agent_counts, coverage_issues = self._step_analysis(
                source_files, lang_stats, context_dict
            )
            # Merge dependency audit issues
            all_issues = list(self._dep_issues) + all_issues
            agent_counts["deps"] = len(self._dep_issues)

            # Orchestrate: dedup, rank, debate
            ranked_issues = self._step_orchestrate(all_issues, context_dict, coverage_issues)

            # Verify: correctness classification
            verified_issues = self._step_verify(ranked_issues, context_dict)

            # Review: executive summary (verification-aware)
            review_data = self._step_review(
                verified_issues, agent_counts, context_dict, len(source_files)
            )

            self._step_report(source_files, lang_stats, verified_issues, agent_counts, review_data)

        except Exception as e:
            self.job["status"] = "failed"
            self.job["error"] = str(e)
            self.job["progress"] = 0
            import traceback
            traceback.print_exc()

    def _update_step(self, step_id: str, **kwargs):
        wf = self.job.get("workflow")
        if wf:
            apply_step_update(wf, step_id, kwargs)

    # ── Dependency Audit ─────────────────────────────────────────────────

    def _check_dependencies(self) -> list:
        """
        Lightweight dependency audit – no external tools required.
        Returns a list of raw issue dicts compatible with ReportGenerator._to_ui_issue.
        """
        issues: list = []
        target = Path(self.target_path)

        # ── Python: requirements.txt ────────────────────────────────
        req_file = target / "requirements.txt"
        if req_file.exists():
            try:
                lines = [
                    l.strip() for l in req_file.read_text(errors="ignore").splitlines()
                    if l.strip() and not l.startswith("#") and not l.startswith("-")
                ]
                unpinned = [l for l in lines if "==" not in l and "~=" not in l]
                if unpinned:
                    issues.append(self._dep_issue(
                        "unpinned_dependencies", "MEDIUM", "security",
                        str(req_file), 0,
                        f"{len(unpinned)} unpinned Python dependencies (use == or ~= for reproducibility)",
                        f"Pin versions: {', '.join(unpinned[:3])}{'...' if len(unpinned) > 3 else ''}",
                    ))
            except OSError:
                pass

        # ── Python: no test requirements? ───────────────────────────
        has_test_deps = any(
            (target / f).exists()
            for f in ("requirements-test.txt", "requirements-dev.txt",
                      "requirements_test.txt", "requirements_dev.txt")
        )
        if not has_test_deps and req_file.exists():
            try:
                content = req_file.read_text(errors="ignore").lower()
                has_test_deps = "pytest" in content or "unittest" in content
            except OSError:
                pass

        if req_file.exists() and not has_test_deps:
            issues.append(self._dep_issue(
                "missing_test_dependencies", "LOW", "testing",
                str(target), 0,
                "No test dependencies found (requirements-test.txt / requirements-dev.txt)",
                "Create requirements-dev.txt with pytest, pytest-cov, and any test fixtures",
            ))

        # ── Python: no CI config? ────────────────────────────────────
        ci_configs = [".github/workflows", ".gitlab-ci.yml", "Jenkinsfile",
                      ".circleci/config.yml", ".travis.yml", "azure-pipelines.yml"]
        has_ci = any((target / c).exists() for c in ci_configs)
        if not has_ci:
            issues.append(self._dep_issue(
                "missing_ci_configuration", "LOW", "testing",
                str(target), 0,
                "No CI/CD configuration detected",
                "Add a GitHub Actions workflow (.github/workflows/ci.yml) to automate tests and linting",
            ))

        # ── Node.js: package.json checks ────────────────────────────
        pkg_file = target / "package.json"
        if pkg_file.exists():
            try:
                pkg = json.loads(pkg_file.read_text(errors="ignore"))
                scripts = pkg.get("scripts", {})
                deps = {**pkg.get("dependencies", {}), **pkg.get("devDependencies", {})}

                if "test" not in scripts:
                    issues.append(self._dep_issue(
                        "missing_test_script", "MEDIUM", "testing",
                        str(pkg_file), 0,
                        "No 'test' script defined in package.json",
                        "Add a test script: \"test\": \"jest\" or \"test\": \"vitest run\"",
                    ))
                if "lint" not in scripts:
                    issues.append(self._dep_issue(
                        "missing_lint_script", "LOW", "code_quality",
                        str(pkg_file), 0,
                        "No 'lint' script defined in package.json",
                        "Add a lint script: \"lint\": \"eslint . --ext js,jsx,ts,tsx\"",
                    ))
                if "express" in deps and "helmet" not in deps:
                    issues.append(self._dep_issue(
                        "missing_security_middleware", "HIGH", "security",
                        str(pkg_file), 0,
                        "Express app detected but 'helmet' (security headers) is not installed",
                        "Run: npm install helmet  and add app.use(helmet()) to your Express setup",
                    ))
                if "express" in deps and "express-rate-limit" not in deps:
                    issues.append(self._dep_issue(
                        "missing_rate_limiting", "MEDIUM", "security",
                        str(pkg_file), 0,
                        "Express app detected but 'express-rate-limit' is not installed",
                        "Run: npm install express-rate-limit  to protect against brute-force attacks",
                    ))
            except (json.JSONDecodeError, OSError):
                pass

        # ── Generic: no .gitignore? ──────────────────────────────────
        if not (target / ".gitignore").exists():
            issues.append(self._dep_issue(
                "missing_gitignore", "LOW", "security",
                str(target), 0,
                "No .gitignore file found — secrets and build artifacts may be committed",
                "Create a .gitignore appropriate for your stack",
            ))

        print(f"  Dependency Audit: {len(issues)} findings")
        return issues

    @staticmethod
    def _dep_issue(
        issue_type: str, severity: str, category: str,
        file_path: str, line: int, message: str, recommendation: str = "",
    ) -> dict:
        """Build a dict that ReportGenerator._to_ui_issue can consume directly."""
        return {
            "type": issue_type,
            "severity": severity,
            "category": category,
            "file_path": file_path,
            "line_number": line,
            "code_snippet": "",
            "tool_message": message,
            "explanation": message,
            "fix_suggestion": recommendation,
            "agent_name": "DependencyAudit",
            "rule_id": f"DEP-{issue_type.upper()[:12]}",
            "contextual_severity": None,
            "learning_resources": [],
            "metadata": {},
        }

    # ── Setup Phase ──────────────────────────────────────────────────────

    def _step_setup(self) -> Tuple[List[str], Dict[str, Any], Dict[str, Any]]:
        """Clone verification, language detection, context building."""
        self._update_step("clone", status="completed", detail="Repository cloned")
        self.job["progress"] = 10

        # Detect languages
        self._update_step("detect", status="running", detail="Scanning files...")
        analyzer = GitHubRepoAnalyzer()
        source_files = analyzer.get_source_files(self.target_path)
        if not source_files:
            raise RuntimeError("No source files found in repository")

        lang_stats = LanguageDetector.get_language_stats(source_files)
        self.job["workflow"]["languages"] = lang_stats
        self.job["workflow"]["files_total"] = len(source_files)

        self._update_step(
            "detect", status="completed",
            detail=f"{len(source_files)} files · {len(lang_stats)} languages",
        )
        self.job["progress"] = 15

        # Build context
        self._update_step("context", status="running",
                          detail="Analyzing project structure...")
        context = ProjectContext(self.target_path)
        context_dict = context.to_dict()
        self._update_step(
            "context", status="completed",
            detail=f"Project type: {context_dict.get('project_type', 'general')}",
        )
        self.job["progress"] = 17

        # Dependency audit
        self._update_step("deps", status="running", detail="Scanning dependencies...")
        dep_issues = self._check_dependencies()
        self._update_step(
            "deps",
            status="completed",
            detail=f"{len(dep_issues)} findings" if dep_issues else "No issues found",
            issues_found=len(dep_issues),
        )
        self.job["progress"] = 20
        self._dep_issues = dep_issues

        return source_files, lang_stats, context_dict

    # ── Analysis Phase (parallel) ─────────────────────────────────────────

    def _step_analysis(
        self,
        source_files: List[str],
        lang_stats: Dict[str, Any],
        context_dict: Dict[str, Any],
    ) -> Tuple[List, Dict[str, int], List]:
        """Run all 4 agents in parallel across all files."""
        try:
            raw_client = (
                GroqClient(api_key=self.groq_api_key)
                if self.groq_api_key else GroqClient()
            )
            self.llm_client = TracedLLMClient(raw_client)
            set_trace_job_id(self.job_id)
        except Exception as e:
            print(f"  LLM unavailable, continuing with static analysis only: {e}")
            self.llm_client = None

        agents_config = [
            ("security",    "Security Scan",
             SecurityAgent(groq_api_key=self.groq_api_key,
                           use_llm=self.llm_client is not None, llm_client=self.llm_client)),
            ("quality",     "Quality Check",
             QualityAgent(groq_api_key=self.groq_api_key,
                          llm_client=self.llm_client, use_llm=self.llm_client is not None)),
            ("performance", "Performance Audit",
             PerformanceAgent(groq_api_key=self.groq_api_key,
                              llm_client=self.llm_client, use_llm=self.llm_client is not None)),
            ("coverage",    "Coverage Check",
             TestCoverageAgent(groq_api_key=self.groq_api_key,
                               llm_client=self.llm_client, use_llm=self.llm_client is not None)),
        ]

        total_files = len(source_files)
        agent_issue_lists: Dict[str, list] = {
            step_id: [] for step_id, _, _ in agents_config
        }
        lock = threading.Lock()

        # Mark all 4 as running simultaneously
        for step_id, label, _ in agents_config:
            self._update_step(step_id, status="running", detail=f"0/{total_files} files")
        self.job["current_step"] = "Running agents in parallel"
        self.job["progress"] = 25

        def run_agent(step_id: str, label: str, agent) -> list:
            start_t = time.time()
            print(f"  [{label}] started at t={start_t:.3f}")
            issues = []
            for idx, fp in enumerate(source_files):
                try:
                    r = agent.analyze(fp, context_dict)
                    if r and r.get("issues"):
                        issues.extend(r["issues"])
                        # Push live counts immediately when new issues are found
                        with lock:
                            agent_issue_lists[step_id] = list(issues)
                            partial_all = [
                                i for lst in agent_issue_lists.values() for i in lst
                            ]
                            self._update_partial_results(
                                partial_all, total_files, lang_stats, agent_issue_lists
                            )
                            self._update_step(
                                step_id,
                                detail=f"{idx + 1}/{total_files} files · {len(issues)} found",
                                issues_found=len(issues),
                            )
                except Exception as e:
                    print(f"  {label} error on {Path(fp).name}: {e}")
            elapsed = time.time() - start_t
            print(f"  [{label}] complete: {len(issues)} issues in {elapsed:.1f}s")
            with lock:
                agent_issue_lists[step_id] = issues
                self._update_step(
                    step_id, status="completed",
                    detail=f"{len(issues)} issues found",
                    issues_found=len(issues),
                )
            return issues

        completed_count = 0
        all_issues: list = []

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = {
                executor.submit(run_agent, step_id, label, agent): (step_id, label)
                for step_id, label, agent in agents_config
            }
            for future in as_completed(futures):
                completed_count += 1
                self.job["progress"] = 25 + int(completed_count / 4 * 55)  # 25→80
                result = future.result()
                with lock:
                    all_issues.extend(result)

        print(f"\n  Total issues found (pre-orchestration): {len(all_issues)}")

        # Extract coverage agent issues for uncovered-file boosting
        coverage_issues = [
            i for i in all_issues
            if (getattr(i, "agent_name", None) or "").lower().startswith("coverage")
               or (isinstance(i, dict) and i.get("agent_name", "").lower().startswith("coverage"))
        ]

        agent_counts = {k: len(v) for k, v in agent_issue_lists.items()}
        return all_issues, agent_counts, coverage_issues

    # ── Orchestrate Phase ────────────────────────────────────────────────

    def _step_orchestrate(
        self,
        all_issues: list,
        context_dict: Dict[str, Any],
        coverage_issues: list,
    ) -> List[Issue]:
        self._update_step("orchestrate", status="running",
                          detail="Analyzing cross-agent patterns...")
        self.job["progress"] = 82

        # Collect file paths from coverage issues to boost uncovered files
        uncovered_files: Set[str] = set()
        for iss in coverage_issues:
            fp = getattr(iss, "file_path", None) or (iss.get("file_path") if isinstance(iss, dict) else None)
            if fp:
                uncovered_files.add(fp)

        # Convert dict issues to Issue objects if needed
        issue_objects: List[Issue] = []
        for iss in all_issues:
            if isinstance(iss, Issue):
                issue_objects.append(iss)
            elif isinstance(iss, dict):
                try:
                    issue_objects.append(Issue(
                        type=iss.get("type", "UNKNOWN"),
                        severity=iss.get("severity", "LOW"),
                        file_path=iss.get("file_path", ""),
                        line_number=iss.get("line_number", 0),
                        code_snippet=iss.get("code_snippet", ""),
                        tool_message=iss.get("tool_message", ""),
                        agent_name=iss.get("agent_name", "Unknown"),
                        category=iss.get("category", "general"),
                        confidence=iss.get("confidence"),
                        cwe_id=iss.get("cwe_id"),
                        rule_id=iss.get("rule_id"),
                        explanation=iss.get("explanation"),
                        fix_suggestion=iss.get("fix_suggestion"),
                        learning_resources=iss.get("learning_resources", []),
                        contextual_severity=iss.get("contextual_severity"),
                        metadata=iss.get("metadata", {}),
                    ))
                except Exception:
                    pass

        orch = OrchestratorAgent(llm_client=self.llm_client)
        ranked = orch.orchestrate(issue_objects, context_dict, uncovered_files)

        debated = sum(1 for i in ranked if i.debate_summary)
        self._update_step(
            "orchestrate", status="completed",
            detail=f"{len(ranked)} issues ranked · {debated} debated",
        )
        self.job["progress"] = 84
        return ranked

    # ── Verification Phase ────────────────────────────────────────────────

    def _step_verify(
        self,
        ranked_issues: List[Issue],
        context_dict: Dict[str, Any],
    ) -> List[Issue]:
        """Classify each issue as confirmed / likely / uncertain / false_positive."""
        self._update_step("verify", status="running",
                          detail="Checking issue correctness...")
        self.job["progress"] = 86

        verifier = VerificationAgent(llm_client=self.llm_client)
        verified = verifier.verify(ranked_issues, context_dict)

        confirmed  = sum(1 for i in verified if i.verification_status == "confirmed")
        likely     = sum(1 for i in verified if i.verification_status == "likely")
        uncertain  = sum(1 for i in verified if i.verification_status == "uncertain")
        false_pos  = sum(1 for i in verified if i.verification_status == "false_positive")

        detail = f"{confirmed} confirmed · {likely} likely · {uncertain} uncertain"
        if false_pos:
            detail += f" · {false_pos} false positive"
        self._update_step("verify", status="completed", detail=detail)
        self.job["progress"] = 88
        return verified

    # ── Review Phase ─────────────────────────────────────────────────────

    def _step_review(
        self,
        ranked_issues: List[Issue],
        agent_counts: Dict[str, int],
        context_dict: Dict[str, Any],
        total_files: int,
    ) -> Dict[str, Any]:
        self._update_step("review", status="running",
                          detail="Generating executive summary...")
        self.job["progress"] = 90

        reviewer = ReviewAgent(llm_client=self.llm_client)
        review_data = reviewer.review(ranked_issues, agent_counts, context_dict, total_files)

        grade = review_data.get("grade", "?")
        score = review_data.get("health_score", "?")
        self._update_step(
            "review", status="completed",
            detail=f"Grade: {grade} · Score: {score}",
        )
        self.job["progress"] = 93
        return review_data

    # ── Report Phase ─────────────────────────────────────────────────────

    def _step_report(
        self,
        source_files: List[str],
        lang_stats: Dict[str, Any],
        ranked_issues: List[Issue],
        agent_counts: Dict[str, int],
        review_data: Dict[str, Any],
    ):
        """Aggregate results and generate reports."""
        total_files = len(source_files)

        self._update_step("aggregate", status="running",
                          detail="Combining results...")
        self.job["progress"] = 94
        self._update_step(
            "aggregate", status="completed",
            detail=f"{len(ranked_issues)} total issues across {total_files} files",
            issues_found=len(ranked_issues),
        )

        self._update_step("generate", status="running", detail="Building report...")
        self.job["progress"] = 97
        self.job["current_step"] = "Generating report"

        import re as _re
        repo_url = str(self.job.get("repo_url", ""))
        repo_name = "Unknown"
        if repo_url and repo_url != "upload":
            m = _re.search(r'github\.com/([^/]+/[^/]+?)(?:\.git)?/?$', repo_url)
            repo_name = m.group(1) if m else repo_url

        report_gen = ReportGenerator(self.target_path, repo_info={"full_name": repo_name})
        report_gen.add_file_results(self.target_path, ranked_issues)
        report_path = Path("reports") / f"{self.job_id}_report.json"
        report_path.parent.mkdir(exist_ok=True)
        report_data = report_gen.generate_json_report()

        # Verification counters must be persisted in the JSON report so
        # downstream PDF generation can render verification details.
        ver_counts = {
            "confirmed":     sum(1 for i in ranked_issues if i.verification_status == "confirmed"),
            "likely":        sum(1 for i in ranked_issues if i.verification_status == "likely"),
            "uncertain":     sum(1 for i in ranked_issues if i.verification_status == "uncertain"),
            "false_positive": sum(1 for i in ranked_issues if i.verification_status == "false_positive"),
        }

        report_data.setdefault("summary", {})["files_analyzed"] = total_files
        report_data["summary"]["languages"] = lang_stats
        report_data["summary"]["verification"] = ver_counts
        report_data["review"] = review_data

        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(report_data, f, indent=2)

        self._update_step("generate", status="completed", detail="Report saved")

        # Finalize
        self.job["status"] = "completed"
        self.job["progress"] = 100
        self.job["current_step"] = "Analysis complete"
        self.job["workflow"]["current_file"] = ""
        summary = report_data.get("summary", {})

        self.job["results"] = {
            "total_issues": summary.get("total_issues", len(ranked_issues)),
            "critical": summary.get("critical", 0),
            "high": summary.get("high", 0),
            "medium": summary.get("medium", 0),
            "low": summary.get("low", 0),
            "files_analyzed": total_files,
            "languages": lang_stats,
            "by_agent": summary.get("by_agent", agent_counts),
            "llm_enhanced_issues": summary.get("llm_enhanced_issues", 0),
            "verification": ver_counts,
            "report_path": str(report_path),
            "issues": report_data.get("issues", []),
            "suggestions": report_data.get("suggestions", []),
            "review": review_data,
        }

    # ── Helpers ───────────────────────────────────────────────────────────

    def _update_partial_results(
        self,
        all_issues: list,
        total_files: int,
        lang_stats: Dict[str, Any],
        agent_issue_lists: Dict[str, list],
    ):
        """Push partial results so the frontend can display issues live."""
        sev_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
        for iss in all_issues:
            s = str(iss.severity if hasattr(iss, "severity")
                    else iss.get("severity", "")).upper()
            if s.lower() in sev_counts:
                sev_counts[s.lower()] += 1

        report_gen = ReportGenerator(self.target_path)
        ui_issues = [report_gen._to_ui_issue(iss) for iss in all_issues]

        self.job["results"] = {
            "total_issues": len(all_issues),
            **sev_counts,
            "files_analyzed": total_files,
            "languages": lang_stats,
            "by_agent": {k: len(v) for k, v in agent_issue_lists.items()},
            "issues": ui_issues,
            "suggestions": [],
        }
