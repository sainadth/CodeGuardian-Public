"""
CodeGuardian - Main Entry Point
Multi-Agent Code Review & Security Analysis System
"""

import sys
import os
import argparse
from pathlib import Path
from colorama import init, Fore, Style
from dotenv import load_dotenv

# Set UTF-8 encoding for Windows console
if sys.platform == 'win32':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')

# Load environment variables from .env file
load_dotenv()

# Initialize colorama for colored output
init()

# Add project root to path
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

from agents.security_agent import SecurityAgent
from agents.quality_agent import QualityAgent
from agents.performance_agent import PerformanceAgent
from agents.coverage_agent import TestCoverageAgent
from core.context import ProjectContext
from utils.github_utils import GitHubRepoAnalyzer
from utils.report_generator import ReportGenerator
from llm.groq_client import GroqClient


def print_header():
    """Print CodeGuardian header"""
    print(f"\n{Fore.CYAN}{'=' * 70}")
    print(f"{Fore.CYAN}🔍 CodeGuardian - Multi-Agent Code Review & Security Analysis")
    print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")


def print_issue(issue, index):
    """Print a single issue with formatting"""
    
    # Color code by severity
    severity_colors = {
        'CRITICAL': Fore.RED,
        'HIGH': Fore.YELLOW,
        'MEDIUM': Fore.BLUE,
        'LOW': Fore.GREEN
    }
    
    severity = issue.contextual_severity or issue.severity
    color = severity_colors.get(severity, Fore.WHITE)
    
    print(f"\n{color}{'─' * 70}")
    print(f"{color}Issue #{index + 1}: {severity} - {issue.type}{Style.RESET_ALL}")
    print(f"{color}{'─' * 70}{Style.RESET_ALL}")
    
    print(f"\n📍 Location: {issue.file_path}:{issue.line_number}")
    print(f"🔧 Agent: {issue.agent_name}")
    
    if issue.cwe_id:
        print(f"🏷️  CWE: {issue.cwe_id}")
    
    print(f"\n📋 Issue:")
    print(f"   {issue.tool_message}")
    
    if issue.code_snippet:
        print(f"\n💻 Code:")
        print(f"   {issue.code_snippet[:200]}{'...' if len(issue.code_snippet) > 200 else ''}")
    
    if issue.explanation:
        print(f"\n📖 Explanation:")
        for line in issue.explanation.split('\n'):
            if line.strip():
                print(f"   {line}")
    
    if issue.fix_suggestion:
        print(f"\n✅ Suggested Fix:")
        for line in issue.fix_suggestion.split('\n'):
            print(f"   {line}")
    
    print()


def analyze_file(file_path: str, use_llm: bool = True):
    """Analyze a single file"""
    
    print(f"📁 Analyzing: {file_path}")
    
    # Detect project context
    context = ProjectContext.detect(file_path)
    print(f"🏗️  Project Type: {context.project_type}")
    print(f"🔒 Data Sensitivity: {context.data_sensitivity}")
    print(f"⚠️  Criticality: {context.criticality}")
    print()
    
    # Initialize all agents
    print(f"⚙️  Initializing agents...")
    llm_client = None
    if use_llm:
        try:
            llm_client = GroqClient()
        except Exception as e:
            print(f"⚠️  LLM unavailable, continuing with static analysis only: {e}")
            use_llm = False

    security_agent = SecurityAgent(use_llm=use_llm, llm_client=llm_client)
    quality_agent = QualityAgent(llm_client=llm_client, use_llm=use_llm)
    performance_agent = PerformanceAgent(llm_client=llm_client, use_llm=use_llm)
    coverage_agent = TestCoverageAgent(llm_client=llm_client, use_llm=use_llm)
    
    all_issues = []
    
    # Run Security analysis
    print(f"🔒 Running security analysis...")
    security_results = security_agent.analyze(file_path, context.to_dict())
    all_issues.extend(security_results['issues'])
    
    # Run Quality analysis
    print(f"✨ Running quality analysis...")
    quality_issues = quality_agent.analyze(file_path, context)
    all_issues.extend(quality_issues)
    
    # Run Performance analysis
    print(f"⚡ Running performance analysis...")
    performance_issues = performance_agent.analyze(file_path, context)
    all_issues.extend(performance_issues)
    
    # Run Coverage analysis
    print(f"🧪 Running coverage analysis...")
    coverage_issues = coverage_agent.analyze(file_path, context)
    all_issues.extend(coverage_issues)
    
    print()
    
    # Print results
    issues = all_issues
    
    if not issues:
        print(f"{Fore.GREEN}✅ No issues found!{Style.RESET_ALL}\n")
        return
    
    # Count by category
    security_count = len([i for i in issues if i.category == 'security'])
    quality_count = len([i for i in issues if i.category == 'code_quality'])
    performance_count = len([i for i in issues if i.category == 'performance'])
    testing_count = len([i for i in issues if i.category == 'testing'])
    
    # Summary
    critical = len([i for i in issues if i.severity == 'CRITICAL'])
    high = len([i for i in issues if i.severity == 'HIGH'])
    medium = len([i for i in issues if i.severity == 'MEDIUM'])
    low = len([i for i in issues if i.severity == 'LOW'])
    
    print(f"{Fore.CYAN}📊 Analysis Summary:{Style.RESET_ALL}")
    print(f"   Total Issues: {len(issues)}")
    print(f"   🔒 Security: {security_count} | ✨ Quality: {quality_count} | ⚡ Performance: {performance_count} | 🧪 Testing: {testing_count}")
    print()
    if critical > 0:
        print(f"   {Fore.RED}🔴 CRITICAL: {critical}{Style.RESET_ALL}")
    if high > 0:
        print(f"   {Fore.YELLOW}🟡 HIGH: {high}{Style.RESET_ALL}")
    if medium > 0:
        print(f"   {Fore.BLUE}🔵 MEDIUM: {medium}{Style.RESET_ALL}")
    if low > 0:
        print(f"   {Fore.GREEN}🟢 LOW: {low}{Style.RESET_ALL}")
    
    # Print each issue
    print(f"\n{Fore.CYAN}📋 Detailed Issues:{Style.RESET_ALL}")
    for idx, issue in enumerate(issues):
        print_issue(issue, idx)
    
    print(f"{Fore.CYAN}{'=' * 70}{Style.RESET_ALL}\n")


