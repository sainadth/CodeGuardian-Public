# CodeGuardian: A Multi-Agent AI System for Comprehensive Code Review and Security Analysis

## Full Draft – Introduction and Related Works

**Authors:** Sainadth Pagadala, Isha Rakeshkumar Pathak, Suhas Shekhar Deore

**Affiliation:** Department of Computer Science, College of Engineering and Computer Science, Texas A&M University – Corpus Christi

**Course:** COSC 6370 – Advanced Software Engineering (Graduate Capstone Project)

**Team:** Nexus

---

## Abstract

Modern software systems are growing in scale and complexity, making manual code review increasingly insufficient for ensuring security, quality, and performance. Existing automated analysis tools address individual dimensions in isolation, producing fragmented results with high false-positive rates and lacking contextual understanding. In this paper, we present **CodeGuardian**, a multi-agent AI system that coordinates four specialized analysis agents—Security, Code Quality, Performance, and Test Coverage—to deliver comprehensive, context-aware code review. CodeGuardian integrates established static analysis tools (Bandit, Semgrep, Pylint, Radon, Coverage.py) with Large Language Model (LLM)-powered explanations via the Groq API to generate actionable, human-readable recommendations. The system supports 15+ programming languages and provides a production-ready platform featuring a React-based web interface, RESTful API, and GitHub Actions CI/CD integration. We define two primary research questions: (1) How can a multi-agent architecture effectively coordinate specialized code analysis agents to produce comprehensive recommendations? and (2) To what extent does augmenting static analysis with LLM-generated explanations improve the actionability of code review results? This paper presents our introduction and a survey of related work spanning LLM-based vulnerability detection, static analysis, multi-agent systems, and DevSecOps practices.

**Keywords:** multi-agent systems, code review, static analysis, security vulnerability detection, large language models, DevSecOps, software quality assurance

---

## 1. Introduction

### 1.1 Motivation: The Growing Software Security Crisis

Software systems have become the backbone of modern society, powering critical infrastructure in healthcare, finance, transportation, and communication. As these systems grow in scale and complexity—with modern applications often comprising millions of lines of code written in multiple programming languages—ensuring their security, quality, and reliability has emerged as one of the most pressing challenges in software engineering. The software industry has witnessed an exponential increase in both the volume of code being produced and the sophistication of threats targeting that code. In 2024 alone, over 40,000 Common Vulnerabilities and Exposures (CVEs) were publicly reported, representing a continued upward trend that shows no signs of abating. This growth reflects not only the increasing attack surface of modern software but also the improved capabilities of security researchers and automated tools to identify previously unknown vulnerabilities.

The financial consequences of failing to address software vulnerabilities are severe and far-reaching. According to IBM's 2023 Cost of a Data Breach Report, the average cost of a data breach reached $4.45 million, a figure that encompasses direct costs such as incident response and customer notification, as well as indirect costs including reputational damage, customer churn, and regulatory penalties. The report further noted that organizations required an average of 200 days to identify and contain critical vulnerabilities, during which time attackers could exfiltrate sensitive data, establish persistent access, or cause widespread damage. These statistics underscore the urgency of developing more effective approaches to code analysis that can identify vulnerabilities earlier in the software development lifecycle, when remediation is significantly less costly.

The challenge is compounded by the accelerating pace of software development. The adoption of agile methodologies and DevOps practices has dramatically increased the velocity of code delivery, with many organizations deploying code multiple times per day through continuous integration and continuous deployment (CI/CD) pipelines. While these practices have improved the speed and responsiveness of software teams, they have also created a widening gap between the volume of code being produced and the capacity to thoroughly review it. Code reviews, traditionally performed by senior developers, are a well-established mechanism for catching bugs, security flaws, and design issues. However, studies consistently show that manual code reviews consume 20–40% of total development time, and even experienced reviewers miss up to 60% of security vulnerabilities during manual inspection. This inefficiency creates a critical bottleneck in the development pipeline, forcing teams to choose between shipping quickly and shipping securely.

### 1.2 Limitations of Existing Approaches

Automated code analysis tools have emerged to address the gap left by manual reviews, but they suffer from significant limitations that have prevented them from fully replacing human oversight. These limitations can be categorized into three broad areas: fragmented analysis, high false-positive rates, and lack of contextual understanding.

**Fragmented Analysis.** Traditional static analysis tools such as Bandit, Pylint, Semgrep, ESLint, and Radon each address a specific dimension of code quality—security vulnerabilities, coding style violations, pattern-based bug detection, JavaScript issues, or complexity metrics, respectively. However, these tools operate in complete isolation from one another. A security analyzer may flag a vulnerability without considering its performance implications, while a quality checker may suggest a refactoring that inadvertently introduces security risks. A performance tool may recommend caching that creates race condition vulnerabilities. This fragmented approach forces developers to run multiple tools independently, manually cross-reference their outputs, and resolve conflicting recommendations without systematic guidance. The cognitive burden of synthesizing findings from disparate tools is substantial and often leads to important issues being overlooked or deprioritized.

**High False-Positive Rates.** Static analysis tools are well-documented to produce high false-positive rates, often ranging from 30% to 50%. This means that for every two genuine issues flagged, at least one alarm is spurious. Research by Habib and Pradel (2018) found that some static bug detectors identified only 2–20% of known bugs while simultaneously producing numerous false positives. The consequences of high false-positive rates are well-studied: developers experience "alert fatigue," gradually learning to dismiss or ignore tool warnings entirely at the cost of also dismissing legitimate security concerns. Johnson et al. (2013) found that excessive false positives were the single most-cited reason for developers abandoning static analysis tools.

**Lack of Contextual Understanding.** Perhaps the most fundamental limitation of traditional static analysis is its inability to understand the context in which code operates. A hardcoded credential in a production authentication system represents a critical security vulnerability, while the same pattern in a local development configuration file may be perfectly acceptable. Traditional tools assign fixed severity ratings based on the pattern detected, without considering the project type, deployment context, or business criticality of the code under review. This one-size-fits-all approach results in misaligned priorities—critical issues in high-stakes applications (medical software, financial systems) receive the same severity as trivial issues in internal tools or prototypes.

### 1.3 The Promise and Peril of Large Language Models

The advent of Large Language Models (LLMs) has opened transformative new possibilities for intelligent code analysis. Models such as GPT-4, Code Llama, Claude, and LLaMA 3.1 have demonstrated remarkable capabilities in understanding code semantics, detecting subtle vulnerabilities, and generating human-readable explanations and fix suggestions. These models can analyze code in ways that traditional pattern-matching tools cannot: they understand naming conventions, infer intent, recognize design patterns, and explain issues in natural language that developers can immediately understand and act upon.

Research by Pearce et al. (2023) demonstrated that LLMs could successfully repair certain categories of security vulnerabilities through zero-shot prompting, while Li et al. (2024) showed that LLMs performed particularly well in vulnerability detection when provided with contextual information about the codebase. Ye et al. (2024) conducted a systematic evaluation confirming that LLMs exhibit strong capabilities in code understanding and analysis tasks, though their performance varies significantly across programming languages and task types.

