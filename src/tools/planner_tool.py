"""
Microsoft Teams Planner integration tool for creating and managing tasks.
"""
import logging
from typing import Dict, List, Optional, Any
import requests
from datetime import datetime, timedelta

logger = logging.getLogger(__name__)


class PlannerTool:
    """Tool for interacting with Microsoft Teams Planner via Microsoft Graph API."""
    
    def __init__(
        self,
        tenant_id: str,
        client_id: str,
        client_secret: str,
        plan_id: str,
        max_retries: int = 3
    ):
        """
        Initialize Planner tool.
        
        Args:
            tenant_id: Azure AD tenant ID
            client_id: Azure AD application (client) ID
            client_secret: Azure AD client secret
            plan_id: Default Planner plan ID
            max_retries: Maximum number of retry attempts
        """
        self.tenant_id = tenant_id
        self.client_id = client_id
        self.client_secret = client_secret
        self.plan_id = plan_id
        self.max_retries = max_retries
        self.access_token = None
        self.graph_endpoint = "https://graph.microsoft.com/v1.0"
        
        # Authenticate and get access token
        self._authenticate()
        logger.info("Successfully connected to Microsoft Graph API")
    
    def _authenticate(self):
        """Authenticate with Microsoft Graph API and get access token."""
        try:
            token_url = f"https://login.microsoftonline.com/{self.tenant_id}/oauth2/v2.0/token"
            
            token_data = {
                'grant_type': 'client_credentials',
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'scope': 'https://graph.microsoft.com/.default'
            }
            
            response = requests.post(token_url, data=token_data)
            response.raise_for_status()
            
            self.access_token = response.json()['access_token']
            logger.info("Successfully authenticated with Microsoft Graph API")
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to authenticate with Microsoft Graph API: {e}")
            raise
    
    def _get_headers(self) -> Dict[str, str]:
        """Get headers for API requests."""
        return {
            'Authorization': f'Bearer {self.access_token}',
            'Content-Type': 'application/json'
        }
    
    def _map_priority(self, priority: str) -> int:
        """
        Map priority string to Planner priority value.
        
        Args:
            priority: Priority string (High, Medium, Low)
            
        Returns:
            Planner priority value (1-10, where 1 is urgent)
        """
        priority_map = {
            'High': 1,
            'Medium': 5,
            'Low': 9
        }
        return priority_map.get(priority, 5)
    
    def create_task(
        self,
        title: str,
        description: str,
        story_points: Optional[int] = None,
        priority: str = "Medium",
        assignee: Optional[str] = None,
        bucket_id: Optional[str] = None,
        due_date: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Create a task in Microsoft Planner.
        
        Args:
            title: Task title
            description: Task description
            story_points: Story point estimate (added to title)
            priority: Priority level (High, Medium, Low)
            assignee: Assignee user ID or email
            bucket_id: Bucket ID to organize tasks
            due_date: Due date in ISO format
            
        Returns:
            Dictionary with task details including ID and URL
        """
        try:
            # Add story points to title if provided
            task_title = f"{title} [{story_points} pts]" if story_points else title
            
            # Prepare task data
            task_data = {
                'planId': self.plan_id,
                'title': task_title,
                'priority': self._map_priority(priority)
            }
            
            # Add optional fields
            if bucket_id:
                task_data['bucketId'] = bucket_id
            
            if due_date:
                task_data['dueDateTime'] = due_date
            
            # Create the task
            url = f"{self.graph_endpoint}/planner/tasks"
            response = requests.post(
                url,
                headers=self._get_headers(),
                json=task_data
            )
            response.raise_for_status()
            task = response.json()
            
            logger.info(f"Created Planner task: {task['id']}")
            
            # Add task details (description)
            if description:
                self._add_task_details(task['id'], description)
            
            # Assign task if assignee specified
            if assignee:
                self._assign_task(task['id'], assignee, task.get('@odata.etag'))
            
            return {
                'id': task['id'],
                'title': task_title,
                'url': f"https://tasks.office.com/{self.tenant_id}/Home/Task/{task['id']}",
                'status': 'Created',
                'priority': priority
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to create Planner task: {e}")
            if e.response is not None and hasattr(e.response, 'text'):
                logger.error(f"Response: {e.response.text}")
            raise
    
    def _add_task_details(self, task_id: str, description: str) -> bool:
        """
        Add details (description) to a task.
        
        Args:
            task_id: Task ID
            description: Task description
            
        Returns:
            True if successful, False otherwise
        """
        try:
            url = f"{self.graph_endpoint}/planner/tasks/{task_id}/details"
            
            details_data = {
                'description': description,
                'previewType': 'description'
            }
            
            response = requests.patch(
                url,
                headers=self._get_headers(),
                json=details_data
            )
            response.raise_for_status()
            
            logger.info(f"Added details to task {task_id}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to add details to task {task_id}: {e}")
            return False
    
    def _assign_task(self, task_id: str, assignee: str, etag: Optional[str] = None) -> bool:
        """
        Assign a task to a user.
        
        Args:
            task_id: Task ID
            assignee: User ID or email
            etag: ETag for optimistic concurrency
            
        Returns:
            True if successful, False otherwise
        """
        try:
            # If assignee is an email, get user ID
            user_id = self._get_user_id(assignee) if '@' in assignee else assignee
            
            if not user_id:
                logger.warning(f"Could not find user ID for {assignee}")
                return False
            
            # Get current task to get etag if not provided
            if not etag:
                task_response = requests.get(
                    f"{self.graph_endpoint}/planner/tasks/{task_id}",
                    headers=self._get_headers()
                )
                task_response.raise_for_status()
                etag = task_response.json().get('@odata.etag')
            
            if not etag:
                logger.error(f"Could not get etag for task {task_id}")
                return False
            
            url = f"{self.graph_endpoint}/planner/tasks/{task_id}"
            
            headers = self._get_headers()
            headers['If-Match'] = etag
            
            assignment_data = {
                'assignments': {
                    user_id: {
                        '@odata.type': '#microsoft.graph.plannerAssignment',
                        'orderHint': ' !'
                    }
                }
            }
            
            response = requests.patch(
                url,
                headers=headers,
                json=assignment_data
            )
            response.raise_for_status()
            
            logger.info(f"Assigned task {task_id} to {assignee}")
            return True
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to assign task {task_id} to {assignee}: {e}")
            return False
    
    def _get_user_id(self, email: str) -> Optional[str]:
        """
        Get user ID from email address.
        
        Args:
            email: User email address
            
        Returns:
            User ID or None if not found
        """
        try:
            url = f"{self.graph_endpoint}/users/{email}"
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            
            return response.json()['id']
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get user ID for {email}: {e}")
            return None
    
    def get_plan_info(self) -> Dict[str, Any]:
        """
        Get information about the plan.
        
        Returns:
            Dictionary with plan details
        """
        try:
            url = f"{self.graph_endpoint}/planner/plans/{self.plan_id}"
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            
            plan = response.json()
            return {
                'id': plan['id'],
                'title': plan['title'],
                'owner': plan.get('owner'),
                'created': plan.get('createdDateTime')
            }
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get plan info: {e}")
            raise
    
    def get_buckets(self) -> List[Dict[str, Any]]:
        """
        Get all buckets in the plan.
        
        Returns:
            List of bucket details
        """
        try:
            url = f"{self.graph_endpoint}/planner/plans/{self.plan_id}/buckets"
            response = requests.get(url, headers=self._get_headers())
            response.raise_for_status()
            
            buckets = response.json().get('value', [])
            return [
                {
                    'id': bucket['id'],
                    'name': bucket['name'],
                    'orderHint': bucket.get('orderHint')
                }
                for bucket in buckets
            ]
            
        except requests.exceptions.RequestException as e:
            logger.error(f"Failed to get buckets: {e}")
            return []
    
    def bulk_create_tasks(
        self,
        tasks: List[Dict[str, Any]],
        bucket_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """
        Create multiple tasks in bulk.
        
        Args:
            tasks: List of task dictionaries with title, description, etc.
            bucket_id: Optional bucket ID to organize all tasks
            
        Returns:
            List of created task details
        """
        created_tasks = []
        
        for idx, task in enumerate(tasks, 1):
            try:
                logger.info(f"Creating task {idx}/{len(tasks)}: {task.get('title', 'Untitled')}")
                
                task_details = self.create_task(
                    title=task.get('title', 'Untitled Task'),
                    description=task.get('description', ''),
                    story_points=task.get('story_points'),
                    priority=task.get('priority', 'Medium'),
                    assignee=task.get('assignee'),
                    bucket_id=bucket_id or task.get('bucket_id'),
                    due_date=task.get('due_date')
                )
                
                created_tasks.append(task_details)
                
            except Exception as e:
                logger.error(f"Failed to create task {idx}: {e}")
                created_tasks.append({
                    'error': str(e),
                    'task': task.get('title', 'Unknown')
                })
        
        return created_tasks
    
    def test_connection(self) -> bool:
        """
        Test the Microsoft Graph API connection.
        
        Returns:
            True if connection is successful, False otherwise
        """
        try:
            # Try to get plan info as a connection test
            self.get_plan_info()
            logger.info("Microsoft Graph API connection test successful")
            return True
        except Exception as e:
            logger.error(f"Microsoft Graph API connection test failed: {e}")
            return False


# Made with Bob