# Meeting Transcript Agent 🤖

An AI-powered agent that analyzes meeting transcripts, extracts user stories, estimates story points, and automatically creates tasks in **Jira** or **Microsoft Teams Planner**.

## Features ✨

- **Multi-format Support**: Parse transcripts from TXT, Markdown, DOCX, and PDF files
- **Intelligent Extraction**: Uses LLM to identify user stories, features, and requirements
- **Story Point Estimation**: Automatically estimates story points using Fibonacci scale (1, 2, 3, 5, 8, 13, 21)
- **Dual Integration**: Choose between Jira or Microsoft Teams Planner for task creation
- **Validation & Refinement**: Optional validation and refinement of extracted stories
- **Flexible Configuration**: Support for OpenAI and Anthropic LLM providers

## Architecture 🏗️

```
Meeting Transcript → Parser → Story Extractor (LLM) → Story Estimator (LLM) → Task Creation
                                      ↓                        ↓                    ↓
                              User Stories              Story Points        Jira or Planner
```

## Prerequisites 📋

- Python 3.8 or higher
- **Choose one task management system:**
  - Jira account with API access, OR
  - Microsoft 365 with Teams Planner access
- OpenAI API key or Anthropic API key
- Git (for cloning the repository)

## Installation 🚀

### 1. Clone or Navigate to the Project

```bash
cd meeting-transcript-agent
```

### 2. Create Virtual Environment (Recommended)

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables

Copy the example environment file and configure it:

```bash
cp .env.example .env
```

Edit `.env` with your credentials. **Choose either Jira OR Teams Planner:**

#### Option A: Using Jira

```env
# Task Management System
TASK_SYSTEM=jira

# Jira Configuration
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-api-token-here
JIRA_PROJECT_KEY=PROJ

# LLM Configuration (OpenAI)
OPENAI_API_KEY=sk-your-openai-api-key-here
LLM_PROVIDER=openai
LLM_MODEL=gpt-4

# Agent Configuration
MAX_RETRIES=3
STORY_POINT_SCALE=1,2,3,5,8,13,21
LOG_LEVEL=INFO
```

#### Option B: Using Microsoft Teams Planner

```env
# Task Management System
TASK_SYSTEM=planner

# Microsoft Teams Planner Configuration
PLANNER_TENANT_ID=your-tenant-id-here
PLANNER_CLIENT_ID=your-client-id-here
PLANNER_CLIENT_SECRET=your-client-secret-here
PLANNER_PLAN_ID=your-plan-id-here
PLANNER_BUCKET_ID=your-bucket-id-here  # Optional

# LLM Configuration (OpenAI)
OPENAI_API_KEY=sk-your-openai-api-key-here
LLM_PROVIDER=openai
LLM_MODEL=gpt-4

# Agent Configuration
MAX_RETRIES=3
STORY_POINT_SCALE=1,2,3,5,8,13,21
LOG_LEVEL=INFO
```

## Setup Guides 🔑

### Jira Setup

#### Getting Your Jira API Token

1. Log in to your Atlassian account at https://id.atlassian.com
2. Go to **Account Settings** → **Security** → **API tokens**
3. Click **Create API token**
4. Give it a name (e.g., "Meeting Transcript Agent")
5. Copy the token and save it in your `.env` file

#### Finding Your Project Key

1. Go to your Jira project
2. Look at the URL: `https://your-domain.atlassian.net/browse/PROJ-123`
3. The project key is the part before the dash (e.g., `PROJ`)

### Microsoft Teams Planner Setup

For detailed instructions on setting up Teams Planner integration, see **[PLANNER_SETUP.md](PLANNER_SETUP.md)**.

**Quick Overview:**
1. Register an Azure AD application
2. Create a client secret
3. Configure API permissions (Tasks.ReadWrite.All, Group.ReadWrite.All, User.Read.All)
4. Grant admin consent
5. Get your Plan ID from Teams Planner
6. Configure environment variables

📖 **[Full Planner Setup Guide →](PLANNER_SETUP.md)**

## Usage 💻

### Basic Usage

Process a transcript and create Jira issues:

```bash
python main.py path/to/transcript.txt
```

### Extract Stories Without Creating Jira Issues

```bash
python main.py path/to/transcript.txt --no-jira
```

### Validate Extracted Stories

```bash
python main.py path/to/transcript.txt --validate
```

### Refine Story Point Estimates

```bash
python main.py path/to/transcript.txt --refine
```

### Save Results to File

```bash
python main.py path/to/transcript.txt --output results.json
```

### Test Connections

```bash
python main.py dummy.txt --test-connection
```

### View Project Information

```bash
python main.py dummy.txt --project-info
```

### Complete Example

```bash
python main.py tests/sample_transcripts/sample_meeting.txt --validate --refine --output results.json
```

## Example Output 📊

```
🤖 Processing transcript: tests/sample_transcripts/sample_meeting.txt
============================================================

✓ Status: completed
✓ Extracted Stories: 7

📝 Meeting Summary:
   Sprint planning meeting discussing e-commerce platform features...

📋 Action Items:
   • Implement caching for search results
   • Create wishlist database schema
   • Update mobile checkout flow

📊 User Stories:

   1. Optimize Product Search Performance
      Story Points: 5
      Priority: High
      Type: Technical Debt

   2. Implement User Wishlist Feature
      Story Points: 8
      Priority: High
      Type: Feature

   3. Simplify Mobile Checkout Flow
      Story Points: 8
      Priority: High
      Type: Feature

🎫 Created Jira/Planner Tasks:
   • PROJ-101: Optimize Product Search Performance
     https://your-domain.atlassian.net/browse/PROJ-101
   • PROJ-102: Implement User Wishlist Feature
     https://your-domain.atlassian.net/browse/PROJ-102

============================================================
✓ Successfully processed transcript and created 7 tasks
```