However, LLM-based approaches present their own significant challenges. First, LLMs are prone to hallucination—generating plausible but incorrect analysis results with high confidence. A model may fabricate vulnerability classifications, suggest fixes that introduce new bugs, or provide explanations that sound authoritative but are factually wrong. Second, LLMs lack the deterministic precision of rule-based static analyzers; running the same query twice may produce different results. Third, most existing research treats LLMs as standalone analysis tools, using them for both detection and explanation, which maximizes exposure to hallucination risks. Finally, the computational cost and latency of LLM inference—particularly for large models—presents practical challenges for integration into real-time development workflows.

### 1.4 Multi-Agent Systems: A New Paradigm

In parallel with LLM advances, multi-agent systems have emerged as a promising paradigm in software engineering. Systems like ChatDev (Qian et al., 2024) and MetaGPT (Hong et al., 2024) have demonstrated that coordinating multiple specialized AI agents—each with defined roles and expertise—can produce outcomes superior to single-agent approaches. The multi-agent paradigm offers several advantages: specialization allows each agent to develop deep expertise in a specific domain, parallel execution enables simultaneous analysis across multiple dimensions, and inter-agent communication enables the detection and resolution of conflicting recommendations.

Du et al. (2024) demonstrated that multi-agent debate significantly improves the factual accuracy and reasoning quality of LLM outputs compared to single-agent systems. By having multiple agents independently analyze a problem and then engage in structured debate, errors and hallucinations are substantially reduced. This finding has profound implications for code analysis, where accuracy is paramount and false positives are a major obstacle to adoption.

However, existing multi-agent systems in software engineering have primarily focused on code *generation* rather than code *review and analysis*. ChatDev builds software through agent collaboration; MetaGPT manages software projects through role-based agents. Neither applies the multi-agent paradigm to the critical task of comprehensive code quality assurance, leaving a significant gap in the literature and a compelling opportunity for innovation.

### 1.5 CodeGuardian: Our Approach

To address the limitations identified above, we present **CodeGuardian**, a multi-agent AI system that coordinates four specialized analysis agents to deliver comprehensive, context-aware code review. CodeGuardian's key innovation lies in its **hybrid architecture** that combines the deterministic precision of established static analysis tools with the contextual understanding and explanation capabilities of Large Language Models.

The system is organized around four specialist agents, each equipped with domain-specific static analysis tools:

1. **Security Agent:** Employs Bandit (for Python-specific security analysis) and Semgrep (for multi-language pattern matching) to detect vulnerabilities including SQL injection, cross-site scripting (XSS), command injection, hardcoded credentials, and other OWASP Top 10 categories.

2. **Code Quality Agent:** Leverages Pylint (for Python) and ESLint (for JavaScript/TypeScript) to identify code smells, style violations, maintainability issues, and deviations from established best practices.

3. **Performance Agent:** Utilizes Radon for cyclomatic complexity analysis and maintainability index calculation, identifying overly complex functions, performance bottlenecks, and code that is difficult to maintain.

4. **Test Coverage Agent:** Integrates Coverage.py to identify untested code paths, missing test files, and gaps in test coverage that could harbor undetected bugs.

Each agent's static analysis findings are augmented with LLM-generated explanations via the Groq API, which provides free-tier access to LLaMA 3.1 (70B parameters) with fast inference times (~500ms per request). The LLM generates human-readable explanations of each issue, provides context-aware severity assessments, and suggests actionable fixes—addressing the key barriers to developer adoption identified by Johnson et al. (2013).

CodeGuardian supports analysis of 15+ programming languages, including Python, JavaScript, TypeScript, Java, Go, Rust, C/C++, Ruby, PHP, C#, Kotlin, Swift, and Scala. The system is production-ready, offering a React-based web interface, a FastAPI backend with RESTful API, and GitHub Actions CI/CD integration for seamless workflow adoption.

### 1.6 Research Questions

To guide our work, we define the following research questions:

**RQ1:** How can a multi-agent architecture effectively coordinate specialized code analysis agents to produce comprehensive, conflict-aware recommendations across security, quality, performance, and testing dimensions?

This question addresses the core architectural challenge of CodeGuardian: designing a system where multiple agents with different expertise can operate efficiently, avoid redundant work, and produce a unified set of recommendations that accounts for potential conflicts between competing quality concerns (e.g., security hardening vs. performance optimization).

**RQ2:** To what extent does augmenting static analysis findings with LLM-generated explanations improve the actionability and developer comprehension of code review results compared to traditional static analysis tools alone?

This question evaluates the value added by CodeGuardian's hybrid approach. While static analysis tools provide precise detection, their output is often cryptic and difficult for developers to interpret. By augmenting findings with natural language explanations and fix suggestions, CodeGuardian aims to significantly improve the rate at which developers understand and act on identified issues.

**RQ3:** How does context-aware severity assessment—adjusting priorities based on project type and criticality—impact the relevance of generated code review recommendations?

This question examines CodeGuardian's context detection module, which identifies the project type (web application, medical system, financial tool, etc.) and adjusts severity ratings accordingly. A SQL injection vulnerability in a public-facing web application should receive higher priority than the same vulnerability in an internal development tool. We investigate whether this context-awareness improves the relevance and perceived value of CodeGuardian's recommendations.

### 1.7 Contributions

The key contributions of this work are as follows:

1. **Multi-agent system architecture for code review:** We design and implement an orchestrated multi-agent system with four specialized analysis agents (Security, Quality, Performance, and Test Coverage), each equipped with domain-specific static analysis tools. The architecture enables parallel analysis, cross-dimensional conflict detection, and unified report generation.

2. **Hybrid analysis methodology:** We propose a novel methodology that combines established static analysis tools (Bandit, Semgrep, Pylint, Radon, Coverage.py) with free-tier LLM capabilities (Groq API with LLaMA 3.1) for generating context-aware, human-readable explanations and fix suggestions. This hybrid approach harnesses the deterministic precision of static analyzers while leveraging LLM strengths for contextual understanding.

3. **Multi-language support:** CodeGuardian supports analysis of 15+ programming languages through Multi-language static analysis tools, particularly Semgrep's rule-based pattern matching, enabling analysis of diverse real-world codebases that span multiple language ecosystems.

4. **Production-ready platform:** We deliver a complete, deployable platform with a React-based web interface, FastAPI backend, and GitHub Actions CI/CD integration, bridging the gap between academic research prototypes and practically usable tools. The system is designed for zero-cost operation, making it accessible to individual developers, open-source projects, and small teams.

### 1.8 Paper Organization

The remainder of this paper is organized as follows. Section 2 presents a comprehensive survey of related work spanning LLM-based code analysis, static analysis tools, multi-agent systems for software engineering, and DevSecOps practices. Subsequent parts of this capstone project will detail our system design and methodology (Part 2), implementation details and experimental evaluation (Part 3), and conclusions with future work directions (Part 4).

---

## 2. Related Works

In this section, we review existing research relevant to CodeGuardian's design and objectives. We organize our review into four thematic areas: (1) LLM-based code analysis and vulnerability detection, (2) static analysis tools and automated code review, (3) multi-agent systems for software engineering, and (4) DevSecOps and practical security integration. For each reviewed work, we summarize the approach, identify similarities with CodeGuardian's intended methodology (pros), and highlight key differences and limitations (cons) in accordance with comparative analysis best practices.

