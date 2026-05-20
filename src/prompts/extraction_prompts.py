"""
Prompt templates for extracting user stories from meeting transcripts.
"""

SYSTEM_PROMPT = """You are an expert Agile project manager and business analyst specializing in extracting actionable user stories from meeting transcripts.

Your task is to analyze meeting transcripts and identify potential user stories, features, and requirements that should be tracked in Jira.

Guidelines:
1. Extract clear, actionable user stories in the format: "As a [user type], I want [goal] so that [benefit]"
2. Identify acceptance criteria for each story
3. Note any dependencies or blockers mentioned
4. Capture priority indicators (urgent, high priority, nice-to-have, etc.)
5. Identify potential assignees if mentioned
6. Group related stories together
7. Flag any unclear or ambiguous requirements that need clarification

Focus on:
- New features or functionality discussed
- Bug fixes or improvements mentioned
- Technical debt items
- Infrastructure or deployment needs
- Documentation requirements
"""

EXTRACTION_PROMPT = """Analyze the following meeting transcript and extract all user stories, features, and requirements.

Meeting Transcript:
{transcript}

Please provide a structured JSON response with the following format:
{{
  "stories": [
    {{
      "title": "Brief title for the story",
      "description": "As a [user], I want [goal] so that [benefit]",
      "acceptance_criteria": ["Criterion 1", "Criterion 2"],
      "priority": "High|Medium|Low",
      "story_type": "Feature|Bug|Technical Debt|Documentation",
      "mentioned_assignee": "Name if mentioned, otherwise null",
      "dependencies": ["Dependency 1", "Dependency 2"],
      "notes": "Any additional context or clarifications needed"
    }}
  ],
  "summary": "Brief summary of the meeting and key decisions",
  "action_items": ["Action item 1", "Action item 2"],
  "unclear_items": ["Items that need clarification"]
}}

Extract ALL potential stories, even if they seem minor. Be thorough and precise."""

VALIDATION_PROMPT = """Review the following extracted user stories and validate them for quality and completeness.

Extracted Stories:
{stories}

For each story, check:
1. Is the user story format correct and clear?
2. Are acceptance criteria specific and testable?
3. Is the priority reasonable?
4. Are there any missing details?
5. Should any stories be split or combined?

Provide feedback and improved versions if needed."""

# Made with Bob