## Programmatic Usage 🐍

You can also use the agent programmatically in your Python code:

```python
from dotenv import load_dotenv
from src.config import load_settings
from src.agent import MeetingTranscriptAgent

# Load environment variables
load_dotenv()

# Initialize agent
settings = load_settings()
agent = MeetingTranscriptAgent(settings)

# Process transcript
results = agent.process_transcript(
    transcript_path="meeting_notes.txt",
    create_jira_issues=True,
    validate_stories=True
)

# Access results
print(f"Extracted {len(results['stories'])} stories")
for story in results['stories']:
    print(f"- {story['title']}: {story['story_points']} points")
```

## Configuration Options ⚙️

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `JIRA_URL` | Your Jira instance URL | Required |
| `JIRA_EMAIL` | Your Jira account email | Required |
| `JIRA_API_TOKEN` | Jira API token | Required |
| `JIRA_PROJECT_KEY` | Default project key | Required |
| `OPENAI_API_KEY` | OpenAI API key | Required if using OpenAI |
| `ANTHROPIC_API_KEY` | Anthropic API key | Required if using Anthropic |
| `LLM_PROVIDER` | LLM provider (openai/anthropic) | openai |
| `LLM_MODEL` | Model name | gpt-4 |
| `MAX_RETRIES` | Max retry attempts | 3 |
| `STORY_POINT_SCALE` | Valid story point values | 1,2,3,5,8,13,21 |
| `LOG_LEVEL` | Logging level | INFO |

### Supported LLM Models

**OpenAI:**
- `gpt-4` (recommended)
- `gpt-4-turbo`
- `gpt-3.5-turbo`

**Anthropic:**
- `claude-3-opus-20240229`
- `claude-3-sonnet-20240229`
- `claude-3-haiku-20240307`

## Story Point Estimation Logic 🎯

The agent uses the following criteria for story point estimation:

| Points | Complexity | Time Estimate | Description |
|--------|-----------|---------------|-------------|
| 1 | Trivial | < 1 hour | Simple config change, typo fix |
| 2 | Simple | 1-4 hours | Minor feature, simple bug fix |
| 3 | Moderate | 4-8 hours | Small feature with some complexity |
| 5 | Complex | 1-2 days | Feature with multiple components |
| 8 | Very Complex | 2-3 days | Large feature, high complexity |
| 13 | Extremely Complex | 3-5 days | Very large feature, many dependencies |
| 21 | Epic | > 5 days | Should be broken down into smaller stories |

## Troubleshooting 🔧

### Common Issues

**1. Jira Connection Failed**
- Verify your Jira URL, email, and API token
- Check if your API token has the necessary permissions
- Ensure your Jira project key is correct

**2. LLM API Errors**
- Verify your API key is valid
- Check your API usage limits
- Ensure you have sufficient credits/quota

**3. Story Points Not Assigned**
- Story points field might have a different custom field ID
- Check Jira project settings for story points field
- Update `jira_tool.py` with correct field ID if needed

**4. Import Errors**
- Ensure all dependencies are installed: `pip install -r requirements.txt`
- Activate your virtual environment
- Check Python version (3.8+ required)

### Debug Mode

Enable debug logging for more detailed output:

```bash
# In .env file
LOG_LEVEL=DEBUG
```

## Project Structure 📁

```
meeting-transcript-agent/
├── src/
│   ├── __init__.py
│   ├── config.py              # Configuration management
│   ├── agent.py               # Main agent orchestration
│   ├── transcript_parser.py   # Parse various file formats
│   ├── tools/
│   │   ├── story_extractor.py    # Extract stories using LLM
│   │   ├── story_estimator.py    # Estimate story points
│   │   └── jira_tool.py           # Jira API integration
│   ├── prompts/
│   │   ├── extraction_prompts.py  # Story extraction prompts
│   │   └── estimation_prompts.py  # Estimation prompts
│   └── utils/
│       └── logger.py              # Logging utilities
├── tests/
│   └── sample_transcripts/
│       └── sample_meeting.txt
├── .env.example
├── requirements.txt
├── main.py
└── README.md
```

## Contributing 🤝

Contributions are welcome! Please feel free to submit issues or pull requests.

## License 📄

This project is provided as-is for educational and commercial use.

## Support 💬

For issues, questions, or suggestions:
1. Check the troubleshooting section
2. Review existing issues
3. Create a new issue with detailed information

## Roadmap 🗺️

- [x] Microsoft Teams Planner integration
- [ ] Support for more file formats (audio transcription)
- [ ] Integration with other project management tools (Azure DevOps, Linear)
- [ ] Custom story point scales
- [ ] Team velocity analysis
- [ ] Automatic sprint planning
- [ ] Multi-language support

## Acknowledgments 🙏

Built with:
- [LangChain](https://langchain.com/) - LLM orchestration
- [OpenAI](https://openai.com/) / [Anthropic](https://anthropic.com/) - Language models
- [Jira Python](https://jira.readthedocs.io/) - Jira API client
- [Microsoft Graph API](https://docs.microsoft.com/en-us/graph/) - Teams Planner integration

---

Made with ❤️ for Agile teams