### 2.1 LLM-Based Code Analysis and Vulnerability Detection

The application of Large Language Models to software security and code analysis has grown significantly in recent years, driven by the remarkable capabilities these models demonstrate in understanding code semantics, detecting patterns, and generating natural language explanations.

#### Paper 1: Pearce et al. (2023) – Zero-Shot Vulnerability Repair with LLMs

Pearce, H., Tan, B., Ahmad, B., Karri, R., & Dolan-Gavitt, B. (2023). Examining Zero-Shot Vulnerability Repair with Large Language Models. In *Proceedings of the 2023 IEEE Symposium on Security and Privacy (S&P)*, pages 2339–2356.

Pearce et al. conducted a comprehensive evaluation of LLMs in zero-shot vulnerability repair, assessing whether models such as GPT-3.5, GPT-4, and Code Llama could automatically fix security vulnerabilities without task-specific fine-tuning. Their study covered multiple vulnerability types from the Common Weakness Enumeration (CWE) taxonomy, including buffer overflows (CWE-120), injection flaws (CWE-89), authentication bypasses (CWE-287), and cross-site scripting (CWE-79). The authors designed a benchmark consisting of real-world vulnerable code snippets paired with known fixes and evaluated the models' ability to generate correct repairs using only the vulnerable code and a brief description of the vulnerability type as input.

Their findings revealed several important insights. First, LLM repair success rates varied dramatically across vulnerability types—some categories (e.g., simple injection flaws) were repaired successfully in 60–80% of cases, while others (e.g., complex memory safety issues) achieved less than 20% success. Second, the quality of the repair prompt significantly influenced outcomes, with more specific vulnerability descriptions yielding better repairs. Third, larger models generally outperformed smaller ones, but with diminishing returns beyond a certain scale. Fourth, the models occasionally introduced new vulnerabilities while attempting repairs, highlighting the risks of unsupervised LLM-based code modification.

**Similarities (Pros):** CodeGuardian shares the goal of leveraging LLMs for security-related code analysis, particularly in generating explanations and fix suggestions for detected vulnerabilities. Both approaches recognize the value of LLMs in providing human-readable remediation guidance that goes beyond the terse output of traditional static analyzers.

**Differences (Cons):** Unlike Pearce et al.'s approach, which relies solely on LLMs for both detection and repair, CodeGuardian employs a hybrid strategy where static analysis tools (Bandit, Semgrep) handle deterministic vulnerability detection while LLMs are used exclusively for augmenting findings with contextual explanations. This design choice specifically mitigates the hallucination and new-vulnerability-introduction risks that Pearce et al. documented. Furthermore, their work does not address multi-dimensional analysis across quality, performance, and testing concerns.

#### Paper 2: Thapa et al. (2022) – Transformer-Based Vulnerability Detection

Thapa, C., Jang, S. I., Ahmed, M. E., Camtepe, S., Pieprzyk, J., & Nepal, S. (2022). Transformer-Based Language Models for Software Vulnerability Detection. In *Proceedings of the 38th Annual Computer Security Applications Conference (ACSAC)*, pages 481–496.

Thapa et al. investigated the application of transformer-based language models, including CodeBERT, RoBERTa, and GPT-2, for binary vulnerability classification in source code. Their approach involved fine-tuning these pre-trained models on two large-scale datasets of vulnerable and non-vulnerable C/C++ functions: the Draper dataset (containing approximately 1.27 million functions) and a curated NIST SARD dataset. The models were trained to classify each function as either vulnerable or clean, achieving state-of-the-art precision and recall metrics that surpassed traditional machine learning baselines (SVM, Random Forest) and earlier deep learning approaches (BiLSTM, TextCNN).

The study made several important contributions to the field. It demonstrated that transformer architectures could capture complex code semantics—such as data flow dependencies, control flow patterns, and variable relationships—beyond the capabilities of traditional pattern-matching tools. The authors also showed that pre-training on large code corpora (as in CodeBERT) provided significant advantages for vulnerability classification, even with relatively small fine-tuning datasets. However, they noted that model performance degraded significantly on vulnerability types underrepresented in the training data, and that the binary classification approach (vulnerable vs. not vulnerable) lacked the granularity needed for practical application.

**Similarities (Pros):** CodeGuardian's use of LLMs for code understanding shares a similar motivation of leveraging deep learning to enhance code analysis beyond traditional pattern matching. Both approaches recognize that understanding code semantics is essential for effective vulnerability detection.

**Differences (Cons):** Thapa et al.'s approach requires substantial labeled training data for fine-tuning, making it dependent on the availability of vulnerability datasets for each target language. CodeGuardian uses off-the-shelf LLMs (LLaMA 3.1 via Groq) in a zero-shot or few-shot configuration, eliminating the need for labeled vulnerability datasets. Furthermore, their work focuses exclusively on binary vulnerability classification in C/C++ without providing multi-dimensional analysis (quality, performance, testing) or multi-language support, both of which are core features of CodeGuardian.

#### Paper 3: Li et al. (2024) – LLMs for Vulnerability Detection and Repair

Li, H., Hao, Y., Zhai, Y., & Qian, Z. (2024). Enhancing Code Security with Large Language Models: A Study on Vulnerability Detection and Repair. In *Proceedings of the 46th International Conference on Software Engineering (ICSE)*, pages 1–12.

Li et al. presented a comprehensive study on leveraging LLMs for both vulnerability detection and automated repair, evaluating multiple models including GPT-4, Code Llama, and StarCoder across a diverse set of real-world vulnerability benchmarks. A distinguishing feature of their work was the investigation of context-enhanced prompting: they found that providing LLMs with additional contextual information about the codebase—such as function call graphs, data flow diagrams, and dependency relationships—significantly improved detection and repair accuracy compared to analyzing code snippets in isolation.

Their study revealed that LLMs achieved their highest performance on vulnerabilities involving clear semantic patterns (e.g., SQL injection, path traversal) and their lowest performance on vulnerabilities requiring deep understanding of application-specific logic or complex state. The authors also found that combining detection and repair in a single pipeline introduced error propagation: false positive detections led to unnecessary repairs that sometimes introduced new bugs. They recommended separating detection and repair into distinct stages with human validation between them.

**Similarities (Pros):** CodeGuardian adopts a similar philosophy of providing context to the LLM through its context detection module, which identifies project type, file purpose, criticality level, and related configuration before generating explanations. Both approaches recognize the critical importance of contextual information for accurate code analysis.

**Differences (Cons):** Li et al.'s system operates as a single monolithic agent, processing all analysis through a single LLM pipeline. CodeGuardian distributes analysis across four specialized agents, each with domain-specific tools and expertise, enabling more focused and accurate analysis in each quality dimension. Furthermore, Li et al.'s approach uses the LLM for primary detection, while CodeGuardian uses static analysis tools for detection and reserves the LLM for explanation and suggestion generation—a design that specifically addresses the error propagation concern raised in the paper.

#### Paper 4: Ye et al. (2024) – Systematic Evaluation of LLMs for Code

