"""
Story extraction tool using LLM to analyze transcripts.
"""
import json
import logging
from typing import Dict, List, Any, Optional
from langchain.chat_models import ChatOpenAI, ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage

from ..prompts.extraction_prompts import (
    SYSTEM_PROMPT,
    EXTRACTION_PROMPT,
    VALIDATION_PROMPT
)

logger = logging.getLogger(__name__)


class StoryExtractor:
    """Extract user stories from meeting transcripts using LLM."""
    
    def __init__(
        self,
        llm_provider: str = "openai",
        model: str = "gpt-4",
        api_key: str = None,
        temperature: float = 0.3
    ):
        """
        Initialize story extractor.
        
        Args:
            llm_provider: LLM provider (openai or anthropic)
            model: Model name
            api_key: API key for the provider
            temperature: Temperature for generation (lower = more deterministic)
        """
        self.llm_provider = llm_provider.lower()
        self.model = model
        self.temperature = temperature
        
        # Initialize LLM
        if self.llm_provider == "openai":
            self.llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                api_key=api_key
            )
        elif self.llm_provider == "anthropic":
            self.llm = ChatAnthropic(
                model=model,
                temperature=temperature,
                api_key=api_key
            )
        else:
            raise ValueError(f"Unsupported LLM provider: {llm_provider}")
        
        logger.info(f"Initialized StoryExtractor with {llm_provider}/{model}")
    
    def extract_stories(self, transcript: str) -> Dict[str, Any]:
        """
        Extract user stories from transcript.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            Dictionary containing extracted stories and metadata
        """
        try:
            logger.info("Extracting stories from transcript...")
            
            # Prepare messages
            messages = [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=EXTRACTION_PROMPT.format(transcript=transcript))
            ]
            
            # Get response from LLM
            response = self.llm.invoke(messages)
            
            # Parse JSON response
            try:
                result = json.loads(response.content)
                logger.info(f"Extracted {len(result.get('stories', []))} stories")
                return result
            except json.JSONDecodeError as e:
                logger.error(f"Failed to parse LLM response as JSON: {e}")
                # Try to extract JSON from markdown code blocks
                content = response.content
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0].strip()
                    result = json.loads(json_str)
                    return result
                elif "```" in content:
                    json_str = content.split("```")[1].split("```")[0].strip()
                    result = json.loads(json_str)
                    return result
                else:
                    raise
                    
        except Exception as e:
            logger.error(f"Error extracting stories: {e}")
            raise
    
    def validate_stories(self, stories: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Validate and refine extracted stories.
        
        Args:
            stories: List of extracted stories
            
        Returns:
            Validation results and recommendations
        """
        try:
            logger.info("Validating extracted stories...")
            
            stories_json = json.dumps(stories, indent=2)
            
            messages = [
                SystemMessage(content=SYSTEM_PROMPT),
                HumanMessage(content=VALIDATION_PROMPT.format(stories=stories_json))
            ]
            
            response = self.llm.invoke(messages)
            
            logger.info("Story validation complete")
            return {
                'validation_feedback': response.content,
                'original_stories': stories
            }
            
        except Exception as e:
            logger.error(f"Error validating stories: {e}")
            raise
    
    def extract_and_validate(self, transcript: str) -> Dict[str, Any]:
        """
        Extract stories and validate them in one step.
        
        Args:
            transcript: Meeting transcript text
            
        Returns:
            Dictionary with extracted and validated stories
        """
        # Extract stories
        extraction_result = self.extract_stories(transcript)
        
        # Validate stories
        stories = extraction_result.get('stories', [])
        if stories:
            validation_result = self.validate_stories(stories)
            extraction_result['validation'] = validation_result
        
        return extraction_result
    
    def format_story_for_jira(self, story: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format extracted story for Jira creation.
        
        Args:
            story: Extracted story dictionary
            
        Returns:
            Formatted story ready for Jira
        """
        # Build description with acceptance criteria
        description_parts = [story.get('description', '')]
        
        acceptance_criteria = story.get('acceptance_criteria', [])
        if acceptance_criteria:
            description_parts.append("\n\n*Acceptance Criteria:*")
            for idx, criterion in enumerate(acceptance_criteria, 1):
                description_parts.append(f"{idx}. {criterion}")
        
        dependencies = story.get('dependencies', [])
        if dependencies:
            description_parts.append("\n\n*Dependencies:*")
            for dep in dependencies:
                description_parts.append(f"- {dep}")
        
        notes = story.get('notes', '')
        if notes:
            description_parts.append(f"\n\n*Notes:*\n{notes}")
        
        # Map priority
        priority_map = {
            'High': 'High',
            'Medium': 'Medium',
            'Low': 'Low',
            'Urgent': 'Highest',
            'Critical': 'Highest'
        }
        priority = priority_map.get(story.get('priority', 'Medium'), 'Medium')
        
        # Prepare labels
        labels = []
        story_type = story.get('story_type', 'Feature')
        if story_type:
            labels.append(story_type.replace(' ', '-').lower())
        
        return {
            'title': story.get('title', 'Untitled Story'),
            'description': '\n'.join(description_parts),
            'priority': priority,
            'assignee': story.get('mentioned_assignee'),
            'labels': labels,
            'story_type': story_type
        }
    
    def batch_format_for_jira(
        self,
        extraction_result: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """
        Format all extracted stories for Jira.
        
        Args:
            extraction_result: Result from extract_stories
            
        Returns:
            List of formatted stories ready for Jira
        """
        stories = extraction_result.get('stories', [])
        return [self.format_story_for_jira(story) for story in stories]

# Made with Bob
