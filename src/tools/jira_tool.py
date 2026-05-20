"""
Jira integration tool for creating and managing issues.
"""
import logging
from typing import Dict, List, Optional, Any
from jira import JIRA
from jira.exceptions import JIRAError

logger = logging.getLogger(__name__)


class JiraTool:
    """Tool for interacting with Jira API."""
    
    def __init__(
        self,
        jira_url: str,
        email: str,
        api_token: str,
        project_key: str,
        max_retries: int = 3
    ):
        """
        Initialize Jira tool.
        
        Args:
            jira_url: Jira instance URL
            email: User email for authentication
            api_token: API token for authentication
            project_key: Default project key
            max_retries: Maximum number of retry attempts
        """
        self.jira_url = jira_url
        self.email = email
        self.project_key = project_key
        self.max_retries = max_retries
        
        try:
            self.jira = JIRA(
                server=jira_url,
                basic_auth=(email, api_token)
            )
            logger.info(f"Successfully connected to Jira: {jira_url}")
        except JIRAError as e:
            logger.error(f"Failed to connect to Jira: {e}")
            raise
    
    def create_user_story(
        self,
        title: str,
        description: str,
        story_points: Optional[int] = None,
        priority: str = "Medium",
        assignee: Optional[str] = None,
        labels: Optional[List[str]] = None,
        components: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a user story in Jira.
        
        Args:
            title: Story title/summary
            description: Story description
            story_points: Story point estimate
            priority: Priority level (High, Medium, Low)
            assignee: Assignee username or email
            labels: List of labels
            components: List of component names
            
        Returns:
            Dictionary with issue details including key and URL
        """
        try:
            # Prepare issue fields
            issue_dict = {
                'project': {'key': self.project_key},
                'summary': title,
                'description': description,
                'issuetype': {'name': 'Story'},
                'priority': {'name': priority}
            }
            
            # Add optional fields
            if labels:
                issue_dict['labels'] = labels
            
            if components:
                issue_dict['components'] = [{'name': comp} for comp in components]
            
            # Create the issue
            issue = self.jira.create_issue(fields=issue_dict)
            logger.info(f"Created Jira issue: {issue.key}")
            
            # Assign story points if provided
            if story_points is not None:
                self.assign_story_points(issue.key, story_points)
            
            # Assign to user if specified
            if assignee:
                self.assign_issue(issue.key, assignee)
            
            return {
                'key': issue.key,
                'id': issue.id,
                'url': f"{self.jira_url}/browse/{issue.key}",
                'summary': title,
                'status': 'Created'
            }
            
        except JIRAError as e:
            logger.error(f"Failed to create Jira issue: {e}")
            raise
    
    def assign_story_points(self, issue_key: str, story_points: int) -> bool:
        """
        Assign story points to an issue.
        
        Args:
            issue_key: Jira issue key
            story_points: Story point value
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # Story points field is typically a custom field
            # Common field names: 'customfield_10016', 'Story Points', etc.
            # Try to find the story points field
            issue = self.jira.issue(issue_key)
            
            # Try common story point field names
            story_point_fields = [
                'customfield_10016',  # Common in Jira Cloud
                'customfield_10004',  # Another common field
                'Story Points',
                'storyPoints'
            ]
            
            field_found = False
            for field_name in story_point_fields:
                try:
                    issue.update(fields={field_name: story_points})
                    logger.info(f"Assigned {story_points} story points to {issue_key}")
                    field_found = True
                    break
                except (JIRAError, KeyError):
                    continue
            
            if not field_found:
                logger.warning(
                    f"Could not find story points field for {issue_key}. "
                    "You may need to configure the custom field ID."
                )
                return False
            
            return True
            
        except JIRAError as e:
            logger.error(f"Failed to assign story points to {issue_key}: {e}")
            return False
    
    def assign_issue(self, issue_key: str, assignee: str) -> bool:
        """
        Assign an issue to a user.
        
        Args:
            issue_key: Jira issue key
            assignee: Username or email of assignee
            
        Returns:
            True if successful, False otherwise
        """
        try:
            issue = self.jira.issue(issue_key)
            issue.update(assignee={'name': assignee})
            logger.info(f"Assigned {issue_key} to {assignee}")
            return True
        except JIRAError as e:
            logger.error(f"Failed to assign {issue_key} to {assignee}: {e}")
            return False
    
    def get_project_info(self) -> Dict[str, Any]:
        """
        Get information about the project.
        
        Returns:
            Dictionary with project details
        """
        try:
            project = self.jira.project(self.project_key)
            return {
                'key': project.key,
                'name': project.name,
                'lead': project.lead.displayName if hasattr(project, 'lead') else None,
                'url': f"{self.jira_url}/browse/{project.key}"
            }
        except JIRAError as e:
            logger.error(f"Failed to get project info: {e}")
            raise
    
    def bulk_create_stories(
        self,
        stories: List[Dict[str, Any]]
    ) -> List[Dict[str, Any]]:
        """
        Create multiple user stories in bulk.
        
        Args:
            stories: List of story dictionaries with title, description, etc.
            
        Returns:
            List of created issue details
        """
        created_issues = []
        
        for idx, story in enumerate(stories, 1):
            try:
                logger.info(f"Creating story {idx}/{len(stories)}: {story.get('title', 'Untitled')}")
                
                issue_details = self.create_user_story(
                    title=story.get('title', 'Untitled Story'),
                    description=story.get('description', ''),
                    story_points=story.get('story_points'),
                    priority=story.get('priority', 'Medium'),
                    assignee=story.get('assignee'),
                    labels=story.get('labels'),
                    components=story.get('components')
                )
                
                created_issues.append(issue_details)
                
            except Exception as e:
                logger.error(f"Failed to create story {idx}: {e}")
                created_issues.append({
                    'error': str(e),
                    'story': story.get('title', 'Unknown')
                })
        
        return created_issues
    
    def test_connection(self) -> bool:
        """
        Test the Jira connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            self.jira.myself()
            logger.info("Jira connection test successful")
            return True
        except JIRAError as e:
            logger.error(f"Jira connection test failed: {e}")
            return False

# Made with Bob