Ye, X., Shen, H., Wang, X., Zhang, T., & Su, Z. (2024). Large Language Models for Code: A Systematic Evaluation. In *Proceedings of the 46th International Conference on Software Engineering (ICSE)*, pages 1–12.

Ye et al. conducted a systematic and comprehensive evaluation of large language models for code-related tasks, establishing one of the most thorough benchmarking studies in the field. Their evaluation covered multiple dimensions: code understanding (comprehension, summarization), code generation (function synthesis, completion), code analysis (bug detection, vulnerability identification), and code transformation (refactoring, translation). They evaluated models including GPT-4, Code Llama, StarCoder, WizardCoder, and Phind-CodeLlama across standardized benchmarks such as HumanEval, MBPP, and custom vulnerability detection datasets.

Their findings revealed significant variation in LLM capabilities across different tasks and programming languages. Models excelled at code generation and completion tasks but showed weaker performance in analysis tasks requiring precise semantic understanding. Notably, they found that prompting strategy had a dramatic impact on performance—chain-of-thought prompting improved analysis accuracy by 15–30% across all models—and that model size was a less reliable predictor of performance than the quality of pre-training data and fine-tuning methodology. The study also highlighted the importance of careful evaluation methodology, as small changes in benchmark design could significantly affect reported performance metrics.

**Similarities (Pros):** This work provides important empirical evidence supporting CodeGuardian's architectural decision to use LLMs as an augmentation layer rather than the primary analysis engine. The finding that LLMs perform better on generation than analysis tasks validates our design choice of relying on static analysis tools for detection.

**Differences (Cons):** While Ye et al. focused on benchmarking LLM capabilities across general code tasks, CodeGuardian applies these insights in a practical, end-to-end system that pairs LLM strengths (contextual understanding, explanation generation) with static analysis strengths (deterministic detection, known-pattern matching). Their work is evaluative and diagnostic, whereas CodeGuardian implements a concrete solution architecture.

### 2.2 Static Analysis Tools and Automated Code Review

Static analysis has been a cornerstone of automated software quality assurance for decades, with tools ranging from simple linters to sophisticated interprocedural analyzers. This body of research provides critical context for understanding both the strengths CodeGuardian builds upon and the limitations it seeks to overcome.

#### Paper 5: Sadowski et al. (2018) – Static Analysis at Google

Sadowski, C., Aftandilian, E., Eagle, A., Miller-Cushon, L., & Jaspan, C. (2018). Lessons from Building Static Analysis Tools at Google. *Communications of the ACM*, 61(4), 58–66.

Sadowski et al. documented the comprehensive lessons learned from building and deploying static analysis tools at Google over the course of nearly a decade, providing invaluable insights into the practical challenges of large-scale automated code review. Their paper described the evolution from standalone analysis tools (like FindBugs) to deeply integrated analysis checks embedded within Google's code review infrastructure (Tricorder). This evolution was driven by a fundamental insight: the utility of static analysis is determined not just by the accuracy of its findings but by when and how those findings are presented to developers.

Their key findings include several principles that have become foundational in the field. First, low false-positive rates are essential for developer adoption—Google found that tools with false-positive rates above 10% were routinely ignored or disabled by developers. Second, analysis results must be actionable and context-specific, providing not just the problem but a clear path to resolution. Third, integrating analysis into the developer's existing workflow (specifically, the code review process) dramatically increased engagement compared to separate analysis reports. Fourth, allowing developers to dismiss false positives and feeding those dismissals back into the analysis improved accuracy over time.

**Similarities (Pros):** CodeGuardian aligns closely with these principles. The system prioritizes actionable findings by augmenting static analysis results with LLM-generated explanations and fix suggestions, directly addressing the need for context-specific, actionable results. CodeGuardian's GitHub Actions CI/CD integration embeds analysis into the developer's existing workflow, following Google's finding that workflow integration is critical for adoption.

**Differences (Cons):** While Google's approach was optimized for a single organization's internal toolchain—with access to proprietary code history, developer profiles, and institutional knowledge—CodeGuardian is designed as a general-purpose, open-source platform suitable for diverse development teams and technology stacks. Google's system was built by a team of dozens of engineers over nearly a decade with substantial resources, whereas CodeGuardian achieves similar goals through the novel combination of existing open-source tools with LLM-powered augmentation.

#### Paper 6: Habib and Pradel (2018) – Effectiveness of Static Bug Detectors

Habib, A., & Pradel, M. (2018). How Many of All Bugs Do We Find? A Study of Static Bug Detectors. In *Proceedings of the 33rd ACM/IEEE International Conference on Automated Software Engineering (ASE)*, pages 317–328.

Habib and Pradel conducted a rigorous empirical study evaluating the effectiveness of popular static bug detectors—including FindBugs, SpotBugs, Error Prone, and Infer—against the Defects4J ground-truth dataset of 395 real bugs from 17 open-source Java projects. Unlike previous evaluations that assessed tools against synthetic or curated vulnerability datasets, this study measured performance against bugs that had actually been found and fixed by real developers in production codebases, providing a more realistic assessment of practical effectiveness.

Their findings were sobering for the static analysis community. The evaluated tools collectively detected only 2–20% of known real bugs, with individual tools detecting even fewer. The detection rates varied dramatically across bug categories: null pointer dereferences and resource leaks were detected at relatively high rates, while logic errors, concurrency bugs, and algorithmic mistakes were almost entirely missed. The study also documented significant overlap between tools—many of the bugs detected by one tool were also detected by others—suggesting that simply running more tools does not proportionally increase coverage. However, the overlap was not complete, indicating that multi-tool strategies could yield incremental benefits.

**Similarities (Pros):** This study provides critical motivation for CodeGuardian's multi-tool integration approach. By combining multiple static analysis tools—Bandit for Python security, Semgrep for multi-language pattern matching, Pylint for code quality, and Radon for complexity analysis—CodeGuardian aims to increase overall detection coverage beyond what any single tool can achieve, following the finding that multi-tool approaches provide incremental coverage gains.

**Differences (Cons):** Habib and Pradel's work focuses on quantifying the detection gap without proposing solutions for intelligent multi-tool integration. Their study examines tools in isolation and measures aggregate coverage, but does not address the challenge of reconciling conflicting findings from different tools or presenting unified results to developers. CodeGuardian not only combines multiple tools but also provides an agent-based coordination framework with LLM-powered explanations to make the aggregated findings coherent and actionable.

#### Paper 7: Johnson et al. (2013) – Why Developers Don't Use Static Analysis

Johnson, B., Song, Y., Murphy-Hill, E., & Bowdidge, R. (2013). Why Don't Software Developers Use Static Analysis Tools to Find Bugs? In *Proceedings of the 35th International Conference on Software Engineering (ICSE)*, pages 672–681.

Johnson et al. conducted a mixed-methods study combining surveys and interviews with 20 professional developers to understand the barriers that prevent the adoption of static analysis tools. Their work was motivated by a paradox: despite the availability of numerous capable static analysis tools, many development teams either do not use them at all or use them inconsistently. The study provides essential empirical evidence for understanding the gap between tool capability and actual adoption—a gap that CodeGuardian explicitly aims to bridge.

