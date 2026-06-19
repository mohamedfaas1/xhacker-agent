"""Task type enum for Sara Cyber Voice Agent."""

from __future__ import annotations

from enum import Enum


class TaskType(str, Enum):
    # DeepSeek tasks
    COMPLEX_SECURITY_REASONING = "complex_security_reasoning"
    CODE_SECURITY_REVIEW = "code_security_review"
    VULNERABILITY_ANALYSIS = "vulnerability_analysis"
    REPORT_REASONING = "report_reasoning"
    THREAT_MODELING = "threat_modeling"
    DEEP_REASONING = "deep_reasoning"
    TECHNICAL_PLANNING = "technical_planning"

    # Kimi tasks
    LONG_CONTEXT_REPO_ANALYSIS = "long_context_repo_analysis"
    AGENTIC_CODING = "agentic_coding"
    REFACTORING = "refactoring"
    DEBUGGING = "debugging"
    ARCHITECTURE_GENERATION = "architecture_generation"
    MULTI_FILE_PROJECT_PLANNING = "multi_file_project_planning"
    LARGE_PROMPT_HANDLING = "large_prompt_handling"

    # Cyber model tasks
    CYBERSECURITY_SPECIALIST_REVIEW = "cybersecurity_specialist_review"
    DEVOPS_SECURITY = "devops_security"
    SECURE_CONFIGURATION_REVIEW = "secure_configuration_review"
    FINDING_EXPLANATION = "finding_explanation"
    SECURITY_REPORT_REVIEW = "security_report_review"
    SECURITY_HARDENING_GUIDANCE = "security_hardening_guidance"

    # Gemini tasks
    FAST_CHAT = "fast_chat"
    VOICE_COMMAND_UNDERSTANDING = "voice_command_understanding"
    SUMMARIZATION = "summarization"
    QUICK_PLANNING = "quick_planning"
    LIGHTWEIGHT_REASONING = "lightweight_reasoning"
    ASSISTANT_RESPONSE = "assistant_response"
    SHORT_REPORT_SUMMARY = "short_report_summary"