def analyze_repository(repo_url: str, use_llm: bool = True, max_files: int = None):
    """
    Analyze an entire GitHub repository
    
    Args:
        repo_url: GitHub repository URL
        use_llm: Whether to use LLM for enhanced analysis
        max_files: Optional limit on number of files to analyze
    """
    github_analyzer = GitHubRepoAnalyzer()
    
    try:
        # Clone repository
        repo_path = github_analyzer.clone_repo(repo_url)
        repo_info = GitHubRepoAnalyzer.extract_repo_info(repo_url)
        
        # Find Python files
        python_files = github_analyzer.get_python_files(repo_path)
        
        if not python_files:
            print(f"{Fore.YELLOW}⚠️  No Python files found in repository{Style.RESET_ALL}\n")
            return
        
        # Limit files if specified
        if max_files and len(python_files) > max_files:
            print(f"{Fore.YELLOW}⚠️  Limiting analysis to {max_files} files (found {len(python_files)}){Style.RESET_ALL}\n")
            python_files = python_files[:max_files]
        
        print(f"\n{Fore.CYAN}📊 Analyzing {len(python_files)} Python files...{Style.RESET_ALL}\n")
        
        # Initialize report generator
        report_gen = ReportGenerator(repo_path, repo_info)
        
        llm_client = None
        if use_llm:
            try:
                llm_client = GroqClient()
            except Exception as e:
                print(f"{Fore.YELLOW}⚠️  LLM unavailable, continuing with static analysis only: {e}{Style.RESET_ALL}")
                use_llm = False

        # Analyze each file
        for idx, file_path in enumerate(python_files, 1):
            rel_path = Path(file_path).relative_to(repo_path)
            print(f"{Fore.CYAN}[{idx}/{len(python_files)}] {rel_path}{Style.RESET_ALL}")
            
            try:
                # Detect context
                context = ProjectContext.detect(file_path)
                
                # Initialize agents
                security_agent = SecurityAgent(use_llm=use_llm, llm_client=llm_client)
                quality_agent = QualityAgent(llm_client=llm_client, use_llm=use_llm)
                performance_agent = PerformanceAgent(llm_client=llm_client, use_llm=use_llm)
                coverage_agent = TestCoverageAgent(llm_client=llm_client, use_llm=use_llm)
                
                all_issues = []
                
                # Run all agents
                security_results = security_agent.analyze(file_path, context.to_dict())
                all_issues.extend(security_results['issues'])
                
                quality_issues = quality_agent.analyze(file_path, context)
                all_issues.extend(quality_issues)
                
                performance_issues = performance_agent.analyze(file_path, context)
                all_issues.extend(performance_issues)
                
                coverage_issues = coverage_agent.analyze(file_path, context)
                all_issues.extend(coverage_issues)
                
                # Add to report
                report_gen.add_file_results(file_path, all_issues)
                
                # Print summary for this file
                if all_issues:
                    critical = len([i for i in all_issues if i.severity == 'CRITICAL'])
                    high = len([i for i in all_issues if i.severity == 'HIGH'])
                    medium = len([i for i in all_issues if i.severity == 'MEDIUM'])
                    low = len([i for i in all_issues if i.severity == 'LOW'])
                    
                    issues_str = []
                    if critical: issues_str.append(f"{Fore.RED}{critical}C{Style.RESET_ALL}")
                    if high: issues_str.append(f"{Fore.YELLOW}{high}H{Style.RESET_ALL}")
                    if medium: issues_str.append(f"{Fore.BLUE}{medium}M{Style.RESET_ALL}")
                    if low: issues_str.append(f"{Fore.GREEN}{low}L{Style.RESET_ALL}")
                    
                    print(f"  Issues: {', '.join(issues_str)}")
                else:
                    print(f"  {Fore.GREEN}✅ No issues{Style.RESET_ALL}")
                
            except Exception as e:
                print(f"  {Fore.RED}❌ Error: {e}{Style.RESET_ALL}")
            
            print()
        
        # Generate and display report
        print(f"\n{report_gen.generate_summary()}\n")
        
        # Save JSON report
        output_dir = Path("reports")
        output_dir.mkdir(exist_ok=True)
        json_file = output_dir / f"{repo_info['repo']}_report.json"
        report_gen.generate_json_report(str(json_file))
        
        # Display file rankings
        rankings = report_gen.get_file_rankings()
        if rankings:
            print(f"\n{Fore.CYAN}📋 FILES WITH MOST ISSUES:{Style.RESET_ALL}")
            print("-" * 80)
            for idx, file_info in enumerate(rankings[:10], 1):  # Top 10
                print(f"{idx}. {file_info['file']}")
                print(f"   Total: {file_info['total_issues']} | C:{file_info['critical']} H:{file_info['high']} M:{file_info['medium']} L:{file_info['low']}")
            print()
        
    finally:
        # Cleanup
        print(f"{Fore.CYAN}🧹 Cleaning up...{Style.RESET_ALL}")
        github_analyzer.cleanup()