The study identified five primary barriers to adoption: (1) *Excessive false positives* (cited by 85% of participants), which erode developer trust and lead to wholesale dismissal of tool output; (2) *Lack of meaningful explanations* (cited by 70%), as tools often report issues using cryptic identifiers or jargon that developers struggle to interpret; (3) *Poor workflow integration* (cited by 65%), requiring developers to run separate tools and context-switch between analysis and development environments; (4) *Difficulty understanding and acting on output* (cited by 60%), with tool reports providing insufficient guidance on how to actually fix identified issues; and (5) *Overhead of configuration* (cited by 45%), with tools requiring extensive setup before producing useful results for a specific codebase.

**Similarities (Pros):** CodeGuardian directly addresses every barrier identified in this foundational study. LLM-generated explanations tackle the lack of meaningful explanations and the difficulty of understanding tool output. The web interface and GitHub Actions integration address poor workflow integration. Context-aware severity assessment and multi-agent coordination aim to reduce false-positive burden. And the system's support for multiple languages and automatic project type detection minimizes configuration overhead.

**Differences (Cons):** Johnson et al.'s work is diagnostic rather than prescriptive—it identifies problems without proposing specific technical solutions. CodeGuardian implements concrete solutions for each identified barrier, though the effectiveness of these solutions remains to be empirically validated through developer studies (planned for later project phases). Furthermore, the study was conducted in 2013 before the advent of modern LLMs, so it does not consider the possibility of using AI for explanation generation.

#### Paper 8: Guo et al. (2025) – RepoAudit: Autonomous Code Auditing

Guo, W., Wang, Y., Xu, Z., Su, Y., & Zhang, T. (2025). RepoAudit: An Autonomous LLM-Agent for Repository-Level Code Auditing. *arXiv preprint arXiv:2501.02579*.

Guo et al. introduced RepoAudit, an autonomous LLM-agent system for repository-level code auditing that represents one of the most closely related systems to CodeGuardian in the current literature. RepoAudit uses an LLM agent to autonomously navigate repository structures, identify relevant files, understand code relationships, and generate comprehensive security audit reports. The system is notable for its agentic approach: rather than analyzing individual files in isolation, it understands the repository's architecture, follows import chains, traces data flow across files, and produces security findings that account for inter-file interactions.

RepoAudit demonstrated remarkable capability in understanding complex codebases, identifying subtle vulnerabilities that traditional static analyzers miss—particularly those involving multi-file interactions, complex data flow patterns, and framework-specific security patterns. The system also showed strong performance in generating narrative audit reports that explain findings in context, making them more accessible to developers and security teams than traditional tool output.

**Similarities (Pros):** CodeGuardian shares RepoAudit's goal of repository-level analysis with AI-powered agents. Both systems support GitHub repository analysis, produce comprehensive reports, and leverage LLM capabilities for generating human-readable audit findings. CodeGuardian's GitHub repository cloning and analysis feature was designed with similar goals.

**Differences (Cons):** RepoAudit operates as a single, general-purpose LLM agent that handles all analysis through one unified model. This architecture limits the depth of analysis possible in any single dimension—the same agent must be an expert in security, quality, performance, and testing simultaneously. CodeGuardian addresses this limitation through its multi-agent architecture, where each specialist agent is equipped with domain-specific tools and expertise, enabling deeper and more precise analysis in each quality dimension. Additionally, RepoAudit relies entirely on LLM capabilities for detection, whereas CodeGuardian uses established static analysis tools for deterministic detection, reducing hallucination risk. RepoAudit also focuses exclusively on security auditing, while CodeGuardian provides multi-dimensional analysis.

### 2.3 Multi-Agent Systems for Software Engineering

The application of multi-agent systems to software engineering tasks has gained significant momentum in recent years, fueled by the success of LLM-based agents in various domains and the recognition that multi-agent collaboration can overcome individual agent limitations.

#### Paper 9: Qian et al. (2024) – ChatDev: Communicative Agents

Qian, C., Liu, W., Liu, H., Chen, N., Dang, Y., Li, J., Yang, C., Chen, W., Su, Y., Cong, X., Xu, J., Li, D., Liu, Z., & Sun, M. (2024). ChatDev: Communicative Agents for Software Development. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL)*, pages 15174–15186.

Qian et al. introduced ChatDev, a groundbreaking multi-agent system that fundamentally reimagined how AI could be applied to software development. In ChatDev, multiple LLM-powered agents collaborate through structured natural language dialogues to develop software from scratch, starting with a brief user requirement. The agents assume specialized roles—CEO, CTO, programmer, art designer, reviewer, and tester—that mirror a real-world software company's organizational structure. The development process follows a waterfall-style methodology, progressing through design, coding, testing, and documentation phases, with pairs of agents engaging in focused conversations at each stage.

ChatDev's contribution extends beyond its practical capabilities to its conceptual framework. The system demonstrated that role-based specialization in multi-agent systems improves the quality of individual contributions: an agent instructed to behave as a "senior security engineer" produces more nuanced security analysis than a general-purpose agent. The system also showed that structured communication protocols (chat chains with defined turn limits and objectives) prevent conversations from drifting and ensure productive collaboration. The iterative refinement process—where the tester agent identifies bugs and the programmer agent fixes them through additional conversation rounds—yielded functionally correct software in the majority of test cases.

**Similarities (Pros):** CodeGuardian draws direct inspiration from ChatDev's role-based agent specialization. Each of CodeGuardian's agents (Security, Quality, Performance, Coverage) possesses domain-specific expertise and operates with a defined scope and methodology, mirroring ChatDev's organizational structure. The principle that specialized agents outperform generalist ones strongly supports CodeGuardian's architectural approach.

**Differences (Cons):** A fundamental difference lies in the application domain. ChatDev targets code *generation*—creating new software from requirements—whereas CodeGuardian focuses on code *review and analysis*—evaluating existing software for security, quality, performance, and testing issues. This distinction has significant architectural implications: ChatDev's agents collaborate on building, while CodeGuardian's agents independently analyze and their findings are aggregated. Furthermore, ChatDev does not integrate traditional static analysis tools, relying entirely on LLM capabilities for code evaluation, while CodeGuardian's hybrid approach combines static tools with LLM augmentation.

#### Paper 10: Hong et al. (2024) – MetaGPT: Meta Programming Framework

Hong, S., Zhuge, M., Chen, J., Zheng, X., Cheng, Y., Zhang, C., Wang, J., Wang, Z., Yau, S. K. S., Lin, Z., Zhou, L., Ran, C., Xiao, L., Wu, C., & Schmidhuber, J. (2024). MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework. In *Proceedings of the 12th International Conference on Learning Representations (ICLR)*.

Hong et al. proposed MetaGPT, a sophisticated meta-programming framework for multi-agent collaborative software development. MetaGPT distinguishes itself from other multi-agent systems through its incorporation of standardized operating procedures (SOPs)—structured workflows borrowed from real-world software development management practices. These SOPs define how agents communicate, what artifacts they produce, and how decision-making authority is distributed. Agents take on roles including product manager, architect, project manager, engineer, and QA engineer, each with defined inputs, outputs, and responsibilities.

