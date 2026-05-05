"""
Report Generator for Repository-wide Analysis
Aggregates results from multiple files into comprehensive reports
"""

import json
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime
from collections import defaultdict

from utils.text_utils import strip_markdown


MAX_CRITICAL_DISPLAY = 10
MAX_SUGGESTIONS = 15


class ReportGenerator:
    """Generate comprehensive analysis reports"""
    
    def __init__(self, repo_path: str, repo_info: dict = None):
        """
        Initialize report generator
        
        Args:
            repo_path: Path to analyzed repository
            repo_info: Repository information (owner, name, etc.)
        """
        self.repo_path = Path(repo_path)
        self.repo_info = repo_info or {}
        self.all_issues = []
        self.stats = defaultdict(int)
        self.files_analyzed = set()
    
    def add_file_results(self, file_path: str, issues: List[Any]):
        """
        Add analysis results for a file
        
        Args:
            file_path: Path to analyzed file
            issues: List of Issue objects
        """
        self.files_analyzed.add(str(file_path))
        self.all_issues.extend(issues)
        
        # Update statistics
        for issue in issues:
            severity = self._effective_severity(issue)
            category = self._issue_attr(issue, 'category', 'general')
            agent_key = self._agent_bucket(self._issue_attr(issue, 'agent_name', ''))

            self.stats['total_issues'] += 1
            self.stats[f'severity_{severity.lower()}'] += 1
            self.stats[f'category_{category}'] += 1
            self.stats[f'agent_{agent_key}'] += 1
            if self._is_llm_enhanced(issue):
                self.stats['llm_enhanced_issues'] += 1
    
    def generate_summary(self) -> str:
        """
        Generate text summary of analysis
        
        Returns:
            Formatted summary string
        """
        lines = []
        lines.append("=" * 80)
        lines.append("📊 CODEGUARDIAN REPOSITORY ANALYSIS REPORT")
        lines.append("=" * 80)
        lines.append("")
        
        # Repository info
        if self.repo_info.get('full_name'):
            lines.append(f"📦 Repository: {self.repo_info['full_name']}")
        lines.append(f"📁 Path: {self.repo_path}")
        lines.append(f"📅 Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        lines.append("")
        
        # Overall statistics
        lines.append("📈 OVERALL STATISTICS")
        lines.append("-" * 80)
        lines.append(f"Total Issues Found: {self.stats['total_issues']}")
        lines.append("")
        
        # By severity
        lines.append("By Severity:")
        critical = self.stats.get('severity_critical', 0)
        high = self.stats.get('severity_high', 0)
        medium = self.stats.get('severity_medium', 0)
        low = self.stats.get('severity_low', 0)
        
        if critical > 0:
            lines.append(f"  🔴 CRITICAL: {critical}")
        if high > 0:
            lines.append(f"  🟡 HIGH: {high}")
        if medium > 0:
            lines.append(f"  🔵 MEDIUM: {medium}")
        if low > 0:
            lines.append(f"  🟢 LOW: {low}")
        lines.append("")
        
        # By category
        lines.append("By Category:")
        security = self.stats.get('category_security', 0)
        quality = self.stats.get('category_code_quality', 0)
        performance = self.stats.get('category_performance', 0)
        testing = self.stats.get('category_testing', 0)
        
        lines.append(f"  🔒 Security: {security}")
        lines.append(f"  ✨ Quality: {quality}")
        lines.append(f"  ⚡ Performance: {performance}")
        lines.append(f"  🧪 Testing: {testing}")
        lines.append("")
        
        # Top issues
        critical_issues = [i for i in self.all_issues if i.severity == 'CRITICAL']
        if critical_issues:
            lines.append(f"⚠️  CRITICAL ISSUES ({len(critical_issues)})")
            lines.append("-" * 80)
            for idx, issue in enumerate(critical_issues[:MAX_CRITICAL_DISPLAY], 1):
                rel_path = Path(issue.file_path).relative_to(self.repo_path)
                lines.append(f"{idx}. [{issue.type}] {rel_path}:{issue.line_number}")
                lines.append(f"   {issue.tool_message[:100]}...")
                lines.append("")
        
        lines.append("=" * 80)
        
        return "\n".join(lines)
    
    def generate_json_report(self, output_file: str = None) -> dict:
        """
        Generate JSON report
        
        Args:
            output_file: Optional file path to save JSON report
            
        Returns:
            Report dictionary
        """
        ui_issues = [self._to_ui_issue(issue) for issue in self.all_issues]
        suggestions = self._build_suggestions(ui_issues)

        summary = {
            'total_issues': self.stats.get('total_issues', 0),
            'critical': self.stats.get('severity_critical', 0),
            'high': self.stats.get('severity_high', 0),
            'medium': self.stats.get('severity_medium', 0),
            'low': self.stats.get('severity_low', 0),
            'files_analyzed': len(self.files_analyzed),
            'by_agent': {
                'security': self.stats.get('agent_security', 0),
                'quality': self.stats.get('agent_quality', 0),
                'performance': self.stats.get('agent_performance', 0),
                'coverage': self.stats.get('agent_coverage', 0),
            },
            'by_category': {
                'security': self.stats.get('category_security', 0),
                'code_quality': self.stats.get('category_code_quality', 0),
                'performance': self.stats.get('category_performance', 0),
                'testing': self.stats.get('category_testing', 0),
            },
            'llm_enhanced_issues': self.stats.get('llm_enhanced_issues', 0),
        }

        report = {
            'metadata': {
                'repository': self.repo_info.get('full_name', 'Unknown'),
                'path': str(self.repo_path),
                'analysis_date': datetime.now().isoformat(),
                'codeguardian_version': '1.0.0'
            },
            'statistics': dict(self.stats),
            'summary': summary,
            'issues': ui_issues,
            'suggestions': suggestions,
        }
        
        if output_file:
            with open(output_file, 'w') as f:
                json.dump(report, f, indent=2)
            print(f"💾 JSON report saved to: {output_file}")
        
        return report

    def _issue_attr(self, issue: Any, key: str, default=None):
        if isinstance(issue, dict):
            return issue.get(key, default)
        return getattr(issue, key, default)

    def _effective_severity(self, issue: Any) -> str:
        severity = self._issue_attr(issue, 'contextual_severity') or self._issue_attr(issue, 'severity', 'MEDIUM')
        return str(severity).upper()

    def _is_llm_enhanced(self, issue: Any) -> bool:
        return bool(
            self._issue_attr(issue, 'explanation') or
            self._issue_attr(issue, 'fix_suggestion') or
            self._issue_attr(issue, 'contextual_severity')
        )

    def _agent_bucket(self, agent_name: str) -> str:
        agent = str(agent_name or '').lower()
        if 'security' in agent:
            return 'security'
        if 'quality' in agent:
            return 'quality'
        if 'performance' in agent:
            return 'performance'
        if 'coverage' in agent or 'test' in agent:
            return 'coverage'
        return 'other'

    def _generate_ai_code_change(self, issue_type: str, category: str, tool_message: str) -> str:
        """Return a concrete code-level change snippet matched to the issue pattern."""
        issue_text = f"{issue_type} {tool_message}".lower()
        cat = str(category or '').lower()

        if 'xss' in issue_text or 'innerhtml' in issue_text:
            return (
                "// Before:\nelement.innerHTML = userInput;\n"
                "// After (safe assignment or sanitize):\nelement.textContent = userInput;\n"
                "// Or with library: element.innerHTML = DOMPurify.sanitize(userInput);"
            )
        if 'sql' in issue_text and 'inject' in issue_text:
            return (
                "# Before:\ncursor.execute(f\"SELECT * FROM t WHERE id={uid}\")\n"
                "# After (parameterized query):\ncursor.execute(\"SELECT * FROM t WHERE id = %s\", (uid,))"
            )
        if 'command' in issue_text and 'inject' in issue_text:
            return (
                "# Before:\nsubprocess.run(f\"ls {path}\", shell=True)\n"
                "# After (safe argument list):\nsubprocess.run([\"ls\", path], shell=False)"
            )
        if 'buffer overflow' in issue_text:
            return (
                "// Before:\nstrcpy(buf, input);\n"
                "// After (bounded copy + null-terminate):\nstrncpy(buf, input, sizeof(buf) - 1);\nbuf[sizeof(buf) - 1] = '\\0';"
            )
        if 'malloc' in issue_text and 'check' in issue_text:
            return (
                "// Before:\nint *p = malloc(n * sizeof(int));\np[0] = val;\n"
                "// After (null check before use):\nint *p = malloc(n * sizeof(int));\nif (!p) { return -1; }\np[0] = val;"
            )
        if 'missing tests' in issue_text or cat == 'testing':
            return (
                "def test_<function_name>():\n"
                "    result = <function_under_test>(valid_input)\n"
                "    assert result == expected_value\n"
                "    with pytest.raises(ValueError):\n"
                "        <function_under_test>(invalid_input)"
            )
        if 'redundant dom query' in issue_text:
            return (
                "// Before:\nfor (let i = 0; i < n; i++) {\n"
                "    document.getElementById('x').style.display = 'block';\n}\n"
                "// After (cache reference outside loop):\nconst el = document.getElementById('x');\n"
                "for (let i = 0; i < n; i++) { el.style.display = 'block'; }"
            )
        if cat == 'performance':
            return (
                "# Before (recomputes on every iteration):\nfor item in items:\n    process(item, expensive_fn())\n"
                "# After (cache before loop):\ncached = expensive_fn()\nfor item in items:\n    process(item, cached)"
            )
        if cat in ('code_quality', 'quality'):
            if 'console' in issue_text or 'debug' in issue_text or 'log statement' in issue_text:
                return (
                    "// Before:\nconsole.log('debug:', data);\n"
                    "// After (use a logger with log-level control):\nimport logger from './logger';\nlogger.debug('debug:', data);"
                )
            if 'loose equality' in issue_text or '==' in issue_text:
                return (
                    "// Before (type-coercing comparison):\nif (value == null) { ... }\n"
                    "// After (strict equality, no coercion):\nif (value === null || value === undefined) { ... }"
                )
            if 'magic number' in issue_text:
                return (
                    "// Before:\nif (retries > 3) { ... }\n"
                    "// After (named constant):\nconst MAX_RETRIES = 3;\nif (retries > MAX_RETRIES) { ... }"
                )
            if 'no_var' in issue_text or 'var declaration' in issue_text:
                return (
                    "// Before (function-scoped, hoisted):\nvar count = 0;\n"
                    "// After (block-scoped, no hoisting):\nlet count = 0;  // or const if never reassigned"
                )
            if 'unused' in issue_text:
                return (
                    "// Before:\nfunction process(data, _unused) { return data; }\n"
                    "// After (remove unused parameter or prefix with _ if required by API):\nfunction process(data) { return data; }"
                )
            if 'error handling' in issue_text or 'missing_error' in issue_text:
                return (
                    "// Before:\nasync function fetchData() {\n    const res = await api.get('/data');\n    return res.json();\n}\n"
                    "// After:\nasync function fetchData() {\n    try {\n        const res = await api.get('/data');\n        return res.json();\n    } catch (err) {\n        logger.error('fetchData failed:', err);\n        throw err;\n    }\n}"
                )
            if 'duplicate' in issue_text or 'duplication' in issue_text:
                return (
                    "# Before (duplicated logic in two places):\ndef a(): ...large_block...\ndef b(): ...large_block...\n"
                    "# After (extract shared helper):\ndef _shared(): ...\ndef a(): _shared()\ndef b(): _shared()"
                )
            return (
                "# Before (complex, hard-to-test function):\ndef process(data):\n    ...40+ lines...\n"
                "# After (decomposed into focused helpers):\ndef _validate(data): ...\ndef _transform(data): ...\ndef process(data):\n    _validate(data)\n    return _transform(data)"
            )
        return (
            "# Validate inputs at the entry point:\ndef handle(raw_input):\n"
            "    if not isinstance(raw_input, str) or not raw_input.strip():\n"
            "        raise ValueError(\"Invalid input\")\n"
            "    # proceed with sanitized input"
        )

    # Markers that indicate a string is code rather than plain-English guidance.
    _CODE_INDICATORS = (
        'def ', 'function ', 'cursor.execute', 'subprocess.',
        'malloc(', 'strcpy(', 'strncpy(', 'innerHTML', 'textContent',
        '//', '```', 'import ', 'return ', '    ',
        'export ', '#!/', 'bash\n', 'pip install', '$ ',
    )

    def _is_code_snippet(self, text: str) -> bool:
        return bool(text) and any(ind in text for ind in self._CODE_INDICATORS)

    def _normalize_ai_code_change(
        self, fix_suggestion: str, issue_type: str, category: str, tool_message: str
    ) -> str:
        """Use the issue's own fix text if it looks like code; otherwise pattern-generate."""
        if self._is_code_snippet(fix_suggestion):
            return fix_suggestion.strip()
        return self._generate_ai_code_change(issue_type, category, tool_message)

    def _generate_ai_fix_suggestion(self, issue_type: str, category: str, tool_message: str) -> str:
        """Create a practical fallback fix suggestion when analyzers do not provide one."""
        issue_text = f"{issue_type} {tool_message}".lower()
        cat = str(category or '').lower()

        # Security-focused fallbacks (run before category check — apply to any category)
        if 'xss' in issue_text or 'innerhtml' in issue_text:
            return 'Replace unsafe HTML injection with textContent or sanitize user-controlled HTML before rendering.'
        if 'sql' in issue_text and 'inject' in issue_text:
            return 'Use parameterized queries/prepared statements and validate input types before database access.'
        if 'command' in issue_text and 'inject' in issue_text:
            return 'Avoid shell command concatenation. Use argument lists, strict allowlists, and input validation.'
        if 'buffer overflow' in issue_text:
            return 'Validate buffer boundaries before reads/writes and use bounded APIs to prevent out-of-range memory access.'
        if 'malloc' in issue_text and 'check' in issue_text:
            return 'Check memory allocation results for NULL before use and fail fast with safe cleanup on allocation failure.'
        if 'hardcoded' in issue_text or ('secret' in issue_text and 'credential' in issue_text) or issue_type.lower() in ('hardcoded_secret', 'hardcoded_password', 'b105', 'b106', 'b107'):
            return 'Move hardcoded credentials/secrets to environment variables or a secrets manager. Never commit secret values to version control.'
        if 'pseudo-random' in issue_text or issue_type.upper() == 'B311' or ('random' in issue_text and 'cryptographic' in issue_text):
            return 'Replace random with the secrets module for security-sensitive operations: use secrets.choice(), secrets.randbelow(), or secrets.token_hex().'
        if issue_type.upper() == 'B101' or ('assert' in issue_text and 'detected' in issue_text):
            return 'Replace assert statements with explicit raises (ValueError/RuntimeError). Asserts are disabled when Python runs with -O and must not be used for security checks.'
        if issue_type.upper() in ('B303', 'B304', 'B305', 'B306') or 'broken' in issue_text and 'crypt' in issue_text:
            return 'Replace with a modern algorithm: use hashlib.sha256/sha3 for hashing, or the cryptography library for encryption. Avoid MD5, SHA1, DES, RC4.'
        if issue_type.upper() in ('B501', 'B502', 'B503', 'B504') or ('ssl' in issue_text and ('verify' in issue_text or 'cert' in issue_text)):
            return 'Enable certificate verification (ssl.CERT_REQUIRED) and use TLS 1.2+ only. Never disable hostname checking in production.'

        # Testing fallbacks
        if 'missing tests' in issue_text or cat == 'testing':
            return 'Add focused unit tests for this code path and include edge-case coverage for invalid inputs and failures.'

        # Performance fallbacks
        if 'redundant dom query' in issue_text:
            return 'Cache repeated DOM queries in local variables and reuse references to reduce repeated selector lookups.'
        if cat == 'performance':
            return 'Profile this path and reduce repeated work by caching results, simplifying loops, and avoiding unnecessary allocations.'

        # Code quality — issue-type-specific fallbacks
        if cat in ('code_quality', 'quality'):
            if 'console' in issue_text or 'debug' in issue_text or 'log statement' in issue_text:
                return 'Remove console.log/debug statements before production. Use a structured logging library with configurable log levels instead.'
            if 'loose equality' in issue_text or '==' in issue_text:
                return 'Replace == with === (strict equality) to avoid unintended type coercion and subtle comparison bugs.'
            if 'magic number' in issue_text or 'magic_number' in issue_text:
                return 'Extract magic numbers into named constants or enums with descriptive names to improve readability and maintainability.'
            if 'no_var' in issue_text or 'var declaration' in issue_text or "'var'" in issue_text:
                return 'Replace var with const or let to ensure block-scoping, prevent hoisting bugs, and enforce immutability where applicable.'
            if 'unused' in issue_text:
                return 'Remove unused variables, imports, and parameters to reduce dead code. Enable lint rules (no-unused-vars) to catch these automatically.'
            if 'complex' in issue_text or 'complexity' in issue_text or 'long function' in issue_text or 'long_function' in issue_text:
                return 'Break this function into smaller, single-purpose helpers. Aim for functions under 20 lines with one clear responsibility.'
            if 'duplicate' in issue_text or 'duplication' in issue_text:
                return 'Extract duplicated logic into a shared utility function. Apply the DRY principle to eliminate maintenance burden.'
            if 'error handling' in issue_text or 'missing_error' in issue_text:
                return 'Add explicit error handling with try/catch. Log errors with context and fail gracefully with a meaningful response.'
            if 'null' in issue_text or 'undefined' in issue_text:
                return 'Add null/undefined guards before accessing properties. Use optional chaining (?.) and nullish coalescing (??) where appropriate.'
            if 'async' in issue_text or 'promise' in issue_text:
                return 'Ensure all async operations are awaited and wrapped in error handling. Avoid unhandled promise rejections.'
            if 'deprecated' in issue_text:
                return 'Replace the deprecated API with the recommended modern alternative. Check the library migration guide for the correct replacement.'
            if 'naming' in issue_text:
                return 'Follow consistent naming conventions (camelCase for variables/functions, PascalCase for classes). Use intention-revealing names.'
            if 'import' in issue_text or 'dependency' in issue_text:
                return 'Remove unused imports and avoid wildcard imports. Ensure all dependencies are explicitly declared.'
            return 'Extract shared logic into helper functions, add meaningful names, and enforce lint rules to prevent this pattern recurring.'

        return 'Apply least-privilege and input validation, then add regression tests to ensure this issue does not recur.'

    def _to_ui_issue(self, issue: Any) -> Dict[str, Any]:
        issue_type = self._issue_attr(issue, 'type', 'issue')
        severity = self._effective_severity(issue)
        file_path = self._issue_attr(issue, 'file_path', '')
        line_number = self._issue_attr(issue, 'line_number', 0)
        code_snippet = self._issue_attr(issue, 'code_snippet', '')
        tool_message = self._issue_attr(issue, 'tool_message', '')
        explanation = self._issue_attr(issue, 'explanation')
        fix_suggestion = self._issue_attr(issue, 'fix_suggestion')
        category = self._issue_attr(issue, 'category', 'general')
        agent_name = self._issue_attr(issue, 'agent_name', '')
        rule_id = self._issue_attr(issue, 'rule_id', '')
        contextual_severity = self._issue_attr(issue, 'contextual_severity')
        learning_resources = self._issue_attr(issue, 'learning_resources', []) or []
        verification_status = self._issue_attr(issue, 'verification_status')
        verification_confidence = self._issue_attr(issue, 'verification_confidence')
        verification_reason = self._issue_attr(issue, 'verification_reason')
        verification_evidence = self._issue_attr(issue, 'verification_evidence', []) or []

        # Extract TC/SC/optimization from metadata if present
        metadata = self._issue_attr(issue, 'metadata', {}) or {}
        time_complexity = metadata.get('time_complexity', '')
        space_complexity = metadata.get('space_complexity', '')
        optimization_hint = metadata.get('optimization_hint', '')

        title = str(issue_type).replace('_', ' ').title()
        # strip_markdown: LLM explanation may contain **bold** / *italic* markers
        description = strip_markdown(explanation) if explanation else (tool_message or "Issue detected")

        # Append complexity info to description if available
        if time_complexity or space_complexity:
            complexity_note = []
            if time_complexity:
                complexity_note.append(f"TC: {time_complexity}")
            if space_complexity:
                complexity_note.append(f"SC: {space_complexity}")
            description += f" [{', '.join(complexity_note)}]"

        # Use fix_suggestion as plain-text guidance ONLY if it's not a code snippet.
        # SecurityAgent stores code in fix_suggestion; route that to ai_code_change only.
        text_fix = (strip_markdown(fix_suggestion) if fix_suggestion and not self._is_code_snippet(fix_suggestion) else None)
        effective_recommendation = text_fix or optimization_hint or None
        ai_fix_suggestion = effective_recommendation or self._generate_ai_fix_suggestion(
            issue_type=issue_type,
            category=category,
            tool_message=tool_message,
        )

        # Concrete code-level change snippet (separate from plain-language guidance)
        explicit_code_change = self._issue_attr(issue, 'ai_code_change')
        ai_code_change = explicit_code_change or self._normalize_ai_code_change(
            fix_suggestion=fix_suggestion or optimization_hint or '',
            issue_type=issue_type,
            category=category,
            tool_message=tool_message,
        )

        return {
            # UI-friendly fields
            'title': title,
            'severity': severity,
            'category': category,
            'file': file_path,
            'line': line_number,
            'description': description,
            'recommendation': effective_recommendation,
            'suggestion': effective_recommendation,
            'ai_fix_suggestion': ai_fix_suggestion,
            'ai_code_change': ai_code_change,
            'code_snippet': code_snippet,
            'agent': agent_name,
            'rule_id': rule_id or "",
            'llm_enhanced': self._is_llm_enhanced(issue),
            'learning_resources': learning_resources,
            # Complexity & design pattern fields
            'time_complexity': time_complexity,
            'space_complexity': space_complexity,
            'optimization_hint': optimization_hint,
            # Backward-compatible/raw fields for existing consumers (PDF)
            'type': issue_type,
            'file_path': file_path,
            'line_number': line_number,
            'tool_message': tool_message,
            'agent_name': agent_name,
            'fix_suggestion': fix_suggestion,
            'explanation': explanation,
            'contextual_severity': contextual_severity,
            # Tier 4 — verification
            'verification_status': verification_status,
            'verification_confidence': verification_confidence,
            'verification_reason': verification_reason,
            'verification_evidence': verification_evidence,
        }

    def _build_suggestions(self, issues: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        severity_score = {'CRITICAL': 4, 'HIGH': 3, 'MEDIUM': 2, 'LOW': 1}
        ranked = sorted(
            issues,
            key=lambda issue: severity_score.get(issue.get('severity', 'LOW'), 1),
            reverse=True
        )

        suggestions = []
        seen = set()

        for issue in ranked:
            suggestion = (issue.get('recommendation') or issue.get('ai_fix_suggestion') or '').strip()
            if not suggestion:
                continue
            if not issue.get('recommendation') and issue.get('ai_fix_suggestion'):
                print(f"[WARN] ai_suggestion fallback: {issue.get('rule_id', '')} "
                      f"({issue.get('type', '')})")

            signature = (issue.get('category'), issue.get('severity'), suggestion[:160])
            if signature in seen:
                continue
            seen.add(signature)

            suggestions.append({
                'title': issue.get('title', 'Suggested improvement'),
                'severity': issue.get('severity', 'MEDIUM'),
                'category': issue.get('category', 'general'),
                'file': issue.get('file', ''),
                'line': issue.get('line', 0),
                'suggestion': suggestion,
                'time_complexity': issue.get('time_complexity', ''),
                'space_complexity': issue.get('space_complexity', ''),
            })

            if len(suggestions) >= MAX_SUGGESTIONS:
                break

        if not suggestions:
            total = self.stats.get('total_issues', 0)
            if total == 0:
                return [{
                    'title': 'No immediate changes required',
                    'severity': 'LOW',
                    'category': 'general',
                    'file': '',
                    'line': 0,
                    'suggestion': 'No issues were detected. Continue enforcing quality checks in CI/CD.'
                }]
            return [{
                'title': 'Prioritize critical and high severity issues',
                'severity': 'HIGH',
                'category': 'general',
                'file': '',
                'line': 0,
                'suggestion': 'Address critical/high findings first, then iterate through medium and low issues.'
            }]

        return suggestions
    
    def generate_html_report(self, output_file: str):
        """
        Generate HTML report (Future implementation)
        
        Args:
            output_file: Path to save HTML report
        """
        # TODO: Implement HTML report generation
        pass
    
    def get_file_rankings(self) -> List[Dict[str, Any]]:
        """
        Get files ranked by number of issues
        
        Returns:
            List of dictionaries with file info and issue counts
        """
        file_issues = defaultdict(list)
        
        for issue in self.all_issues:
            file_issues[issue.file_path].append(issue)
        
        rankings = []
        for file_path, issues in file_issues.items():
            rel_path = Path(file_path).relative_to(self.repo_path)
            rankings.append({
                'file': str(rel_path),
                'total_issues': len(issues),
                'critical': len([i for i in issues if i.severity == 'CRITICAL']),
                'high': len([i for i in issues if i.severity == 'HIGH']),
                'medium': len([i for i in issues if i.severity == 'MEDIUM']),
                'low': len([i for i in issues if i.severity == 'LOW'])
            })
        
        # Sort by total issues, then by critical
        rankings.sort(key=lambda x: (x['total_issues'], x['critical']), reverse=True)
        
        return rankings
