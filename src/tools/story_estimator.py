"""
Story point estimation tool using LLM.
"""
import json
import logging
from typing import Dict, List, Any, Optional
from langchain.chat_models import ChatOpenAI, ChatAnthropic
from langchain.schema import HumanMessage, SystemMessage

from ..prompts.estimation_prompts import (
    ESTIMATION_SYSTEM_PROMPT,
    ESTIMATION_PROMPT,
    BATCH_ESTIMATION_PROMPT,
    REFINEMENT_PROMPT
)

logger = logging.getLogger(__name__)


class StoryEstimator:
    """Estimate story points for user stories using LLM."""
    
    def __init__(
        self,
        llm_provider: str = "openai",
        model: str = "gpt-4",
        api_key: Optional[str] = None,
        temperature: float = 0.2,
        story_point_scale: List[int] = None
    ):
        """
        Initialize story estimator.
        
        Args:
            llm_provider: LLM provider (openai or anthropic)
            model: Model name
            api_key: API key for the provider
            temperature: Temperature for generation (lower = more consistent)
            story_point_scale: Valid story point values (Fibonacci by default)
        """
        self.llm_provider = llm_provider.lower()
        self.model = model
        self.temperature = temperature
        self.story_point_scale = story_point_scale or [1, 2, 3, 5, 8, 13, 21]
        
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
        
        logger.info(f"Initialized StoryEstimator with {llm_provider}/{model}")
    
    def estimate_story(self, story: Dict[str, Any]) -> Dict[str, Any]:
        """
        Estimate story points for a single story.
        
        Args:
            story: Story dictionary with title, description, etc.
            
        Returns:
            Dictionary with story points and estimation details
        """
        try:
            logger.info(f"Estimating story points for: {story.get('title', 'Untitled')}")
            
            # Prepare prompt
            prompt = ESTIMATION_PROMPT.format(
                title=story.get('title', 'Untitled'),
                description=story.get('description', 'No description'),
                acceptance_criteria=json.dumps(story.get('acceptance_criteria', []), indent=2),
                story_type=story.get('story_type', 'Feature'),
                dependencies=json.dumps(story.get('dependencies', []), indent=2)
            )
            
            messages = [
                SystemMessage(content=ESTIMATION_SYSTEM_PROMPT),
                HumanMessage(content=prompt)
            ]
            
            # Get response
            response = self.llm.invoke(messages)
            
            # Parse JSON response
            try:
                result = json.loads(response.content)
            except json.JSONDecodeError:
                # Try to extract JSON from markdown
                content = response.content
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0].strip()
                    result = json.loads(json_str)
                elif "```" in content:
                    json_str = content.split("```")[1].split("```")[0].strip()
                    result = json.loads(json_str)
                else:
                    raise
            
            # Validate story points
            story_points = result.get('story_points', 5)
            if story_points not in self.story_point_scale:
                logger.warning(
                    f"Story points {story_points} not in scale {self.story_point_scale}. "
                    f"Using closest value."
                )
                story_points = min(self.story_point_scale, key=lambda x: abs(x - story_points))
                result['story_points'] = story_points
            
            logger.info(f"Estimated {story_points} story points")
            return result
            
        except Exception as e:
            logger.error(f"Error estimating story: {e}")
            # Return default estimate
            return {
                'story_points': 5,
                'confidence': 'Low',
                'reasoning': f'Error during estimation: {str(e)}',
                'complexity_factors': [],
                'risks': ['Estimation failed'],
                'recommendations': 'Manual review required'
            }
    
    def estimate_batch(self, stories: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Estimate story points for multiple stories.
        
        Args:
            stories: List of story dictionaries
            
        Returns:
            List of estimation results
        """
        try:
            logger.info(f"Estimating story points for {len(stories)} stories...")
            
            # Format stories for batch estimation
            stories_text = json.dumps(stories, indent=2)
            
            prompt = BATCH_ESTIMATION_PROMPT.format(stories=stories_text)
            
            messages = [
                SystemMessage(content=ESTIMATION_SYSTEM_PROMPT),
                HumanMessage(content=prompt)
            ]
            
            # Get response
            response = self.llm.invoke(messages)
            
            # Parse JSON response
            try:
                results = json.loads(response.content)
            except json.JSONDecodeError:
                # Try to extract JSON from markdown
                content = response.content
                if "```json" in content:
                    json_str = content.split("```json")[1].split("```")[0].strip()
                    results = json.loads(json_str)
                elif "```" in content:
                    json_str = content.split("```")[1].split("```")[0].strip()
                    results = json.loads(json_str)
                else:
                    # Fallback to individual estimation
                    logger.warning("Batch estimation failed, falling back to individual estimation")
                    return [self.estimate_story(story) for story in stories]
            
            # Validate and normalize results
            if isinstance(results, list):
                for result in results:
                    story_points = result.get('story_points', 5)
                    if story_points not in self.story_point_scale:
                        story_points = min(self.story_point_scale, key=lambda x: abs(x - story_points))
                        result['story_points'] = story_points
                
                logger.info(f"Batch estimation complete for {len(results)} stories")
                return results
            else:
                logger.warning("Unexpected batch estimation response format")
                return [self.estimate_story(story) for story in stories]
                
        except Exception as e:
            logger.error(f"Error in batch estimation: {e}")
            # Fallback to individual estimation
            return [self.estimate_story(story) for story in stories]
    
    def refine_estimates(
        self,
        stories_with_estimates: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """
        Refine story point estimates for consistency.
        
        Args:
            stories_with_estimates: Stories with initial estimates
            
        Returns:
            Refinement recommendations
        """
        try:
            logger.info("Refining story point estimates...")
            
            estimates_text = json.dumps(stories_with_estimates, indent=2)
            
            prompt = REFINEMENT_PROMPT.format(estimates=estimates_text)
            
            messages = [
                SystemMessage(content=ESTIMATION_SYSTEM_PROMPT),
                HumanMessage(content=prompt)
            ]
            
            response = self.llm.invoke(messages)
            
            logger.info("Estimate refinement complete")
            return {
                'refinement_feedback': response.content,
                'original_estimates': stories_with_estimates
            }
            
        except Exception as e:
            logger.error(f"Error refining estimates: {e}")
            return {
                'refinement_feedback': f'Error during refinement: {str(e)}',
                'original_estimates': stories_with_estimates
            }
    
    def add_estimates_to_stories(
        self,
        stories: List[Dict[str, Any]],
        use_batch: bool = True
    ) -> List[Dict[str, Any]]:
        """
        Add story point estimates to stories.
        
        Args:
            stories: List of stories without estimates
            use_batch: Whether to use batch estimation (faster but less detailed)
            
        Returns:
            Stories with added story_points field
        """
        if use_batch and len(stories) > 1:
            estimates = self.estimate_batch(stories)
            
            # Merge estimates with stories
            for story, estimate in zip(stories, estimates):
                story['story_points'] = estimate.get('story_points', 5)
                story['estimation_confidence'] = estimate.get('confidence', 'Medium')
                story['estimation_reasoning'] = estimate.get('reasoning', '')
        else:
            # Individual estimation
            for story in stories:
                estimate = self.estimate_story(story)
                story['story_points'] = estimate.get('story_points', 5)
                story['estimation_confidence'] = estimate.get('confidence', 'Medium')
                story['estimation_reasoning'] = estimate.get('reasoning', '')
        
        return stories

# Made with Bob