A key innovation of MetaGPT is its structured communication protocol using shared message pools with role-based access controls. Instead of free-form conversations (as in ChatDev), MetaGPT agents communicate through structured artifacts: the product manager produces PRDs (Product Requirements Documents), the architect produces system designs, and the engineer produces code. This artifact-based communication reduces the ambiguity and information loss that can occur in natural language exchanges, leading to more coherent and higher-quality software outputs.

**Similarities (Pros):** CodeGuardian adopts a similar philosophy of role-based agent specialization with structured communication protocols. Each CodeGuardian agent has defined inputs (source code files) and outputs (structured issue reports with severity, category, and description), analogous to MetaGPT's artifact-based communication. The use of a shared data model (the Issue class and AnalysisContext) ensures consistent communication between agents.

**Differences (Cons):** MetaGPT targets software generation and project management, not quality assurance and code review. Its agents build software artifacts; CodeGuardian's agents analyze existing code. Furthermore, MetaGPT does not integrate traditional static analysis tools, relying entirely on LLM capabilities for code evaluation and QA. CodeGuardian's novelty lies in combining agent-based coordination with established analysis tools, creating a hybrid system that leverages the deterministic precision of static analyzers within a multi-agent framework.

#### Paper 11: Du et al. (2024) – Multi-Agent Debate for Improved Reasoning

Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2024). Improving Factuality and Reasoning in Language Models through Multiagent Debate. In *Proceedings of the 41st International Conference on Machine Learning (ICML)*, pages 11837–11860.

Du et al. conducted a foundational study on multi-agent debate as a mechanism for improving the factual accuracy and reasoning quality of LLM outputs. Their approach is straightforward yet powerful: multiple LLM instances independently analyze the same problem, share their solutions with each other, and then engage in structured debate rounds where each agent can revise its answer based on the arguments of others. The process typically converges within 2–4 rounds, with the final consensus answer being significantly more accurate than any individual agent's initial response.

The authors evaluated their approach on mathematical reasoning, factual question answering, and code generation tasks, demonstrating consistent improvements across all domains. For factual accuracy, multi-agent debate reduced error rates by 30–50% compared to single-agent responses. For reasoning tasks, the debate mechanism helped catch logical errors that individual agents consistently missed. The paper also provided theoretical analysis suggesting that the diversity of initial responses is key to debate effectiveness—agents initialized with different prompts or temperatures produced more productive debates than homogeneous agents.

**Similarities (Pros):** This principle directly motivates CodeGuardian's multi-agent architecture. Rather than relying on a single LLM for code analysis—which would be susceptible to individual model biases and blind spots—CodeGuardian distributes analysis across specialized agents with fundamentally different tools and perspectives (security vs. quality vs. performance vs. coverage). This diversity ensures more comprehensive analysis coverage, analogous to how diverse debaters produce more accurate conclusions.

**Differences (Cons):** Du et al.'s work addresses general-purpose reasoning tasks with homogeneous LLM agents (same model, different prompts). CodeGuardian applies the multi-agent paradigm to a specific domain (code review) with heterogeneous agents—each employing different static analysis tools rather than different LLM configurations. Furthermore, Du et al.'s debate mechanism involves iterative refinement through conversation rounds, while CodeGuardian currently uses parallel analysis with orchestrator-level aggregation rather than inter-agent dialogue.

#### Paper 12: Islam and Bhatt (2024) – MapCoder: Multi-Agent Competitive Programming

Islam, M. N., & Bhatt, G. (2024). MapCoder: Multi-Agent Code Generation for Competitive Programming. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL)*, pages 7456–7473.

Islam and Bhatt introduced MapCoder, a multi-agent system designed for competitive programming that decomposes problem-solving into four specialized agent roles: retrieval, planning, coding, and debugging. The retrieval agent identifies similar problems from a knowledge base, the planning agent formulates a solution strategy, the coding agent implements the solution, and the debugging agent identifies and fixes errors through iterative testing. This decomposition demonstrated that breaking complex tasks into agent-specific subtasks with clear interfaces improves overall system performance.

MapCoder achieved strong results on competitive programming benchmarks (Codeforces, LeetCode), outperforming single-agent approaches and approaching human-level performance on easier problems. The system's iterative debugging loop—where the debugging agent provides feedback that the coding agent uses for refinement—proved particularly effective for handling edge cases and off-by-one errors.

**Similarities (Pros):** MapCoder shares CodeGuardian's multi-agent decomposition strategy, breaking complex tasks into specialized subtasks. Both systems benefit from the principle that domain-specific agents with clear interfaces outperform generalist approaches.

**Differences (Cons):** MapCoder focuses on competitive programming problem-solving—generating code to meet a specification—rather than code review and analysis. Its agents collaborate to build solutions, while CodeGuardian's agents independently analyze existing code for defects. MapCoder relies entirely on LLM capabilities without integrating established static analysis tools, whereas CodeGuardian's agents are each equipped with domain-specific static analyzers, creating a fundamentally different hybrid architecture.

### 2.4 DevSecOps and Practical Security Integration

The integration of security practices into DevOps workflows—commonly known as DevSecOps—has become increasingly critical as organizations adopt continuous integration and deployment. This theme is directly relevant to CodeGuardian's CI/CD integration and its goal of embedding analysis into existing workflows.

#### Paper 13: Shen et al. (2024) – LLM Jailbreak Characterization

Shen, X., Chen, Z., Backes, M., Shen, Y., & Zhang, Y. (2024). "Do Anything Now": Characterizing and Evaluating In-The-Wild Jailbreak Prompts on Large Language Models. In *Proceedings of the 2024 ACM SIGSAC Conference on Computer and Communications Security (CCS)*, pages 1671–1685.

Shen et al. conducted a comprehensive characterization and evaluation of in-the-wild jailbreak prompts targeting Large Language Models, cataloging 6,387 jailbreak prompts collected from online platforms between December 2022 and December 2023. They classified jailbreak strategies into 78 distinct categories, ranging from role-playing scenarios that trick models into bypassing safety constraints to adversarial suffix attacks that exploit tokenization. Their evaluation across multiple LLM families (GPT-3.5, GPT-4, Claude, LLaMA-2) revealed that no model was immune to jailbreak attacks, with some strategies achieving success rates above 80% on certain models.

The implications of this work extend beyond LLM safety to any system that relies on LLMs for security-critical decisions. If an LLM can be manipulated into ignoring safety constraints, then a code analysis system that relies primarily on LLM-based detection could potentially be fooled by adversarial code patterns or crafted inputs.

**Similarities (Pros):** This research is highly relevant to CodeGuardian's design philosophy. Shen et al.'s findings provide empirical justification for CodeGuardian's architectural decision to use static analysis tools—which are not susceptible to jailbreak attacks—as the primary detection mechanism, with LLMs serving in an advisory and explanatory role. Both works share a concern for LLM security implications in software systems.

**Differences (Cons):** Shen et al.'s work focuses on characterizing LLM vulnerabilities and attack strategies, whereas CodeGuardian addresses LLM limitations through architectural design. The research does not address code review or analysis; it illuminates the risks that CodeGuardian's hybrid architecture was designed to mitigate.

