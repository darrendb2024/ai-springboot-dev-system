"""Main entry point for the AI SpringBoot Development System."""

import argparse
import sys
from pathlib import Path
from typing import Optional

from .workflows.development_crew import DevelopmentCrew
from .utils.config import initialize_config, get_config
from .utils.logger import initialize_logger, get_logger
from .utils.human_approval import HumanApprovalManager
from .utils.logging_config import configure_logging
from .utils.observability import (
    init_observability,
    get_langfuse_client,
    flush_langfuse,
)


def setup_environment(config_dir: Optional[Path] = None):
    """Setup the environment and initialize components.
    
    Args:
        config_dir: Optional config directory path
    """
    # Initialize configuration
    initialize_config(config_dir)
    config = get_config()
    
    # Configure logging with CrewAI warning suppression
    configure_logging(
        log_level=config.settings.log_level,
        suppress_crewai_warnings=True  # Suppress harmless event bus warnings
    )
    
    # Initialize logger
    initialize_logger(
        log_level=config.settings.log_level,
        log_file=config.settings.log_file,
        enable_rich=config.settings.enable_rich_console
    )
    
    logger = get_logger()
    logger.info("=" * 80)
    logger.info("AI SpringBoot Development System")
    logger.info("=" * 80)
    logger.info(f"Project: {config.settings.target_project_path}")
    logger.info(f"LLM Provider: {config.settings.default_llm_provider}")
    init_observability()
    if get_langfuse_client():
        logger.info("Observability: Langfuse (CrewAI) + OpenLIT (AutoGen) enabled — traces will appear on Langfuse Cloud")
    else:
        logger.info("Langfuse disabled — traces will NOT appear on Langfuse Cloud. Set LANGFUSE_SECRET_KEY and LANGFUSE_PUBLIC_KEY in config/.env (see docs/LANGFUSE_SETUP.md)")
    logger.info("=" * 80)


def run_development_task(
    task_description: str,
    project_path: Optional[str] = None,
    include_discussion: bool = True,
    auto_fix: bool = True,
    require_approval: bool = True,
    schema_only: bool = False,
):
    """Run a development task.
    
    Args:
        task_description: Description of the task
        project_path: Project path (uses config if not provided)
        include_discussion: Include AutoGen discussions
        auto_fix: Automatically fix issues
        require_approval: Require human approval at checkpoints
        schema_only: Run only Technical Data Expert (document/database design)
    """
    logger = get_logger()
    config = get_config()
    
    # Use project path from config if not provided
    if project_path is None:
        project_path = config.settings.target_project_path
    
    project_path = Path(project_path).resolve()
    if not project_path.exists():
        logger.error(f"Project path does not exist: {project_path}")
        sys.exit(1)
    
    logger.info(f"Target project (files will be edited here): {project_path}")
    logger.info(f"Starting development task: {task_description}")
    
    # Initialize development crew
    crew = DevelopmentCrew(str(project_path))
    
    # Initialize human approval manager
    approval_manager = None
    if require_approval:
        approval_manager = HumanApprovalManager()
    
    # Execute workflow (optionally wrapped in Langfuse span for tracing)
    exit_code = 1
    try:
        langfuse = get_langfuse_client()
        wrapped = False
        if langfuse is not None:
            try:
                with langfuse.start_as_current_observation(
                    as_type="span",
                    name="ai-dev-workflow",
                    metadata={"task": task_description[:200], "project": str(project_path)},
                ):
                    result = _run_workflow_with_approvals(
                        crew, task_description, include_discussion, auto_fix,
                        require_approval, approval_manager, schema_only
                    )
                wrapped = True
            except Exception:
                pass
        if not wrapped:
            result = _run_workflow_with_approvals(
                crew, task_description, include_discussion, auto_fix,
                require_approval, approval_manager, schema_only
            )

        display_results(result)

        if result.get("success"):
            logger.info("Task completed successfully!")
            exit_code = 0
        else:
            logger.error("Task failed!")
            exit_code = 1
    except KeyboardInterrupt:
        logger.warning("Task interrupted by user")
        exit_code = 130
    except Exception as e:
        logger.error(f"Unexpected error: {str(e)}")
        exit_code = 1
    finally:
        flush_langfuse()
    return exit_code


def _run_workflow_with_approvals(
    crew: "DevelopmentCrew",
    task_description: str,
    include_discussion: bool,
    auto_fix: bool,
    require_approval: bool,
    approval_manager: Optional["HumanApprovalManager"],
    schema_only: bool = False,
):
    """Run workflow and handle approvals. Used by run_development_task."""
    result = crew.execute_full_workflow(
        task_description=task_description,
        include_discussion=include_discussion,
        auto_fix=auto_fix,
        schema_only=schema_only,
    )
    if require_approval and approval_manager:
        result = handle_approvals(result, approval_manager, crew)
    return result


