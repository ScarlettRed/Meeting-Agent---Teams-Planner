"""
Configuration management for the Meeting Transcript Agent.
"""
import os
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Task Management System Selection
    task_system: str = Field(default="jira", env="TASK_SYSTEM")
    
    # Jira Configuration
    jira_url: Optional[str] = Field(default=None, env="JIRA_URL")
    jira_email: Optional[str] = Field(default=None, env="JIRA_EMAIL")
    jira_api_token: Optional[str] = Field(default=None, env="JIRA_API_TOKEN")
    jira_project_key: Optional[str] = Field(default=None, env="JIRA_PROJECT_KEY")
    
    # Microsoft Teams Planner Configuration
    planner_tenant_id: Optional[str] = Field(default=None, env="PLANNER_TENANT_ID")
    planner_client_id: Optional[str] = Field(default=None, env="PLANNER_CLIENT_ID")
    planner_client_secret: Optional[str] = Field(default=None, env="PLANNER_CLIENT_SECRET")
    planner_plan_id: Optional[str] = Field(default=None, env="PLANNER_PLAN_ID")
    planner_bucket_id: Optional[str] = Field(default=None, env="PLANNER_BUCKET_ID")
    
    # LLM Configuration
    llm_provider: str = Field(default="openai", env="LLM_PROVIDER")
    llm_model: str = Field(default="gpt-4", env="LLM_MODEL")
    openai_api_key: Optional[str] = Field(default=None, env="OPENAI_API_KEY")
    anthropic_api_key: Optional[str] = Field(default=None, env="ANTHROPIC_API_KEY")
    
    # Agent Configuration
    max_retries: int = Field(default=3, env="MAX_RETRIES")
    story_point_scale: str = Field(default="1,2,3,5,8,13,21", env="STORY_POINT_SCALE")
    default_assignee: Optional[str] = Field(default=None, env="DEFAULT_ASSIGNEE")
    log_level: str = Field(default="INFO", env="LOG_LEVEL")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False
    
    @validator("task_system")
    def validate_task_system(cls, v):
        """Validate task management system is supported."""
        allowed = ["jira", "planner"]
        if v.lower() not in allowed:
            raise ValueError(f"Task system must be one of {allowed}")
        return v.lower()
    
    @validator("llm_provider")
    def validate_llm_provider(cls, v):
        """Validate LLM provider is supported."""
        allowed = ["openai", "anthropic"]
        if v.lower() not in allowed:
            raise ValueError(f"LLM provider must be one of {allowed}")
        return v.lower()
    
    @validator("openai_api_key", "anthropic_api_key")
    def validate_api_keys(cls, v, values):
        """Ensure appropriate API key is provided based on provider."""
        provider = values.get("llm_provider", "openai")
        if provider == "openai" and not values.get("openai_api_key"):
            raise ValueError("OPENAI_API_KEY is required when using OpenAI provider")
        if provider == "anthropic" and not values.get("anthropic_api_key"):
            raise ValueError("ANTHROPIC_API_KEY is required when using Anthropic provider")
        return v
    
    def get_story_point_scale(self) -> List[int]:
        """Parse and return story point scale as list of integers."""
        return [int(x.strip()) for x in self.story_point_scale.split(",")]
    
    def get_llm_api_key(self) -> str:
        """Get the appropriate API key based on provider."""
        if self.llm_provider == "openai":
            if not self.openai_api_key:
                raise ValueError("OpenAI API key is not configured")
            return self.openai_api_key
        elif self.llm_provider == "anthropic":
            if not self.anthropic_api_key:
                raise ValueError("Anthropic API key is not configured")
            return self.anthropic_api_key
        raise ValueError(f"Unknown LLM provider: {self.llm_provider}")
    
    def validate_task_system_config(self):
        """Validate that required credentials are provided for the selected task system."""
        if self.task_system == "jira":
            if not all([self.jira_url, self.jira_email, self.jira_api_token, self.jira_project_key]):
                raise ValueError("JIRA configuration is incomplete. Required: JIRA_URL, JIRA_EMAIL, JIRA_API_TOKEN, JIRA_PROJECT_KEY")
        elif self.task_system == "planner":
            if not all([self.planner_tenant_id, self.planner_client_id, self.planner_client_secret, self.planner_plan_id]):
                raise ValueError("Planner configuration is incomplete. Required: PLANNER_TENANT_ID, PLANNER_CLIENT_ID, PLANNER_CLIENT_SECRET, PLANNER_PLAN_ID")


def load_settings() -> Settings:
    """Load and return application settings."""
    return Settings()

# Made with Bob
