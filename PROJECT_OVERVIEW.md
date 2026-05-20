# Project Overview: Meeting Transcript Agent

## What is This?

An intelligent AI agent that automates the process of converting meeting transcripts into actionable tasks with estimated story points. This tool saves hours of manual work for Agile teams by automatically:

1. Parsing meeting transcripts from various formats
2. Extracting user stories and requirements
3. Estimating story points using AI
4. Creating tasks in Jira or Microsoft Teams Planner with proper formatting

## Key Components

### 1. **Transcript Parser** (`src/transcript_parser.py`)
- Supports multiple formats: TXT, Markdown, DOCX, PDF
- Validates transcript content
- Handles encoding and formatting issues

### 2. **Story Extractor** (`src/tools/story_extractor.py`)
- Uses LLM (GPT-4 or Claude) to analyze transcripts
- Extracts user stories in proper format
- Identifies acceptance criteria, priorities, and dependencies
- Validates story quality

### 3. **Story Estimator** (`src/tools/story_estimator.py`)
- AI-powered story point estimation
- Uses Fibonacci scale (1, 2, 3, 5, 8, 13, 21)
- Considers complexity, dependencies, and risks
- Provides confidence levels and reasoning

### 4. **Task Management Integration**
- **Jira Tool** (`src/tools/jira_tool.py`)
  - Connects to Jira Cloud via REST API
  - Creates user stories with proper formatting
  - Assigns story points automatically
  - Handles bulk operations efficiently

- **Planner Tool** (`src/tools/planner_tool.py`)
  - Connects to Microsoft Graph API
  - Creates tasks in Teams Planner
  - Includes story points in task title
  - Supports bucket organization
  - Handles task assignment

### 5. **Main Agent** (`src/agent.py`)
- Orchestrates the entire workflow
- Manages error handling and retries
- Provides detailed logging
- Supports both file and text input

## Workflow

```
┌─────────────────┐
│ Meeting         │
│ Transcript      │
│ (TXT/DOCX/PDF)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Parse           │
│ Transcript      │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Extract Stories │
│ (LLM Analysis)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Estimate Points │
│ (AI Estimation) │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Create Tasks    │
│ (Jira/Planner)  │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│ Assign Story    │
│ Points/Metadata │
└─────────────────┘
```

## Technology Stack

- **Python 3.8+**: Core language
- **LangChain**: LLM orchestration framework
- **OpenAI/Anthropic**: Language models for analysis
- **Jira Python**: Jira API client
- **Microsoft Graph API**: Teams Planner integration
- **Requests**: HTTP client for API calls
- **Pydantic**: Configuration and validation
- **python-docx**: DOCX parsing
- **PyPDF2**: PDF parsing

## Configuration

All configuration is managed through environment variables (`.env` file):

- **Task System Selection**: Choose between Jira or Teams Planner
- **Jira Settings**: URL, credentials, project key (if using Jira)
- **Planner Settings**: Tenant ID, client credentials, plan ID (if using Planner)
- **LLM Settings**: Provider, model, API key
- **Agent Settings**: Retry logic, story point scale, logging

## Usage Patterns

### Command Line
```bash
python main.py transcript.txt
```

### Programmatic
```python
from src.agent import MeetingTranscriptAgent
agent = MeetingTranscriptAgent(settings)
results = agent.process_transcript("transcript.txt")
```

## Features

✅ **Multi-format Support**: TXT, MD, DOCX, PDF
✅ **Intelligent Extraction**: Context-aware story identification
✅ **Smart Estimation**: AI-powered story point calculation
✅ **Dual Integration**: Jira or Microsoft Teams Planner
✅ **Validation**: Story quality checks
✅ **Refinement**: Estimate consistency checks
✅ **Error Handling**: Robust retry logic
✅ **Logging**: Detailed operation logs
✅ **Flexible Configuration**: Environment-based settings

## Benefits

1. **Time Savings**: Automates 2-3 hours of manual work per meeting
2. **Consistency**: Standardized story format and estimation
3. **Accuracy**: AI-powered analysis reduces human error
4. **Traceability**: Complete audit trail of decisions
5. **Scalability**: Process multiple transcripts efficiently

## Future Enhancements

- Audio transcription integration (Whisper API)
- Support for more project management tools (Azure DevOps, Linear)
- Custom story point scales
- Team velocity analysis
- Sprint planning automation
- Multi-language support
- Planner bucket auto-creation
- Advanced task dependencies in Planner

## Security Considerations

- API keys stored in environment variables (not in code)
- Jira authentication via API tokens (not passwords)
- No sensitive data stored in logs
- Configurable log levels for production use

## Performance

- Typical processing time: 30-60 seconds per transcript
- Batch processing: 5-10 stories per minute
- LLM API calls: 2-3 per story (extraction + estimation)
- Jira API calls: 1-2 per story (creation + story points)

## Maintenance

- Update LangChain regularly for new features
- Monitor LLM API costs and usage
- Review and update prompts based on results
- Keep Jira API client updated
- Test with new transcript formats

## Support

For issues or questions:
1. Check README.md and QUICKSTART.md
2. Review logs for error details
3. Test connections with `--test-connection`
4. Verify configuration in `.env`

---

**Version**: 1.0.0  
**Last Updated**: May 2024  
**Status**: Production Ready