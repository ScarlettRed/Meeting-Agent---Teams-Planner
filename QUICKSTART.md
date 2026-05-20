# Quick Start Guide 🚀

Get your Meeting Transcript Agent up and running in 5 minutes!

## Step 1: Install Dependencies ⚡

```bash
cd meeting-transcript-agent
pip install -r requirements.txt
```

## Step 2: Configure Environment 🔧

Create a `.env` file from the example:

```bash
cp .env.example .env
```

Edit `.env` with your credentials:

```env
# Jira Configuration
JIRA_URL=https://your-domain.atlassian.net
JIRA_EMAIL=your-email@example.com
JIRA_API_TOKEN=your-jira-api-token
JIRA_PROJECT_KEY=PROJ

# OpenAI Configuration
OPENAI_API_KEY=sk-your-openai-api-key
LLM_PROVIDER=openai
LLM_MODEL=gpt-4
```

### Getting Your Jira API Token

1. Go to https://id.atlassian.com/manage-profile/security/api-tokens
2. Click "Create API token"
3. Copy the token to your `.env` file

### Getting Your OpenAI API Key

1. Go to https://platform.openai.com/api-keys
2. Click "Create new secret key"
3. Copy the key to your `.env` file

## Step 3: Test Connection 🔌

```bash
python main.py dummy.txt --test-connection
```

You should see:
```
=== Connection Test Results ===
Jira: ✓ Connected
LLM:  ✓ Connected
```

## Step 4: Run Your First Analysis 🎯

Try the sample transcript:

```bash
python main.py tests/sample_transcripts/sample_meeting.txt
```

The agent will:
1. ✅ Parse the transcript
2. ✅ Extract user stories
3. ✅ Estimate story points
4. ✅ Create Jira issues

## Step 5: Use Your Own Transcript 📝

```bash
python main.py path/to/your/meeting-notes.txt
```

Supported formats:
- `.txt` - Plain text
- `.md` - Markdown
- `.docx` - Microsoft Word
- `.pdf` - PDF documents

## Common Commands 💻

### Extract without creating Jira issues
```bash
python main.py transcript.txt --no-jira
```

### Save results to file
```bash
python main.py transcript.txt --output results.json
```

### Validate and refine estimates
```bash
python main.py transcript.txt --validate --refine
```

## Troubleshooting 🔧

### "Jira connection failed"
- Check your Jira URL (should include https://)
- Verify your API token is correct
- Ensure your email matches your Jira account

### "OpenAI API error"
- Verify your API key is valid
- Check you have sufficient credits
- Try using `gpt-3.5-turbo` if `gpt-4` access is limited

### "Module not found"
```bash
pip install -r requirements.txt
```

## Next Steps 📚

- Read the full [README.md](README.md) for detailed documentation
- Customize prompts in `src/prompts/`
- Adjust story point scale in `.env`
- Explore programmatic usage examples

## Need Help? 💬

Check the [README.md](README.md) troubleshooting section or create an issue.

---

Happy automating! 🎉