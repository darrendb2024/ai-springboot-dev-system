"""Development Crew - Orchestrates the development workflow."""

from typing import Dict, Any, Optional, List
from crewai import Crew, Process, Task

from ..agents.task_analyst import TaskAnalystAgent
from ..agents.developer import DeveloperAgent
from ..agents.code_reviewer import CodeReviewerAgent
from ..agents.bug_fixer import BugFixerAgent
from ..agents.version_control import VersionControlAgent
from ..agents.technical_data_expert import TechnicalDataExpertAgent
from ..utils.config import get_config
from ..utils.logger import get_logger
from ..utils.project_context import load_project_context
from ..utils.project_state import (
    load_project_state,
    save_project_state,
    update_design_summary,
)
from ..utils.iteration_tuner import get_adaptive_config
from ..utils.analysis_export import write_analysis_md
from ..utils.summary_export import write_summary_md
from ..utils.decision_export import write_decision_md
from ..utils.task_classifier import classify_task, get_review_context


class DevelopmentCrew:
    """Orchestrates the complete development workflow."""
    
    def __init__(self, project_path: str):
        """Initialize Development Crew.
        
        Args:
            project_path: Path to the target project
        """
        self.project_path = project_path
        self.config = get_config()
        self.logger = get_logger()
        
        # Initialize agents
        self.task_analyst = TaskAnalystAgent(project_path)
        self.developer = DeveloperAgent(project_path)
        self.code_reviewer = CodeReviewerAgent(project_path)
        self.bug_fixer = BugFixerAgent(project_path)
        self.version_control = VersionControlAgent(project_path)
        self.technical_data_expert = TechnicalDataExpertAgent(project_path)
        
        # Initialize discussion groups (lazy import to avoid autogen when disabled)
        enable_discussion = self.config.get_agent_config().enable_discussion
        if enable_discussion:
            try:
                from ..autogen_groups.architecture_debate import ArchitectureDebate
                from ..autogen_groups.code_review_debate import CodeReviewDebate
                self.architecture_debate = ArchitectureDebate()
                self.code_review_debate = CodeReviewDebate()
                self.logger.info("AutoGen discussion: ENABLED — Architecture Debate and Code Review Debate will run (unless --no-discussion)")
            except Exception as e:
                self.logger.warning("AutoGen discussion: failed to initialize — %s", e)
                self.architecture_debate = None
                self.code_review_debate = None
        else:
            self.architecture_debate = None
            self.code_review_debate = None
            self.logger.info("AutoGen discussion: DISABLED (ENABLE_DISCUSSION=false in config/.env) — no debate tasks")
        
        self.logger.info(f"Development Crew initialized for project: {project_path}")
    
    def execute_full_workflow(
        self,
        task_description: str,
        include_discussion: bool = True,
        auto_fix: bool = True,
        schema_only: bool = False,
    ) -> Dict[str, Any]:
        """Execute the complete development workflow.
        
        Args:
            task_description: Description of the task to implement
            include_discussion: Whether to include AutoGen discussions
            auto_fix: Automatically fix issues found in review
            schema_only: If True, run only Technical Data Expert (document/database design)
            
        Returns:
            Workflow results
        """
        self.logger.info(f"Starting full development workflow: {task_description[:100]}")
        
        # Load or build project state (analysis + context + design). RAG-like: avoid re-analyze each run.
        state = load_project_state(self.project_path)
        if state:
            project_analysis = state["analysis"]
            project_context = state["context"]
            design_summary = state.get("design_summary")
            self.logger.info(
                "Using cached project state (analysis + context + design); "
                "skip re-analyze/design until project or rules change."
            )
        else:
            from ..tools.springboot_analyzer import SpringBootAnalyzer
            analyzer = SpringBootAnalyzer(project_path=self.project_path)
            project_analysis = analyzer._run(analysis_type="full")
            project_context = load_project_context(self.project_path)
            design_summary = None
            save_project_state(
                self.project_path,
                project_analysis,
                project_context,
                design_summary=None,
            )
            self.logger.info("Built and saved project state (analysis + context)")
        
        # Get adaptive max_iterations based on task complexity and project size
        adaptive_config = get_adaptive_config(task_description, project_analysis)
        self.logger.info(
            f"Adaptive iterations: {adaptive_config['metadata']['task_complexity']} task, "
            f"{adaptive_config['metadata']['project_size']} project "
            f"({adaptive_config['metadata']['component_count']} components)"
        )
        for agent_name, iterations in adaptive_config.items():
            if agent_name != "metadata":
                self.logger.info(f"  {agent_name}: {iterations} max iterations")
        
        # Apply adaptive limits to agents (if enabled in config)
        if getattr(self.config.settings, "enable_adaptive_iterations", True):
            self._apply_adaptive_iterations(adaptive_config)
        
        # Build task with project rules + optional design summary + task
        task_parts = []
        if design_summary:
            task_parts.append(
                "**Design / architecture summary (from prior debate):**\n\n"
                + design_summary
                + "\n\n---\n\n"
            )
        if project_context:
            self.logger.info("Loaded project context (.cursorrules + prompt-guide) for agents")
            task_parts.append(
                "**Project rules and guidelines (MUST follow when analyzing and implementing):**\n\n"
                + project_context
                + "\n\n---\n\n"
            )
        task_parts.append("**Task to implement:**\n\n" + task_description)
        task_with_context = "".join(task_parts) if task_parts else task_description
        
        workflow_result = {
            "success": False,
            "task_description": task_description,
            "stages": {}
        }
        
        task_type = classify_task(task_description)
        if schema_only:
            task_type = "schema_design"
            self.logger.info("Schema-only mode (--schema-only): running Technical Data Expert only")
        else:
            self.logger.info(f"Task type: {task_type} — stages will be run accordingly")
        
        try:
            # Schema design only: Technical Data Expert → export analysis + summary, then return
            if task_type == "schema_design":
                workflow_result["success"] = self._run_schema_design_only(
                    task_description, workflow_result
                )
                written_summary = write_summary_md(str(self.project_path), task_description, workflow_result)
                if written_summary:
                    self.logger.info(f"Exported task summary to {written_summary}")
                return workflow_result

            # Stage 1: Task Analysis (with project context so analyst follows rules)
            self.logger.info("Stage 1: Task Analysis")
            analysis_result = self._stage_task_analysis(task_with_context, include_discussion, task_description)
            workflow_result["stages"]["analysis"] = analysis_result
            
            # When task involves slot game / MongoDB / schema, run Technical Data Expert and merge schema design
            if analysis_result.get("success") and self._task_needs_schema_design(task_description):
                self.logger.info("Task involves slot game / MongoDB / schema — running Technical Data Expert")
                design_result = self.technical_data_expert.design_schema(task_description)
                if design_result.get("success") and design_result.get("schema_design"):
                    analysis_result["schema_design"] = design_result["schema_design"]
                    prev = analysis_result.get("analysis") or ""
                    analysis_result["analysis"] = (
                        prev + "\n\n---\n\n## MongoDB schema design (Technical Data Expert)\n\n"
                        + str(design_result["schema_design"]).strip()
                    )
                    self.logger.info("Merged schema design into analysis")
            
            written = write_analysis_md(str(self.project_path), task_description, analysis_result)
            if written:
                self.logger.info(f"Exported task analysis to {written}")
            
            if not analysis_result.get("success"):
                return workflow_result
            
            # Insight-only: skip development, review, bug_fixing, version_control
            if task_type == "insight":
                workflow_result["success"] = True
                self.logger.info("Task type is insight — skipping Development, Code Review, Bug Fixing, Version Control")
                written_summary = write_summary_md(str(self.project_path), task_description, workflow_result)
                if written_summary:
                    self.logger.info(f"Exported task summary to {written_summary}")
                return workflow_result
            
            # Review-only: run code review on current changes (no development), then stop
            if task_type == "review_only":
                self.logger.info("Task type is review_only — running Code Review on current project changes (no Development/Commit)")
                code_context = get_review_context(str(self.project_path))
                review_result = self._stage_code_review(code_context, include_discussion, task_description)
                workflow_result["stages"]["review"] = review_result
                workflow_result["success"] = review_result.get("success", False)
                self.logger.info("Review-only workflow completed")
                written_summary = write_summary_md(str(self.project_path), task_description, workflow_result)
                if written_summary:
                    self.logger.info(f"Exported task summary to {written_summary}")
                return workflow_result
            
            # Full implementation: Stage 2 Development, 3 Review, 4 Bug Fixing, 5 Version Control
            # Stage 2: Development (pass analysis + project context + optional design so developer follows)
            self.logger.info("Stage 2: Development")
            dev_requirements = analysis_result.get("analysis", task_description)
            dev_extras = []
            if design_summary:
                dev_extras.append(
                    "**Design / architecture summary (follow when implementing):**\n\n"
                    + design_summary
                )
            if project_context:
                dev_extras.append(
                    "**Project rules and guidelines (MUST follow when implementing):**\n\n"
                    + project_context
                )
            if dev_extras:
                dev_requirements = dev_requirements + "\n\n---\n\n" + "\n\n---\n\n".join(dev_extras)
            dev_result = self._stage_development(dev_requirements)
            workflow_result["stages"]["development"] = dev_result
            
            if not dev_result.get("success"):
                return workflow_result
            
            # Stage 3: Code Review
            self.logger.info("Stage 3: Code Review")
            review_result = self._stage_code_review(
                dev_result.get("implementation", ""),
                include_discussion,
                task_description,
            )
            workflow_result["stages"]["review"] = review_result
            
            if not review_result.get("success"):
                return workflow_result
            
            # Stage 4: Bug Fixing (if needed)
            if auto_fix and review_result.get("needs_fixes"):
                self.logger.info("Stage 4: Bug Fixing")
                fix_result = self._stage_bug_fixing(
                    review_result.get("issues", ""),
                    dev_result.get("implementation", "")
                )
                workflow_result["stages"]["bug_fixing"] = fix_result
                
                if not fix_result.get("success"):
                    return workflow_result
            
            # Stage 5: Version Control
            self.logger.info("Stage 5: Version Control")
            commit_result = self._stage_version_control(
                workflow_result["stages"]
            )
            workflow_result["stages"]["version_control"] = commit_result
            workflow_result["success"] = commit_result.get("success", False)
            
            self.logger.info("Development workflow completed successfully")
            
        except Exception as e:
            self.logger.error(f"Workflow failed: {str(e)}")
            workflow_result["error"] = str(e)
        
        # Export task completion summary to target_project/summary/
        written_summary = write_summary_md(
            str(self.project_path),
            task_description,
            workflow_result,
        )
        if written_summary:
            self.logger.info(f"Exported task summary to {written_summary}")
        
        return workflow_result
    
    def _stage_task_analysis(
        self,
        task_with_context: str,
        include_discussion: bool,
        task_description_short: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute task analysis stage.
        
        Args:
            task_with_context: Task description with project context (for analyst).
            include_discussion: Include architecture debate.
            task_description_short: Original short task text (for export filenames); defaults to task_with_context.
            
        Returns:
            Analysis results
        """
        task_description_short = task_description_short or task_with_context
        # Run task analyst
        analysis = self.task_analyst.analyze_requirements(task_with_context)
        
        # Run architecture debate if enabled
        if not include_discussion:
            self.logger.info("Skipping architecture debate: --no-discussion was passed")
        elif self.architecture_debate is None:
            self.logger.info("Skipping architecture debate: AutoGen not initialized (ENABLE_DISCUSSION=false or init failed)")
        else:
            self.logger.info("Running architecture debate...")
            debate_result = self.architecture_debate.debate_architecture(
                requirements=task_with_context
            )
            analysis["architecture_debate"] = debate_result
            # Persist design summary (RAG-like) so next run can reuse
            summary = (debate_result or {}).get("summary")
            if summary:
                update_design_summary(self.project_path, summary)
            # Write moderator final decision to target project (decisions/)
            written_decision = write_decision_md(
                str(self.project_path),
                task_description_short,
                "architecture",
                debate_result or {},
            )
            if written_decision:
                self.logger.info(f"Exported architecture debate final decision to {written_decision}")
        
        return analysis
    
    def _stage_development(self, requirements: str) -> Dict[str, Any]:
        """Execute development stage.
        
        Args:
            requirements: Development requirements
            
        Returns:
            Development results
        """
        return self.developer.implement_feature(requirements)
    
    def _stage_code_review(
        self,
        code_changes: str,
        include_discussion: bool,
        task_description_short: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Execute code review stage.
        
        Args:
            code_changes: Code changes description
            include_discussion: Include review debate
            task_description_short: Original short task text (for export filenames); optional.
            
        Returns:
            Review results
        """
        task_description_short = task_description_short or code_changes[:200]
        # Run code reviewer
        review = self.code_reviewer.review_code(code_changes)
        
        # Run code review debate if enabled
        if not include_discussion:
            self.logger.info("Skipping code review debate: --no-discussion was passed")
        elif self.code_review_debate is None:
            self.logger.info("Skipping code review debate: AutoGen not initialized (ENABLE_DISCUSSION=false or init failed)")
        else:
            self.logger.info("Running code review debate...")
            debate_result = self.code_review_debate.review_code_changes(
                code_description=code_changes,
                initial_review=review.get("review", "")
            )
            review["code_review_debate"] = debate_result
            # Write moderator final decision to target project (decisions/)
            written_decision = write_decision_md(
                str(self.project_path),
                task_description_short,
                "code_review",
                debate_result or {},
            )
            if written_decision:
                self.logger.info(f"Exported code review debate final decision to {written_decision}")
        
        # Determine if fixes are needed
        review["needs_fixes"] = self._review_needs_fixes(review)
        
        return review
    
    def _stage_bug_fixing(
        self,
        issues: str,
        original_code: str
    ) -> Dict[str, Any]:
        """Execute bug fixing stage.
        
        Args:
            issues: Issues to fix
            original_code: Original code
            
        Returns:
            Fix results
        """
        return self.bug_fixer.fix_issues(issues, original_code)
    
    def _stage_version_control(
        self,
        stages: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Execute version control stage.
        
        Args:
            stages: Previous workflow stages
            
        Returns:
            Version control results
        """
        # Prepare commit message based on workflow
        changes_summary = self._summarize_changes(stages)
        
        return self.version_control.prepare_commit(changes_summary)
    
    def _review_needs_fixes(self, review: Dict[str, Any]) -> bool:
        """Determine if code review requires fixes.
        
        Args:
            review: Review results
            
        Returns:
            True if fixes are needed
        """
        # This is a simplified check - in real implementation,
        # parse the review content for severity indicators
        review_text = str(review.get("review", "")).lower()
        
        needs_fix_keywords = [
            "critical", "must fix", "security", "vulnerability",
            "error", "bug", "incorrect", "wrong"
        ]
        
        return any(keyword in review_text for keyword in needs_fix_keywords)
    
    def _apply_adaptive_iterations(self, adaptive_config: Dict[str, Any]) -> None:
        """Apply adaptive max_iterations to agents.
        
        Args:
            adaptive_config: Adaptive configuration from iteration tuner
        """
        agent_map = {
            "task_analyst": self.task_analyst,
            "developer": self.developer,
            "code_reviewer": self.code_reviewer,
            "bug_fixer": self.bug_fixer,
            "version_control": self.version_control,
        }
        
        for agent_name, iterations in adaptive_config.items():
            if agent_name == "metadata":
                continue
            if agent_name in agent_map and hasattr(agent_map[agent_name], "agent"):
                agent_map[agent_name].agent.max_iter = iterations
    
    def _run_schema_design_only(
        self, task_description: str, workflow_result: Dict[str, Any]
    ) -> bool:
        """Run only Technical Data Expert for document/database design; export to analysis + summary.

        No task analysis, no AutoGen debate, no development. Used when task_type is schema_design
        or --schema-only is passed.
        """
        self.logger.info("Running Technical Data Expert only (document/database design)")
        project_context = load_project_context(self.project_path)
        additional_context = (
            {"project_context": project_context} if project_context else None
        )
        design_result = self.technical_data_expert.design_schema(
            task_description, additional_context=additional_context
        )
        workflow_result["stages"]["schema_design"] = design_result
        success = design_result.get("success", False)
        schema_text = design_result.get("schema_design") or ""

        analysis_result = {
            "success": success,
            "analysis": (
                "## Document / Database design (Technical Data Expert)\n\n"
                "This run used **Technical Data Expert only** — no task analysis, "
                "no development, no code review.\n\n---\n\n"
                + schema_text.strip()
            ),
            "schema_design": schema_text,
        }
        written = write_analysis_md(
            str(self.project_path), task_description, analysis_result
        )
        if written:
            self.logger.info(f"Exported schema design to {written}")
        return success

    def _task_needs_schema_design(self, task_description: str) -> bool:
        """Return True when task suggests slot game / MongoDB / schema design."""
        t = (task_description or "").strip().lower()
        keywords = ["slot", "mongo", "mongodb", "schema", "game slot", "slot game", "data model", "collection"]
        return any(k in t for k in keywords)
    
    def _summarize_changes(self, stages: Dict[str, Any]) -> str:
        """Summarize changes from workflow stages.
        
        Args:
            stages: Workflow stages
            
        Returns:
            Summary string
        """
        summary_parts = []
        
        if "analysis" in stages:
            summary_parts.append("Task analyzed and requirements clarified")
        
        if "development" in stages:
            summary_parts.append("Code implemented according to requirements")
        
        if "review" in stages:
            summary_parts.append("Code reviewed for quality and best practices")
        
        if "bug_fixing" in stages:
            summary_parts.append("Issues identified in review have been fixed")
        
        return ". ".join(summary_parts)
    
    def create_custom_crew(
        self,
        agents_to_include: List[str],
        process: Process = Process.sequential
    ) -> Crew:
        """Create a custom crew with specific agents.
        
        Args:
            agents_to_include: List of agent names to include
            process: Crew process (sequential or hierarchical)
            
        Returns:
            Custom Crew instance
        """
        agents = []
        agent_map = {
            "task_analyst": self.task_analyst.get_agent(),
            "developer": self.developer.get_agent(),
            "code_reviewer": self.code_reviewer.get_agent(),
            "bug_fixer": self.bug_fixer.get_agent(),
            "version_control": self.version_control.get_agent()
        }
        
        for agent_name in agents_to_include:
            if agent_name in agent_map:
                agents.append(agent_map[agent_name])
        
        crew = Crew(
            agents=agents,
            process=process,
            verbose=True
        )
        
        self.logger.info(f"Created custom crew with {len(agents)} agents")
        
        return crew
