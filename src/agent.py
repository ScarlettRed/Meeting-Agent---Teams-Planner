"""
Main agent orchestration for meeting transcript analysis and task creation.
"""
import logging
from typing import Dict, List, Any, Optional, Union
from pathlib import Path

from .config import Settings
from .transcript_parser import TranscriptParser
from .tools.story_extractor import StoryExtractor
from .tools.story_estimator import StoryEstimator
from .tools.jira_tool import JiraTool
from .tools.planner_tool import PlannerTool
from .utils.logger import setup_logger

logger = logging.getLogger(__name__)


class MeetingTranscriptAgent:
    """
    AI Agent for analyzing meeting transcripts and creating tasks in Jira or Teams Planner.
    """
    
    def __init__(self, settings: Settings):
        """
        Initialize the agent with configuration.
        
        Args:
            settings: Application settings
        """
        self.settings = settings
        
        # Setup logger
        self.logger = setup_logger(
            name="meeting_transcript_agent",
            level=settings.log_level
        )
        
        # Validate task system configuration
        settings.validate_task_system_config()
        
        # Initialize components
        self.parser = TranscriptParser()
        
        self.extractor = StoryExtractor(
            llm_provider=settings.llm_provider,
            model=settings.llm_model,
            api_key=settings.get_llm_api_key(),
            temperature=0.3
        )
        
        self.estimator = StoryEstimator(
            llm_provider=settings.llm_provider,
            model=settings.llm_model,
            api_key=settings.get_llm_api_key(),
            temperature=0.2,
            story_point_scale=settings.get_story_point_scale()
        )
        
        # Initialize task management tool based on configuration
        self.task_tool: Union[JiraTool, PlannerTool]
        if settings.task_system == "jira":
            self.task_tool = JiraTool(
                jira_url=settings.jira_url,  # type: ignore
                email=settings.jira_email,  # type: ignore
                api_token=settings.jira_api_token,  # type: ignore
                project_key=settings.jira_project_key,  # type: ignore
                max_retries=settings.max_retries
            )
            self.logger.info("Initialized with Jira integration")
        elif settings.task_system == "planner":
            self.task_tool = PlannerTool(
                tenant_id=settings.planner_tenant_id,  # type: ignore
                client_id=settings.planner_client_id,  # type: ignore
                client_secret=settings.planner_client_secret,  # type: ignore
                plan_id=settings.planner_plan_id,  # type: ignore
                max_retries=settings.max_retries
            )
            self.logger.info("Initialized with Microsoft Teams Planner integration")
        else:
            raise ValueError(f"Unsupported task system: {settings.task_system}")
        
        self.logger.info("MeetingTranscriptAgent initialized successfully")
    
    def process_transcript(
        self,
        transcript_path: str,
        create_jira_issues: bool = True,
        validate_stories: bool = True,
        refine_estimates: bool = False
    ) -> Dict[str, Any]:
        """
        Process a meeting transcript end-to-end.
        
        Args:
            transcript_path: Path to transcript file
            create_jira_issues: Whether to create Jira issues
            validate_stories: Whether to validate extracted stories
            refine_estimates: Whether to refine story point estimates
            
        Returns:
            Dictionary with processing results
        """
        self.logger.info(f"Processing transcript: {transcript_path}")
        
        results = {
            'transcript_path': transcript_path,
            'status': 'processing',
            'errors': []
        }
        
        try:
            # Step 1: Parse transcript
            self.logger.info("Step 1: Parsing transcript...")
            transcript_text = self.parser.parse(transcript_path)
            
            if not self.parser.validate_transcript(transcript_text):
                raise ValueError("Transcript validation failed - content too short or empty")
            
            results['transcript_length'] = len(transcript_text)
            self.logger.info(f"Parsed {len(transcript_text)} characters")
            
            # Step 2: Extract user stories
            self.logger.info("Step 2: Extracting user stories...")
            extraction_result = self.extractor.extract_stories(transcript_text)
            
            stories = extraction_result.get('stories', [])
            results['extracted_stories_count'] = len(stories)
            results['meeting_summary'] = extraction_result.get('summary', '')
            results['action_items'] = extraction_result.get('action_items', [])
            results['unclear_items'] = extraction_result.get('unclear_items', [])
            
            self.logger.info(f"Extracted {len(stories)} user stories")
            
            if not stories:
                self.logger.warning("No stories extracted from transcript")
                results['status'] = 'completed'
                results['message'] = 'No user stories found in transcript'
                return results
            
            # Step 3: Validate stories (optional)
            if validate_stories:
                self.logger.info("Step 3: Validating stories...")
                validation_result = self.extractor.validate_stories(stories)
                results['validation'] = validation_result
            
            # Step 4: Estimate story points
            self.logger.info("Step 4: Estimating story points...")
            stories_with_estimates = self.estimator.add_estimates_to_stories(
                stories,
                use_batch=len(stories) > 3
            )
            
            results['stories'] = stories_with_estimates
            
            # Step 5: Refine estimates (optional)
            if refine_estimates:
                self.logger.info("Step 5: Refining estimates...")
                refinement = self.estimator.refine_estimates(stories_with_estimates)
                results['refinement'] = refinement
            
            # Step 6: Create tasks in task management system
            if create_jira_issues:
                task_system_name = "Jira" if self.settings.task_system == "jira" else "Planner"
                self.logger.info(f"Step 6: Creating {task_system_name} tasks...")
                
                # Format stories for task system
                formatted_stories = []
                for story in stories_with_estimates:
                    formatted = self.extractor.format_story_for_jira(story)
                    formatted['story_points'] = story.get('story_points')
                    formatted_stories.append(formatted)
                
                # Create tasks using the appropriate tool
                if self.settings.task_system == "jira":
                    created_issues = self.task_tool.bulk_create_stories(formatted_stories)  # type: ignore
                    results['created_issues'] = created_issues
                    results['created_issues_count'] = len([
                        issue for issue in created_issues if 'key' in issue
                    ])
                else:  # planner
                    created_tasks = self.task_tool.bulk_create_tasks(  # type: ignore
                        formatted_stories,
                        bucket_id=self.settings.planner_bucket_id
                    )
                    results['created_issues'] = created_tasks
                    results['created_issues_count'] = len([
                        task for task in created_tasks if 'id' in task
                    ])
                
                self.logger.info(
                    f"Created {results['created_issues_count']} {task_system_name} tasks"
                )
            
            results['status'] = 'completed'
            task_system_name = "Jira" if self.settings.task_system == "jira" else "Planner"
            results['message'] = f"Successfully processed transcript and created {results.get('created_issues_count', 0)} {task_system_name} tasks"
            
        except Exception as e:
            self.logger.error(f"Error processing transcript: {e}", exc_info=True)
            results['status'] = 'failed'
            results['errors'].append(str(e))
            raise
        
        return results
    
    def process_transcript_text(
        self,
        transcript_text: str,
        create_jira_issues: bool = True
    ) -> Dict[str, Any]:
        """
        Process transcript text directly (without file).
        
        Args:
            transcript_text: Transcript text content
            create_jira_issues: Whether to create Jira issues
            
        Returns:
            Dictionary with processing results
        """
        self.logger.info("Processing transcript text...")
        
        results = {
            'status': 'processing',
            'errors': []
        }
        
        try:
            # Validate transcript
            if not self.parser.validate_transcript(transcript_text):
                raise ValueError("Transcript validation failed - content too short or empty")
            
            # Extract stories
            extraction_result = self.extractor.extract_stories(transcript_text)
            stories = extraction_result.get('stories', [])
            
            if not stories:
                results['status'] = 'completed'
                results['message'] = 'No user stories found in transcript'
                return results
            
            # Estimate story points
            stories_with_estimates = self.estimator.add_estimates_to_stories(stories)
            results['stories'] = stories_with_estimates
            
            # Create tasks in task management system
            if create_jira_issues:
                formatted_stories = []
                for story in stories_with_estimates:
                    formatted = self.extractor.format_story_for_jira(story)
                    formatted['story_points'] = story.get('story_points')
                    formatted_stories.append(formatted)
                
                # Create tasks using the appropriate tool
                if self.settings.task_system == "jira":
                    created_issues = self.task_tool.bulk_create_stories(formatted_stories)  # type: ignore
                else:  # planner
                    created_issues = self.task_tool.bulk_create_tasks(  # type: ignore
                        formatted_stories,
                        bucket_id=self.settings.planner_bucket_id
                    )
                results['created_issues'] = created_issues
            
            results['status'] = 'completed'
            
        except Exception as e:
            self.logger.error(f"Error processing transcript text: {e}")
            results['status'] = 'failed'
            results['errors'].append(str(e))
            raise
        
        return results
    
    def test_connections(self) -> Dict[str, bool]:
        """
        Test all external connections.
        
        Returns:
            Dictionary with connection test results
        """
        self.logger.info("Testing connections...")
        
        task_system_key = 'jira' if self.settings.task_system == 'jira' else 'planner'
        results = {
            task_system_key: False,
            'llm': False
        }
        
        # Test task management system connection
        try:
            results[task_system_key] = self.task_tool.test_connection()
        except Exception as e:
            self.logger.error(f"{task_system_key.capitalize()} connection test failed: {e}")
        
        # Test LLM connection
        try:
            test_response = self.extractor.llm.invoke([
                {"role": "user", "content": "Test connection. Reply with 'OK'."}
            ])
            results['llm'] = 'ok' in test_response.content.lower()
        except Exception as e:
            self.logger.error(f"LLM connection test failed: {e}")
        
        return results
    
    def get_project_info(self) -> Dict[str, Any]:
        """
        Get project/plan information from the task management system.
        
        Returns:
            Project/plan details
        """
        if self.settings.task_system == 'jira':
            return self.task_tool.get_project_info()  # type: ignore
        else:  # planner
            return self.task_tool.get_plan_info()  # type: ignore

# Made with Bob
