"""Git operations tool for version control management."""

from pathlib import Path
from typing import Dict, Any, List, Optional
import git
from git import Repo, GitCommandError

from .base_tool import BaseDevTool
from pydantic import Field


class GitOperations(BaseDevTool):
    """Perform Git operations on repositories."""
    
    name: str = "Git Operations"
    description: str = (
        "Manages Git operations including creating branches, staging files, "
        "committing changes, creating pull requests, and managing repository state. "
        "Ensures safe version control practices."
    )
    
    repo_path: str = Field(
        ...,
        description="Path to the Git repository"
    )
    
    def _run(
        self,
        operation: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute Git operation.
        
        Args:
            operation: Git operation to perform (required)
            **kwargs: Operation-specific arguments
            
        Returns:
            Operation results
        """
        from ..utils.logger import get_logger
        logger = get_logger()
        
        # Validate operation is provided
        if operation is None or not str(operation).strip():
            return {
                "success": False,
                "error": "Missing required argument 'operation'",
                "hint": "Specify operation: status, branch, checkout, stage, commit, diff, log, push, pull, etc.",
                "available_operations": [
                    "status",
                    "branch (name)",
                    "checkout (branch_name)",
                    "stage (files)",
                    "commit (message)",
                    "diff (files, staged)",
                    "log (count)",
                    "remote (operation, name, url)",
                    "push (branch, remote)",
                    "pull (branch, remote)",
                ]
            }
        
        operation = str(operation).strip()
        logger.tool_execution(self.name, f"operation={operation}")
        
        try:
            repo = Repo(self.repo_path)
        except Exception as e:
            return {
                "success": False,
                "error": f"Failed to open repository: {str(e)}"
            }
        
        operations = {
            "status": self._get_status,
            "branch": self._create_branch,
            "checkout": self._checkout_branch,
            "stage": self._stage_files,
            "commit": self._commit_changes,
            "diff": self._get_diff,
            "log": self._get_log,
            "remote": self._manage_remote,
            "push": self._push_changes,
            "pull": self._pull_changes,
        }
        
        if operation not in operations:
            return {
                "success": False,
                "error": f"Unknown operation: {operation}"
            }
        
        return operations[operation](repo, **kwargs)
    
    def _get_status(self, repo: Repo, **kwargs) -> Dict[str, Any]:
        """Get repository status.
        
        Args:
            repo: Git repository
            
        Returns:
            Status information
        """
        try:
            return {
                "success": True,
                "branch": repo.active_branch.name,
                "is_dirty": repo.is_dirty(),
                "untracked_files": repo.untracked_files,
                "modified_files": [item.a_path for item in repo.index.diff(None)],
                "staged_files": [item.a_path for item in repo.index.diff("HEAD")],
                "commit_count": len(list(repo.iter_commits())),
                "latest_commit": str(repo.head.commit.hexsha[:7]) if repo.head.is_valid() else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _create_branch(
        self,
        repo: Repo,
        branch_name: str,
        checkout: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """Create a new branch.
        
        Args:
            repo: Git repository
            branch_name: Name of the new branch
            checkout: Whether to checkout the new branch
            
        Returns:
            Operation result
        """
        try:
            # Check if branch already exists
            if branch_name in repo.heads:
                return {
                    "success": False,
                    "error": f"Branch '{branch_name}' already exists"
                }
            
            new_branch = repo.create_head(branch_name)
            
            if checkout:
                new_branch.checkout()
            
            return {
                "success": True,
                "branch": branch_name,
                "checked_out": checkout,
                "message": f"Created branch '{branch_name}'"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _checkout_branch(
        self,
        repo: Repo,
        branch_name: str,
        create: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Checkout a branch.
        
        Args:
            repo: Git repository
            branch_name: Branch to checkout
            create: Create branch if it doesn't exist
            
        Returns:
            Operation result
        """
        try:
            if branch_name not in repo.heads:
                if create:
                    return self._create_branch(repo, branch_name, checkout=True)
                else:
                    return {
                        "success": False,
                        "error": f"Branch '{branch_name}' does not exist"
                    }
            
            repo.heads[branch_name].checkout()
            
            return {
                "success": True,
                "branch": branch_name,
                "message": f"Checked out branch '{branch_name}'"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _stage_files(
        self,
        repo: Repo,
        files: Optional[List[str]] = None,
        all_files: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Stage files for commit.
        
        Args:
            repo: Git repository
            files: List of file paths to stage
            all_files: Stage all modified files
            
        Returns:
            Operation result
        """
        try:
            if all_files:
                repo.git.add(A=True)
                staged = "all modified files"
            elif files:
                repo.index.add(files)
                staged = ", ".join(files)
            else:
                return {
                    "success": False,
                    "error": "No files specified to stage"
                }
            
            return {
                "success": True,
                "staged": staged,
                "message": f"Staged {staged}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _commit_changes(
        self,
        repo: Repo,
        message: str,
        author_name: Optional[str] = None,
        author_email: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Commit staged changes.
        
        Args:
            repo: Git repository
            message: Commit message
            author_name: Author name
            author_email: Author email
            
        Returns:
            Operation result
        """
        try:
            if not repo.is_dirty(index=True):
                return {
                    "success": False,
                    "error": "No staged changes to commit"
                }
            
            # Set author if provided
            if author_name and author_email:
                author = git.Actor(author_name, author_email)
                commit = repo.index.commit(message, author=author)
            else:
                commit = repo.index.commit(message)
            
            return {
                "success": True,
                "commit_hash": commit.hexsha[:7],
                "message": message,
                "author": str(commit.author),
                "timestamp": commit.committed_datetime.isoformat()
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_diff(
        self,
        repo: Repo,
        staged: bool = False,
        file_path: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Get diff of changes.
        
        Args:
            repo: Git repository
            staged: Show staged changes
            file_path: Specific file to diff
            
        Returns:
            Diff information
        """
        try:
            if staged:
                diff = repo.index.diff("HEAD")
            else:
                diff = repo.index.diff(None)
            
            if file_path:
                diff = [d for d in diff if d.a_path == file_path or d.b_path == file_path]
            
            changes = []
            for d in diff:
                changes.append({
                    "file": d.a_path or d.b_path,
                    "change_type": d.change_type,
                    "diff": d.diff.decode('utf-8', errors='ignore') if d.diff else ""
                })
            
            return {
                "success": True,
                "changes": changes,
                "count": len(changes)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_log(
        self,
        repo: Repo,
        max_count: int = 10,
        branch: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Get commit log.
        
        Args:
            repo: Git repository
            max_count: Maximum number of commits to retrieve
            branch: Specific branch to get log from
            
        Returns:
            Commit log
        """
        try:
            if branch:
                commits = list(repo.iter_commits(branch, max_count=max_count))
            else:
                commits = list(repo.iter_commits(max_count=max_count))
            
            log = []
            for commit in commits:
                log.append({
                    "hash": commit.hexsha[:7],
                    "author": str(commit.author),
                    "date": commit.committed_datetime.isoformat(),
                    "message": commit.message.strip(),
                    "files_changed": len(commit.stats.files)
                })
            
            return {
                "success": True,
                "commits": log,
                "count": len(log)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _manage_remote(
        self,
        repo: Repo,
        action: str = "list",
        remote_name: Optional[str] = None,
        url: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Manage remote repositories.
        
        Args:
            repo: Git repository
            action: Action to perform (list, add, remove)
            remote_name: Name of the remote
            url: Remote URL
            
        Returns:
            Operation result
        """
        try:
            if action == "list":
                remotes = [{"name": r.name, "url": list(r.urls)[0]} for r in repo.remotes]
                return {
                    "success": True,
                    "remotes": remotes,
                    "count": len(remotes)
                }
            elif action == "add":
                if not remote_name or not url:
                    return {
                        "success": False,
                        "error": "Remote name and URL required"
                    }
                repo.create_remote(remote_name, url)
                return {
                    "success": True,
                    "message": f"Added remote '{remote_name}'"
                }
            elif action == "remove":
                if not remote_name:
                    return {
                        "success": False,
                        "error": "Remote name required"
                    }
                repo.delete_remote(remote_name)
                return {
                    "success": True,
                    "message": f"Removed remote '{remote_name}'"
                }
            else:
                return {
                    "success": False,
                    "error": f"Unknown action: {action}"
                }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _push_changes(
        self,
        repo: Repo,
        remote: str = "origin",
        branch: Optional[str] = None,
        force: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """Push changes to remote.
        
        Args:
            repo: Git repository
            remote: Remote name
            branch: Branch to push
            force: Force push
            
        Returns:
            Operation result
        """
        try:
            if remote not in [r.name for r in repo.remotes]:
                return {
                    "success": False,
                    "error": f"Remote '{remote}' not found"
                }
            
            remote_obj = repo.remote(remote)
            
            if branch is None:
                branch = repo.active_branch.name
            
            push_info = remote_obj.push(branch, force=force)
            
            return {
                "success": True,
                "remote": remote,
                "branch": branch,
                "forced": force,
                "message": f"Pushed {branch} to {remote}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _pull_changes(
        self,
        repo: Repo,
        remote: str = "origin",
        branch: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Pull changes from remote.
        
        Args:
            repo: Git repository
            remote: Remote name
            branch: Branch to pull
            
        Returns:
            Operation result
        """
        try:
            if remote not in [r.name for r in repo.remotes]:
                return {
                    "success": False,
                    "error": f"Remote '{remote}' not found"
                }
            
            remote_obj = repo.remote(remote)
            
            if branch is None:
                branch = repo.active_branch.name
            
            pull_info = remote_obj.pull(branch)
            
            return {
                "success": True,
                "remote": remote,
                "branch": branch,
                "message": f"Pulled {branch} from {remote}"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