#### Paper 14: Sun et al. (2023) – Heterogeneous Encoding Ensemble

Sun, H., Cui, L., Li, L., Lu, Z., Xiao, D., de Melo, G., & Low, B. K. H. (2023). An Enhanced Vulnerability Detection in Software Using a Heterogeneous Encoding Ensemble. In *Proceedings of the 2023 IEEE Symposium on Computers and Communications (ISCC)*, pages 883–889.

Sun et al. proposed an enhanced vulnerability detection approach using a heterogeneous encoding ensemble that combines multiple code representation techniques—abstract syntax trees (ASTs), control flow graphs (CFGs), data flow graphs (DFGs), and token sequences—to improve detection accuracy beyond what any single representation achieves. The key insight is that different vulnerabilities leave different signatures across different code representations: buffer overflows are more apparent in AST structures, race conditions are visible in control flow patterns, and injection vulnerabilities are detectable in data flow paths. By combining representations, the ensemble captures vulnerability patterns that would be missed by any single encoding method.

Their experimental results on the SARD and NVD datasets demonstrated improved precision and recall across diverse vulnerability types compared to single-representation baselines. The ensemble approach was particularly effective for complex vulnerabilities involving multiple code constructs, where single-representation methods typically failed.

**Similarities (Pros):** CodeGuardian shares this ensemble philosophy of combining multiple analysis techniques for improved detection results. Just as Sun et al. combine different code representations, CodeGuardian combines different analysis tools (Bandit, Semgrep, Pylint, Radon), each of which captures different aspects of code quality. The principle that no single technique is sufficient for comprehensive analysis underlies both approaches.

**Differences (Cons):** While Sun et al. focus on machine learning-based encoding techniques for vulnerability classification, CodeGuardian implements its ensemble approach at the tool and agent level, integrating established static analyzers with LLM-powered explanations. Their approach requires training specialized models, while CodeGuardian leverages existing, well-validated static analysis tools. Furthermore, Sun et al. address only vulnerability detection, whereas CodeGuardian extends the ensemble concept to encompass quality, performance, and testing dimensions.

#### Paper 15: Xu et al. (2024) – Third-Party Library Vulnerability Detection

Xu, S., Chen, L., You, W., Song, F., Ye, M., & Liu, B. (2024). Enhancing Security in Third-Party Library Reuse: Comprehensive Detection of 1-Day Vulnerability through Code Patch Analysis. In *Proceedings of the 33rd USENIX Security Symposium*, pages 2741–2758.

Xu et al. addressed the critical and increasingly important challenge of detecting 1-day vulnerabilities in projects that reuse third-party libraries. A 1-day vulnerability exists when a security patch has been released for a known vulnerability in a library, but downstream projects that depend on that library have not yet applied the patch. Their approach analyzes security patches released for known CVEs, extracts the code changes that constitute the fix, and then searches dependent codebases for the pre-patch vulnerable code patterns, enabling proactive identification of unpatched vulnerabilities across the software supply chain.

Their system demonstrated high accuracy in identifying unpatched vulnerabilities across large-scale open-source ecosystems, discovering thousands of instances where known vulnerabilities remained unaddressed in production codebases. The work highlighted the severity of the supply chain security problem: the average time between a patch being released and downstream projects applying it was measured in months or even years.

**Similarities (Pros):** This work addresses a dimension of software security—supply chain vulnerability—that is complementary to CodeGuardian's source code analysis capabilities. Both approaches share the goal of proactively identifying security issues before they can be exploited.

**Differences (Cons):** While CodeGuardian focuses on detecting vulnerabilities within the application code itself through static analysis and LLM-powered review, Xu et al.'s approach examines the dependency chain and patch status. These represent different layers of the security analysis stack that could be combined in future versions of CodeGuardian to provide comprehensive coverage from application code to dependency management.

#### Paper 16: Shah et al. (2024) – StackEval: Benchmarking LLMs

Shah, N., Genc, E., & Araci, D. (2024). StackEval: Benchmarking LLMs in Coding Assistance. *arXiv preprint arXiv:2406.04828*.

Shah et al. introduced StackEval, a comprehensive benchmark framework for evaluating LLMs in practical coding assistance scenarios. Unlike benchmarks that focus on code generation from specifications (like HumanEval), StackEval evaluates models on tasks that reflect how developers actually use AI assistants: debugging, code explanation, code review, best practice suggestions, and performance optimization advice. The benchmark draws questions from Stack Overflow, covering a wide range of programming languages, difficulty levels, and topic areas.

Their evaluation of multiple LLMs revealed significant variation in performance across coding assistance modalities. Models that excelled at code generation often performed poorly at code explanation, and vice versa. This finding has important implications for systems like CodeGuardian that use LLMs for explanation generation: the choice of model and prompting strategy must be optimized for explanation quality rather than generation capability.

**Similarities (Pros):** CodeGuardian's LLM integration strategy benefits from StackEval's benchmarking insights, particularly regarding model selection for explanation generation tasks. Both works recognize that different LLM tasks require different optimization strategies.

**Differences (Cons):** StackEval serves as a benchmarking framework for evaluation purposes, while CodeGuardian is an end-to-end production system that applies LLMs within a multi-agent analysis pipeline. StackEval evaluates LLMs in isolation, whereas CodeGuardian integrates LLMs as one component of a hybrid architecture that also includes static analysis tools and multi-agent coordination.

### 2.5 Summary and Research Gap Analysis

Table 1 provides a comparative summary of all reviewed approaches against CodeGuardian's six key capabilities: multi-agent architecture, LLM integration, static analysis tooling, multi-dimensional analysis, multi-language support, and CI/CD pipeline integration.

| Approach | Multi-Agent | LLM-Based | Static Analysis | Multi-Dimension | Multi-Language | CI/CD |
|----------|:-----------:|:---------:|:---------------:|:---------------:|:--------------:|:-----:|
| Pearce et al. (2023) | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| Thapa et al. (2022) | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Li et al. (2024) | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| Ye et al. (2024) | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| Sadowski et al. (2018) | ✗ | ✗ | ✓ | ✗ | ✗ | ✓ |
| Habib & Pradel (2018) | ✗ | ✗ | ✓ | ✗ | ✓ | ✗ |
| Johnson et al. (2013) | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Guo et al. (2025) | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| Qian et al. (2024) | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Hong et al. (2024) | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Du et al. (2024) | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Islam & Bhatt (2024) | ✓ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Shen et al. (2024) | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Sun et al. (2023) | ✗ | ✓ | ✗ | ✗ | ✗ | ✗ |
| Xu et al. (2024) | ✗ | ✗ | ✓ | ✗ | ✗ | ✗ |
| Shah et al. (2024) | ✗ | ✓ | ✗ | ✗ | ✓ | ✗ |
| **CodeGuardian (Ours)** | **✓** | **✓** | **✓** | **✓** | **✓** | **✓** |

As the comparison reveals, no existing approach simultaneously addresses all six dimensions. The research landscape reveals several clear gaps:

