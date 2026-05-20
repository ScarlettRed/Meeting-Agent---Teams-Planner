"""
Main entry point for the Meeting Transcript Agent.
"""
import argparse
import json
import sys
from pathlib import Path
from dotenv import load_dotenv

from src.config import load_settings
from src.agent import MeetingTranscriptAgent
from src.utils.logger import setup_logger


def main():
    """Main function to run the agent."""
    
    # Load environment variables
    load_dotenv()
    
    # Parse command line arguments
    parser = argparse.ArgumentParser(
        description="AI Agent for analyzing meeting transcripts and creating tasks in Jira or Teams Planner"
    )
    parser.add_argument(
        "transcript",
        type=str,
        help="Path to the meeting transcript file"
    )
    parser.add_argument(
        "--no-tasks",
        action="store_true",
        help="Extract stories without creating tasks in Jira/Planner"
    )
    parser.add_argument(
        "--no-jira",
        action="store_true",
        help="(Deprecated: use --no-tasks) Extract stories without creating Jira issues"
    )
    parser.add_argument(
        "--validate",
        action="store_true",
        help="Validate extracted stories"
    )
    parser.add_argument(
        "--refine",
        action="store_true",
        help="Refine story point estimates"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file for results (JSON format)"
    )
    parser.add_argument(
        "--test-connection",
        action="store_true",
        help="Test connections to Jira and LLM"
    )
    parser.add_argument(
        "--project-info",
        action="store_true",
        help="Display Jira project information"
    )
    
    args = parser.parse_args()
    
    try:
        # Load settings
        settings = load_settings()
        
        # Setup logger
        logger = setup_logger(level=settings.log_level)
        
        # Initialize agent
        logger.info("Initializing Meeting Transcript Agent...")
        agent = MeetingTranscriptAgent(settings)
        
        # Test connection if requested
        if args.test_connection:
            logger.info("Testing connections...")
            results = agent.test_connections()
            print("\n=== Connection Test Results ===")
            task_system = settings.task_system.capitalize()
            task_key = 'jira' if settings.task_system == 'jira' else 'planner'
            print(f"{task_system}: {'✓ Connected' if results.get(task_key) else '✗ Failed'}")
            print(f"LLM:  {'✓ Connected' if results['llm'] else '✗ Failed'}")
            return 0 if all(results.values()) else 1
        
        # Show project info if requested
        if args.project_info:
            logger.info("Fetching project/plan information...")
            info = agent.get_project_info()
            task_system = settings.task_system.capitalize()
            print(f"\n=== {task_system} Information ===")
            if settings.task_system == 'jira':
                print(f"Key:  {info['key']}")
                print(f"Name: {info['name']}")
                print(f"Lead: {info.get('lead', 'N/A')}")
                print(f"URL:  {info['url']}")
            else:  # planner
                print(f"ID:    {info['id']}")
                print(f"Title: {info['title']}")
                print(f"Owner: {info.get('owner', 'N/A')}")
            return 0
        
        # Validate transcript file exists
        transcript_path = Path(args.transcript)
        if not transcript_path.exists():
            logger.error(f"Transcript file not found: {args.transcript}")
            return 1
        
        # Process transcript
        logger.info(f"Processing transcript: {args.transcript}")
        print(f"\n🤖 Processing transcript: {args.transcript}")
        print("=" * 60)
        
        # Support both --no-tasks and --no-jira (deprecated)
        create_tasks = not (args.no_tasks or args.no_jira)
        
        results = agent.process_transcript(
            transcript_path=str(transcript_path),
            create_jira_issues=create_tasks,
            validate_stories=args.validate,
            refine_estimates=args.refine
        )
        
        # Display results
        print(f"\n✓ Status: {results['status']}")
        print(f"✓ Extracted Stories: {results.get('extracted_stories_count', 0)}")
        
        if results.get('meeting_summary'):
            print(f"\n📝 Meeting Summary:")
            print(f"   {results['meeting_summary']}")
        
        if results.get('action_items'):
            print(f"\n📋 Action Items:")
            for item in results['action_items']:
                print(f"   • {item}")
        
        if results.get('unclear_items'):
            print(f"\n⚠️  Items Needing Clarification:")
            for item in results['unclear_items']:
                print(f"   • {item}")
        
        if results.get('stories'):
            print(f"\n📊 User Stories:")
            for idx, story in enumerate(results['stories'], 1):
                print(f"\n   {idx}. {story.get('title', 'Untitled')}")
                print(f"      Story Points: {story.get('story_points', 'N/A')}")
                print(f"      Priority: {story.get('priority', 'N/A')}")
                print(f"      Type: {story.get('story_type', 'N/A')}")
        
        if results.get('created_issues'):
            task_system = settings.task_system.capitalize()
            print(f"\n🎫 Created {task_system} Tasks:")
            for issue in results['created_issues']:
                # Handle both Jira (key) and Planner (id) responses
                if 'key' in issue:  # Jira
                    print(f"   • {issue['key']}: {issue['summary']}")
                    print(f"     {issue['url']}")
                elif 'id' in issue:  # Planner
                    print(f"   • {issue['title']}")
                    print(f"     {issue['url']}")
                else:
                    print(f"   ✗ Failed: {issue.get('task', issue.get('story', 'Unknown'))}")
                    print(f"     Error: {issue.get('error', 'Unknown error')}")
        
        # Save results to file if requested
        if args.output:
            output_path = Path(args.output)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
            print(f"\n💾 Results saved to: {output_path}")
        
        print("\n" + "=" * 60)
        print(f"✓ {results.get('message', 'Processing complete')}")
        
        return 0
        
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        print(f"\n✗ Error: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())

# Made with Bob
