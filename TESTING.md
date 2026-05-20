# Testing Guide for Meeting Transcript Agent 🧪

This guide provides comprehensive instructions for testing the Meeting Transcript Agent at various levels.

## Table of Contents
- [Quick Test](#quick-test)
- [Unit Testing](#unit-testing)
- [Integration Testing](#integration-testing)
- [End-to-End Testing](#end-to-end-testing)
- [Manual Testing](#manual-testing)
- [Performance Testing](#performance-testing)
- [Troubleshooting Tests](#troubleshooting-tests)

---

## Quick Test

### 1. Connection Test
Verify that all external services are accessible:

```bash
python main.py dummy.txt --test-connection
```

**Expected Output:**
```
=== Connection Test Results ===
Jira: ✓ Connected
LLM:  ✓ Connected
```

### 2. Sample Transcript Test
Test with the provided sample transcript:

```bash
python main.py tests/sample_transcripts/sample_meeting.txt --no-jira --output test_results.json
```

**Expected Output:**
- 6-7 user stories extracted
- Story points assigned (1-13 range)
- JSON file created with results

### 3. Project Info Test
Verify Jira project configuration:

```bash
python main.py dummy.txt --project-info
```

---

## Unit Testing

### Setting Up Unit Tests

Create a `tests/` directory structure:

```bash
mkdir -p tests/unit
mkdir -p tests/integration
mkdir -p tests/fixtures
```

### Test File Structure

```
tests/
├── __init__.py
├── unit/
│   ├── __init__.py
│   ├── test_transcript_parser.py
│   ├── test_story_extractor.py
│   ├── test_story_estimator.py
│   └── test_jira_tool.py
├── integration/
│   ├── __init__.py
│   ├── test_agent_workflow.py
│   └── test_jira_integration.py
├── fixtures/
│   ├── sample_transcripts/
│   └── mock_responses/
└── conftest.py
```

### Example Unit Test: Transcript Parser

Create `tests/unit/test_transcript_parser.py`:

```python
import pytest
from pathlib import Path
from src.transcript_parser import TranscriptParser

class TestTranscriptParser:
    
    def test_parse_txt_file(self):
        """Test parsing a plain text file"""
        parser = TranscriptParser()
        content = parser.parse_file("tests/sample_transcripts/sample_meeting.txt")
        
        assert content is not None
        assert len(content) > 0
        assert "Sprint Planning" in content
    
    def test_parse_nonexistent_file(self):
        """Test handling of missing file"""
        parser = TranscriptParser()
        
        with pytest.raises(FileNotFoundError):
            parser.parse_file("nonexistent.txt")
    
    def test_parse_empty_file(self, tmp_path):
        """Test handling of empty file"""
        empty_file = tmp_path / "empty.txt"
        empty_file.write_text("")
        
        parser = TranscriptParser()
        with pytest.raises(ValueError, match="empty"):
            parser.parse_file(str(empty_file))
    
    def test_supported_formats(self):
        """Test all supported file formats"""
        parser = TranscriptParser()
        
        supported = ['.txt', '.md', '.docx', '.pdf']
        for ext in supported:
            assert parser.is_supported_format(f"test{ext}")
```

### Example Unit Test: Story Extractor

Create `tests/unit/test_story_extractor.py`:

```python
import pytest
from unittest.mock import Mock, patch
from src.tools.story_extractor import StoryExtractor
from src.config import Settings

class TestStoryExtractor:
    
    @pytest.fixture
    def mock_settings(self):
        """Create mock settings"""
        settings = Mock(spec=Settings)
        settings.llm_provider = "openai"
        settings.llm_model = "gpt-4"
        settings.openai_api_key = "test-key"
        settings.max_retries = 3
        return settings
    
    @pytest.fixture
    def extractor(self, mock_settings):
        """Create StoryExtractor instance"""
        return StoryExtractor(mock_settings)
    
    def test_extract_stories_success(self, extractor):
        """Test successful story extraction"""
        transcript = """
        We need to implement a user login feature.
        It should support email and password authentication.
        """
        
        with patch.object(extractor, '_call_llm') as mock_llm:
            mock_llm.return_value = {
                'stories': [
                    {
                        'title': 'Implement User Login',
                        'description': 'Email and password authentication',
                        'acceptance_criteria': ['User can login', 'Password is secure']
                    }
                ]
            }
            
            result = extractor.extract_stories(transcript)
            
            assert len(result['stories']) == 1
            assert 'title' in result['stories'][0]
    
    def test_extract_stories_empty_transcript(self, extractor):
        """Test extraction with empty transcript"""
        with pytest.raises(ValueError):
            extractor.extract_stories("")
    
    def test_validate_story_format(self, extractor):
        """Test story format validation"""
        valid_story = {
            'title': 'Test Story',
            'description': 'Test description',
            'acceptance_criteria': ['Criterion 1']
        }
        
        assert extractor.validate_story(valid_story) is True
        
        invalid_story = {'title': 'Test'}
        assert extractor.validate_story(invalid_story) is False
```

### Running Unit Tests

```bash
# Install pytest
pip install pytest pytest-cov pytest-mock

# Run all unit tests
pytest tests/unit/ -v

# Run with coverage
pytest tests/unit/ --cov=src --cov-report=html

# Run specific test file
pytest tests/unit/test_transcript_parser.py -v

# Run specific test
pytest tests/unit/test_transcript_parser.py::TestTranscriptParser::test_parse_txt_file -v
```

---

## Integration Testing

### Test Agent Workflow

Create `tests/integration/test_agent_workflow.py`:

```python
import pytest
from pathlib import Path
from src.agent import MeetingTranscriptAgent
from src.config import load_settings

class TestAgentWorkflow:
    
    @pytest.fixture
    def agent(self):
        """Create agent instance"""
        settings = load_settings()
        return MeetingTranscriptAgent(settings)
    
    def test_full_workflow_no_jira(self, agent):
        """Test complete workflow without Jira creation"""
        transcript_path = "tests/sample_transcripts/sample_meeting.txt"
        
        results = agent.process_transcript(
            transcript_path=transcript_path,
            create_jira_issues=False,
            validate_stories=True
        )
        
        assert results['status'] == 'completed'
        assert 'stories' in results
        assert len(results['stories']) > 0
        assert all('story_points' in story for story in results['stories'])
    
    def test_workflow_with_validation(self, agent):
        """Test workflow with story validation"""
        transcript_path = "tests/sample_transcripts/sample_meeting.txt"
        
        results = agent.process_transcript(
            transcript_path=transcript_path,
            create_jira_issues=False,
            validate_stories=True
        )
        
        assert 'validation_results' in results or results['status'] == 'completed'
    
    def test_workflow_with_refinement(self, agent):
        """Test workflow with estimate refinement"""
        transcript_path = "tests/sample_transcripts/sample_meeting.txt"
        
        results = agent.process_transcript(
            transcript_path=transcript_path,
            create_jira_issues=False,
            refine_estimates=True
        )
        
        assert results['status'] == 'completed'
```

### Test Jira Integration

Create `tests/integration/test_jira_integration.py`:

```python
import pytest
from src.tools.jira_tool import JiraTool
from src.config import load_settings

@pytest.mark.integration
class TestJiraIntegration:
    
    @pytest.fixture
    def jira_tool(self):
        """Create JiraTool instance"""
        settings = load_settings()
        return JiraTool(settings)
    
    def test_jira_connection(self, jira_tool):
        """Test Jira connection"""
        assert jira_tool.test_connection() is True
    
    def test_get_project_info(self, jira_tool):
        """Test retrieving project information"""
        info = jira_tool.get_project_info()
        
        assert 'key' in info
        assert 'name' in info
        assert 'url' in info
    
    @pytest.mark.slow
    def test_create_issue(self, jira_tool):
        """Test creating a Jira issue"""
        story = {
            'title': 'Test Story - Please Delete',
            'description': 'This is a test story created by automated tests',
            'acceptance_criteria': ['Test criterion 1'],
            'story_points': 3,
            'priority': 'Medium'
        }
        
        result = jira_tool.create_issue(story)
        
        assert 'key' in result
        assert 'url' in result
        
        # Clean up - delete the test issue
        if 'key' in result:
            jira_tool.delete_issue(result['key'])
```

### Running Integration Tests

```bash
# Run all integration tests
pytest tests/integration/ -v

# Run only fast tests (skip slow ones)
pytest tests/integration/ -v -m "not slow"

# Run with integration marker
pytest -m integration -v

# Run with real API calls (requires valid credentials)
pytest tests/integration/ -v --run-integration
```

---

## End-to-End Testing

### E2E Test Script

Create `tests/e2e_test.sh`:

```bash
#!/bin/bash

echo "=== End-to-End Test Suite ==="
echo ""

# Test 1: Connection Test
echo "Test 1: Connection Test"
python main.py dummy.txt --test-connection
if [ $? -eq 0 ]; then
    echo "✓ Connection test passed"
else
    echo "✗ Connection test failed"
    exit 1
fi
echo ""

# Test 2: Extract Stories (No Jira)
echo "Test 2: Extract Stories Without Jira"
python main.py tests/sample_transcripts/sample_meeting.txt --no-jira --output e2e_test_output.json
if [ $? -eq 0 ]; then
    echo "✓ Story extraction passed"
else
    echo "✗ Story extraction failed"
    exit 1
fi
echo ""

# Test 3: Validate Stories
echo "Test 3: Extract and Validate Stories"
python main.py tests/sample_transcripts/sample_meeting.txt --no-jira --validate
if [ $? -eq 0 ]; then
    echo "✓ Story validation passed"
else
    echo "✗ Story validation failed"
    exit 1
fi
echo ""

# Test 4: Refine Estimates
echo "Test 4: Extract and Refine Estimates"
python main.py tests/sample_transcripts/sample_meeting.txt --no-jira --refine
if [ $? -eq 0 ]; then
    echo "✓ Estimate refinement passed"
else
    echo "✗ Estimate refinement failed"
    exit 1
fi
echo ""

# Test 5: Full Workflow (Optional - creates real Jira issues)
# Uncomment to test full workflow
# echo "Test 5: Full Workflow with Jira"
# python main.py tests/sample_transcripts/sample_meeting.txt --validate --refine
# if [ $? -eq 0 ]; then
#     echo "✓ Full workflow passed"
# else
#     echo "✗ Full workflow failed"
#     exit 1
# fi

echo ""
echo "=== All E2E Tests Passed ==="

# Cleanup
rm -f e2e_test_output.json
```

Run E2E tests:

```bash
# Make script executable
chmod +x tests/e2e_test.sh

# Run E2E tests
./tests/e2e_test.sh
```

---

## Manual Testing

### Test Checklist

#### 1. File Format Testing
- [ ] Test with `.txt` file
- [ ] Test with `.md` file
- [ ] Test with `.docx` file
- [ ] Test with `.pdf` file
- [ ] Test with invalid file format
- [ ] Test with corrupted file

#### 2. Story Extraction Testing
- [ ] Simple transcript (2-3 stories)
- [ ] Complex transcript (10+ stories)
- [ ] Transcript with unclear requirements
- [ ] Transcript with technical details
- [ ] Transcript with multiple priorities

#### 3. Story Point Estimation Testing
- [ ] Verify estimates are in Fibonacci scale
- [ ] Check estimates match complexity
- [ ] Test refinement feature
- [ ] Verify confidence levels

#### 4. Jira Integration Testing
- [ ] Create single issue
- [ ] Create multiple issues (bulk)
- [ ] Verify story points are assigned
- [ ] Check issue formatting
- [ ] Verify links work

#### 5. Error Handling Testing
- [ ] Invalid Jira credentials
- [ ] Invalid LLM API key
- [ ] Network timeout
- [ ] Malformed transcript
- [ ] Empty transcript

### Manual Test Scenarios

#### Scenario 1: Basic Workflow
```bash
# Step 1: Test connection
python main.py dummy.txt --test-connection

# Step 2: Extract stories without Jira
python main.py tests/sample_transcripts/sample_meeting.txt --no-jira

# Step 3: Extract with validation
python main.py tests/sample_transcripts/sample_meeting.txt --no-jira --validate

# Step 4: Full workflow (creates Jira issues)
python main.py tests/sample_transcripts/sample_meeting.txt
```

#### Scenario 2: Different Transcript Types
```bash
# Technical meeting
python main.py transcripts/technical_discussion.txt --no-jira

# Product planning
python main.py transcripts/product_planning.txt --no-jira

# Bug triage
python main.py transcripts/bug_triage.txt --no-jira
```

#### Scenario 3: Edge Cases
```bash
# Very short transcript
echo "We need a login feature" > short.txt
python main.py short.txt --no-jira

# Very long transcript
python main.py transcripts/long_meeting.txt --no-jira

# Transcript with special characters
python main.py transcripts/special_chars.txt --no-jira
```

---

## Performance Testing

### Load Testing Script

Create `tests/performance/load_test.py`:

```python
import time
import statistics
from pathlib import Path
from src.agent import MeetingTranscriptAgent
from src.config import load_settings

def measure_processing_time(agent, transcript_path, iterations=5):
    """Measure average processing time"""
    times = []
    
    for i in range(iterations):
        start = time.time()
        agent.process_transcript(
            transcript_path=transcript_path,
            create_jira_issues=False
        )
        end = time.time()
        times.append(end - start)
        print(f"Iteration {i+1}: {end - start:.2f}s")
    
    return {
        'mean': statistics.mean(times),
        'median': statistics.median(times),
        'min': min(times),
        'max': max(times),
        'stdev': statistics.stdev(times) if len(times) > 1 else 0
    }

if __name__ == "__main__":
    settings = load_settings()
    agent = MeetingTranscriptAgent(settings)
    
    print("=== Performance Test ===")
    print("Testing with sample transcript...")
    
    results = measure_processing_time(
        agent,
        "tests/sample_transcripts/sample_meeting.txt",
        iterations=5
    )
    
    print(f"\nResults:")
    print(f"  Mean:   {results['mean']:.2f}s")
    print(f"  Median: {results['median']:.2f}s")
    print(f"  Min:    {results['min']:.2f}s")
    print(f"  Max:    {results['max']:.2f}s")
    print(f"  StdDev: {results['stdev']:.2f}s")
```

Run performance tests:

```bash
python tests/performance/load_test.py
```

### Expected Performance Benchmarks

- **Small transcript** (< 500 words): 15-30 seconds
- **Medium transcript** (500-2000 words): 30-60 seconds
- **Large transcript** (> 2000 words): 60-120 seconds

---

## Troubleshooting Tests

### Common Test Failures

#### 1. Connection Test Fails
```bash
# Check environment variables
cat .env | grep -E "JIRA|OPENAI|ANTHROPIC"

# Test Jira connection manually
curl -u "email:api_token" https://your-domain.atlassian.net/rest/api/3/myself

# Test OpenAI API
curl https://api.openai.com/v1/models \
  -H "Authorization: Bearer $OPENAI_API_KEY"
```

#### 2. Story Extraction Fails
- Check LLM API quota/limits
- Verify transcript is not empty
- Check for encoding issues
- Review logs for detailed errors

#### 3. Jira Creation Fails
- Verify project key exists
- Check user permissions
- Ensure story points field is configured
- Review Jira API response

### Debug Mode

Enable detailed logging:

```bash
# Set in .env
LOG_LEVEL=DEBUG

# Run with debug output
python main.py transcript.txt --no-jira 2>&1 | tee debug.log
```

---

## Continuous Integration

### GitHub Actions Workflow

Create `.github/workflows/test.yml`:

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: '3.9'
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-cov
    
    - name: Run unit tests
      run: pytest tests/unit/ -v --cov=src
    
    - name: Upload coverage
      uses: codecov/codecov-action@v2
```

---

## Test Coverage Goals

- **Unit Tests**: > 80% code coverage
- **Integration Tests**: All major workflows
- **E2E Tests**: Critical user paths
- **Manual Tests**: Edge cases and UI/UX

---

## Additional Resources

- [pytest Documentation](https://docs.pytest.org/)
- [unittest.mock Guide](https://docs.python.org/3/library/unittest.mock.html)
- [Jira REST API](https://developer.atlassian.com/cloud/jira/platform/rest/v3/)
- [OpenAI API Testing](https://platform.openai.com/docs/guides/testing)

---

**Last Updated**: May 2024  
**Version**: 1.0.0