1. **Gap 1: Integration of Multiple Analysis Dimensions.** Existing tools and research focus on single aspects—security OR quality OR performance OR testing. No prior work combines all four dimensions within a coordinated multi-agent framework.

2. **Gap 2: Hybrid Static Analysis + LLM Architecture.** Research on LLM-based code analysis treats LLMs as standalone detection engines, accepting the associated hallucination risks. Research on static analysis operates without LLM augmentation, producing findings that lack contextual explanations. No prior work combines deterministic static analysis for detection with LLM-powered explanations for comprehension.

3. **Gap 3: Multi-Agent Code Review (vs. Code Generation).** Multi-agent systems in software engineering have exclusively targeted code generation tasks (ChatDev, MetaGPT, MapCoder). No prior work applies the multi-agent paradigm to code review and quality assurance.

4. **Gap 4: Cost-Effective, Production-Ready Implementation.** Most research prototypes use expensive proprietary LLMs (GPT-4) and lack production-ready interfaces. CodeGuardian leverages free-tier APIs and provides a complete web interface and CI/CD integration.

5. **Gap 5: Context-Aware Severity Assessment.** Traditional tools assign fixed severity ratings regardless of project context. CodeGuardian adjusts priorities based on project type and criticality, addressing a need identified by practitioners but unaddressed in prior research.

CodeGuardian is uniquely positioned at the intersection of these capabilities, combining the strengths of established static analysis tools with LLM-powered explanations within a coordinated multi-agent framework that is production-ready and developer-friendly.

---

## References

[1] Pearce, H., Tan, B., Ahmad, B., Karri, R., & Dolan-Gavitt, B. (2023). Examining Zero-Shot Vulnerability Repair with Large Language Models. In *Proceedings of the 2023 IEEE Symposium on Security and Privacy (S&P)*, pages 2339–2356. https://doi.org/10.1109/SP46215.2023.10179420

[2] Thapa, C., Jang, S. I., Ahmed, M. E., Camtepe, S., Pieprzyk, J., & Nepal, S. (2022). Transformer-Based Language Models for Software Vulnerability Detection. In *Proceedings of the 38th Annual Computer Security Applications Conference (ACSAC)*, pages 481–496. https://doi.org/10.1145/3564625.3567985

[3] Li, H., Hao, Y., Zhai, Y., & Qian, Z. (2024). Enhancing Code Security with Large Language Models: A Study on Vulnerability Detection and Repair. In *Proceedings of the 46th International Conference on Software Engineering (ICSE)*, pages 1–12. https://doi.org/10.1145/3597503.3639222

[4] Ye, X., Shen, H., Wang, X., Zhang, T., & Su, Z. (2024). Large Language Models for Code: A Systematic Evaluation. In *Proceedings of the 46th International Conference on Software Engineering (ICSE)*, pages 1–12. https://doi.org/10.1145/3597503.3639104

[5] Sadowski, C., Aftandilian, E., Eagle, A., Miller-Cushon, L., & Jaspan, C. (2018). Lessons from Building Static Analysis Tools at Google. *Communications of the ACM*, 61(4), 58–66. https://doi.org/10.1145/3188720

[6] Habib, A., & Pradel, M. (2018). How Many of All Bugs Do We Find? A Study of Static Bug Detectors. In *Proceedings of the 33rd ACM/IEEE International Conference on Automated Software Engineering (ASE)*, pages 317–328. https://doi.org/10.1145/3238147.3238213

[7] Johnson, B., Song, Y., Murphy-Hill, E., & Bowdidge, R. (2013). Why Don't Software Developers Use Static Analysis Tools to Find Bugs? In *Proceedings of the 35th International Conference on Software Engineering (ICSE)*, pages 672–681. https://doi.org/10.1109/ICSE.2013.6606613

[8] Guo, W., Wang, Y., Xu, Z., Su, Y., & Zhang, T. (2025). RepoAudit: An Autonomous LLM-Agent for Repository-Level Code Auditing. *arXiv preprint arXiv:2501.02579*. https://doi.org/10.48550/arXiv.2501.02579

[9] Qian, C., Liu, W., Liu, H., Chen, N., Dang, Y., Li, J., Yang, C., Chen, W., Su, Y., Cong, X., Xu, J., Li, D., Liu, Z., & Sun, M. (2024). ChatDev: Communicative Agents for Software Development. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL)*, pages 15174–15186. https://doi.org/10.18653/v1/2024.acl-long.810

[10] Hong, S., Zhuge, M., Chen, J., Zheng, X., Cheng, Y., Zhang, C., Wang, J., Wang, Z., Yau, S. K. S., Lin, Z., Zhou, L., Ran, C., Xiao, L., Wu, C., & Schmidhuber, J. (2024). MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework. In *Proceedings of the 12th International Conference on Learning Representations (ICLR)*. https://openreview.net/forum?id=VtmBAGCN7o

[11] Du, Y., Li, S., Torralba, A., Tenenbaum, J. B., & Mordatch, I. (2024). Improving Factuality and Reasoning in Language Models through Multiagent Debate. In *Proceedings of the 41st International Conference on Machine Learning (ICML)*, pages 11837–11860. https://proceedings.mlr.press/v235/du24c.html

[12] Islam, M. N., & Bhatt, G. (2024). MapCoder: Multi-Agent Code Generation for Competitive Programming. In *Proceedings of the 62nd Annual Meeting of the Association for Computational Linguistics (ACL)*, pages 7456–7473. https://doi.org/10.18653/v1/2024.acl-long.403

[13] Shen, X., Chen, Z., Backes, M., Shen, Y., & Zhang, Y. (2024). "Do Anything Now": Characterizing and Evaluating In-The-Wild Jailbreak Prompts on Large Language Models. In *Proceedings of the 2024 ACM SIGSAC Conference on Computer and Communications Security (CCS)*, pages 1671–1685. https://doi.org/10.1145/3658644.3670388

[14] Sun, H., Cui, L., Li, L., Lu, Z., Xiao, D., de Melo, G., & Low, B. K. H. (2023). An Enhanced Vulnerability Detection in Software Using a Heterogeneous Encoding Ensemble. In *Proceedings of the 2023 IEEE Symposium on Computers and Communications (ISCC)*, pages 883–889. https://doi.org/10.1109/ISCC58397.2023.10218017

[15] Xu, S., Chen, L., You, W., Song, F., Ye, M., & Liu, B. (2024). Enhancing Security in Third-Party Library Reuse: Comprehensive Detection of 1-Day Vulnerability through Code Patch Analysis. In *Proceedings of the 33rd USENIX Security Symposium*, pages 2741–2758. https://www.usenix.org/conference/usenixsecurity24/presentation/xu-shangzhi

[16] Shah, N., Genc, E., & Araci, D. (2024). StackEval: Benchmarking LLMs in Coding Assistance. *arXiv preprint arXiv:2406.04828*. https://doi.org/10.48550/arXiv.2406.04828

---

*Document prepared for: COSC 6370 – Advanced Software Engineering, Graduate Capstone Project (Part 1)*
*Texas A&M University – Corpus Christi | College of Engineering and Computer Science | Department of Computer Science*
*Team Nexus | Last Updated: February 2026*