def main():
    """Main entry point"""
    
    print_header()
    
    # Parse command-line arguments
    parser = argparse.ArgumentParser(
        description='CodeGuardian - Multi-Agent Code Review & Security Analysis',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  Analyze a single file:
    python main.py examples/vulnerable_code.py
    python main.py examples/vulnerable_code.py --no-llm
  
  Analyze a GitHub repository:
    python main.py --repo https://github.com/user/repo
    python main.py --repo https://github.com/user/repo --no-llm
    python main.py --repo https://github.com/user/repo --max-files 50
        """
    )
    
    parser.add_argument(
        'file_or_repo',
        nargs='?',
        help='Path to Python file to analyze (or use --repo for repository)'
    )
    parser.add_argument(
        '--repo',
        type=str,
        help='GitHub repository URL to analyze'
    )
    parser.add_argument(
        '--no-llm',
        action='store_true',
        help='Disable LLM-powered analysis (static analysis only)'
    )
    parser.add_argument(
        '--max-files',
        type=int,
        help='Maximum number of files to analyze in a repository'
    )
    
    args = parser.parse_args()
    
    # Check for .env file
    use_llm = not args.no_llm
    if use_llm and not os.path.exists('.env'):
        print(f"{Fore.YELLOW}⚠️  Warning: .env file not found{Style.RESET_ALL}")
        print(f"   LLM features require GROQ_API_KEY")
        print(f"   Copy .env.example to .env and add your API key")
        print(f"   Get free API key from: https://console.groq.com/keys\n")
        use_llm = False
    
    # Run analysis
    try:
        if args.repo:
            # Repository analysis
            if not GitHubRepoAnalyzer.is_valid_github_url(args.repo):
                print(f"{Fore.RED}❌ Error: Invalid GitHub URL{Style.RESET_ALL}")
                print(f"   Expected format: https://github.com/user/repo\n")
                sys.exit(1)
            
            analyze_repository(args.repo, use_llm=use_llm, max_files=args.max_files)
        
        elif args.file_or_repo:
            # Single file analysis
            file_path = args.file_or_repo
            
            if not os.path.exists(file_path):
                print(f"{Fore.RED}❌ Error: File not found: {file_path}{Style.RESET_ALL}\n")
                sys.exit(1)
            
            analyze_file(file_path, use_llm=use_llm)
        
        else:
            # No arguments provided
            parser.print_help()
            sys.exit(1)
    
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}⚠️  Analysis interrupted by user{Style.RESET_ALL}\n")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}❌ Error during analysis: {e}{Style.RESET_ALL}\n")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
