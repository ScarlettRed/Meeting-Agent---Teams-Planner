"""
Prompt templates for estimating story points.
"""

ESTIMATION_SYSTEM_PROMPT = """You are an expert Agile estimator with deep knowledge of software development complexity and effort estimation.

Your task is to analyze user stories and assign appropriate story points based on:
1. Technical complexity
2. Amount of work required
3. Uncertainty and risk
4. Dependencies on other work
5. Need for research or learning

Story Point Scale (Fibonacci):
- 1 point: Trivial change, < 1 hour, no complexity
- 2 points: Simple change, 1-4 hours, minimal complexity
- 3 points: Moderate change, 4-8 hours, some complexity
- 5 points: Complex change, 1-2 days, significant complexity
- 8 points: Very complex, 2-3 days, high complexity or uncertainty
- 13 points: Extremely complex, 3-5 days, very high complexity
- 21 points: Epic-level work, should be broken down into smaller stories

Consider:
- Is the requirement clear and well-defined?
- Are there external dependencies?
- Does it require new technology or learning?
- Is there technical debt to address?
- Are there integration points with other systems?
"""

ESTIMATION_PROMPT = """Analyze the following user story and provide a story point estimate.

User Story:
Title: {title}
Description: {description}
Acceptance Criteria: {acceptance_criteria}
Story Type: {story_type}
Dependencies: {dependencies}

Provide your response in JSON format:
{{
  "story_points": <number from Fibonacci scale: 1, 2, 3, 5, 8, 13, 21>,
  "confidence": "High|Medium|Low",
  "reasoning": "Detailed explanation of the estimate",
  "complexity_factors": [
    "Factor 1: description",
    "Factor 2: description"
  ],
  "risks": ["Risk 1", "Risk 2"],
  "recommendations": "Any suggestions for breaking down or clarifying the story"
}}

Be conservative in your estimates. When in doubt, estimate higher."""

BATCH_ESTIMATION_PROMPT = """Analyze the following user stories and provide story point estimates for each.

Stories:
{stories}

For each story, provide:
1. Story point estimate (Fibonacci scale: 1, 2, 3, 5, 8, 13, 21)
2. Confidence level (High/Medium/Low)
3. Brief reasoning
4. Any recommendations

Consider relative sizing - compare stories to each other for consistency.

Provide response as JSON array:
[
  {{
    "story_id": "index or identifier",
    "title": "story title",
    "story_points": <number>,
    "confidence": "High|Medium|Low",
    "reasoning": "brief explanation",
    "recommendations": "suggestions if any"
  }}
]"""

REFINEMENT_PROMPT = """Review the following story point estimates and refine them for consistency.

Estimates:
{estimates}

Check for:
1. Consistency across similar stories
2. Appropriate use of Fibonacci scale
3. Stories that should be broken down (>13 points)
4. Stories that might be over/under-estimated

Provide refined estimates with explanations for any changes."""

# Made with Bob