def handle_approvals(
    result: dict,
    approval_manager: 'HumanApprovalManager',
    crew: DevelopmentCrew
) -> dict:
    """Handle human approval checkpoints.
    
    Args:
        result: Workflow result
        approval_manager: Approval manager instance
        crew: Development crew instance
        
    Returns:
        Updated result with approval decisions
    """
    logger = get_logger()
    config = get_config()
    human_config = config.get_human_loop_config()
    
    # Approval after analysis
    if human_config.require_approval_analysis and "analysis" in result.get("stages", {}):
        analysis_stage = result["stages"]["analysis"]
        
        approved = approval_manager.request_approval(
            approval_type="Task Analysis",
            details=str(analysis_stage.get("analysis", "")),
            timeout=human_config.approval_timeout
        )
        
        if not approved:
            logger.warning("Task analysis not approved. Stopping workflow.")
            result["success"] = False
            result["stopped_at"] = "analysis"
            return result
    
    # Approval after code review
    if human_config.require_approval_code_review and "review" in result.get("stages", {}):
        review_stage = result["stages"]["review"]
        
        approved = approval_manager.request_approval(
            approval_type="Code Review",
            details=str(review_stage.get("review", "")),
            timeout=human_config.approval_timeout
        )
        
        if not approved:
            logger.warning("Code review not approved. Stopping workflow.")
            result["success"] = False
            result["stopped_at"] = "review"
            return result
    
    # Approval before commit
    if human_config.require_approval_commit and "version_control" in result.get("stages", {}):
        commit_stage = result["stages"]["version_control"]
        
        approved = approval_manager.request_approval(
            approval_type="Git Commit",
            details=str(commit_stage.get("commit_info", "")),
            timeout=human_config.approval_timeout
        )
        
        if approved:
            # Execute the actual commit
            commit_info = commit_stage.get("commit_info", {})
            if isinstance(commit_info, dict):
                commit_msg = commit_info.get("message", "AI-generated commit")
            else:
                commit_msg = str(commit_info)
            
            commit_result = crew.version_control.execute_commit(commit_msg)
            result["stages"]["version_control"]["commit_executed"] = commit_result
        else:
            logger.warning("Commit not approved.")
            result["success"] = False
            result["stopped_at"] = "commit"
    
    return result


def display_results(result: dict):
    """Display workflow results.
    
    Args:
        result: Workflow result dictionary
    """
    logger = get_logger()
    
    logger.info("\n" + "=" * 80)
    logger.info("WORKFLOW RESULTS")
    logger.info("=" * 80)
    
    for stage_name, stage_result in result.get("stages", {}).items():
        logger.info(f"\n{stage_name.upper()}:")
        logger.info("-" * 40)
        
        if isinstance(stage_result, dict):
            logger.info(f"  Success: {stage_result.get('success', False)}")
            if "error" in stage_result:
                logger.error(f"  Error: {stage_result['error']}")
        else:
            logger.info(f"  {stage_result}")
    
    logger.info("\n" + "=" * 80)
    logger.info(f"Overall Success: {result.get('success', False)}")
    if "stopped_at" in result:
        logger.warning(f"Stopped at: {result['stopped_at']}")
    logger.info("=" * 80)


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(
        description="AI SpringBoot Development System",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    
    parser.add_argument(
        "--task",
        "-t",
        required=True,
        help="Task description to implement"
    )
    
    parser.add_argument(
        "--project",
        "-p",
        help="Path to SpringBoot project (uses config default if not specified)"
    )
    
    parser.add_argument(
        "--config-dir",
        "-c",
        help="Path to configuration directory"
    )
    
    parser.add_argument(
        "--no-discussion",
        action="store_true",
        help="Skip AutoGen discussion groups"
    )
    
    parser.add_argument(
        "--no-auto-fix",
        action="store_true",
        help="Don't automatically fix issues found in review"
    )
    
    parser.add_argument(
        "--no-approval",
        action="store_true",
        help="Skip human approval checkpoints"
    )
    
    parser.add_argument(
        "--schema-only",
        action="store_true",
        help="Run only Technical Data Expert for document/database design (no task analysis, no development)"
    )
    
    args = parser.parse_args()
    
    # Setup environment
    config_dir = Path(args.config_dir) if args.config_dir else None
    setup_environment(config_dir)
    
    # Run development task
    exit_code = run_development_task(
        task_description=args.task,
        project_path=args.project,
        include_discussion=not args.no_discussion,
        auto_fix=not args.no_auto_fix,
        require_approval=not args.no_approval,
        schema_only=args.schema_only,
    )
    
    sys.exit(exit_code)


if __name__ == "__main__":
    main()
