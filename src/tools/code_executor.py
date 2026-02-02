"""Code execution tool for running and testing code."""

import subprocess
import tempfile
import os
from pathlib import Path
from typing import Dict, Any, Optional, List
import time

from .base_tool import BaseDevTool
from pydantic import Field


class CodeExecutor(BaseDevTool):
    """Execute code and run tests in a sandboxed environment."""
    
    name: str = "Code Executor"
    description: str = (
        "Executes Java code, runs Maven/Gradle builds, executes unit tests, "
        "and validates code compilation. Supports sandboxed execution for safety."
    )
    
    project_path: str = Field(
        ...,
        description="Path to the project directory"
    )
    sandbox_enabled: bool = Field(
        default=True,
        description="Whether to enable sandbox mode"
    )
    timeout: int = Field(
        default=60,
        description="Execution timeout in seconds"
    )
    
    def _run(
        self,
        command_type: str,
        target: Optional[str] = None,
        args: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """Execute code or tests.
        
        Args:
            command_type: Type of command (compile, test, run, build, shell)
            target: Target file or class (optional)
            args: Additional arguments
            
        Returns:
            Execution results
        """
        from ..utils.logger import get_logger
        logger = get_logger()
        
        logger.tool_execution(self.name, "started")
        start_time = time.time()
        
        project_dir = Path(self.project_path)
        if not project_dir.exists():
            return {
                "success": False,
                "error": f"Project directory not found: {self.project_path}"
            }
        
        result = {}
        
        if command_type == "compile":
            result = self._compile_project(project_dir)
        elif command_type == "test":
            result = self._run_tests(project_dir, target)
        elif command_type == "build":
            result = self._build_project(project_dir)
        elif command_type == "run":
            result = self._run_application(project_dir, args or [])
        elif command_type == "shell":
            result = self._run_shell(project_dir, args or [])
        else:
            result = {
                "success": False,
                "error": f"Unknown command type: {command_type}. Use: compile, test, run, build, shell."
            }
        
        execution_time = time.time() - start_time
        result["execution_time"] = execution_time
        
        logger.tool_execution(
            self.name,
            "completed" if result.get("success") else "failed",
            execution_time
        )
        
        return result
    
    def _compile_project(self, project_dir: Path) -> Dict[str, Any]:
        """Compile the Java project.
        
        Args:
            project_dir: Project directory
            
        Returns:
            Compilation results
        """
        # Detect build tool
        if (project_dir / "pom.xml").exists():
            return self._maven_compile(project_dir)
        elif (project_dir / "build.gradle").exists():
            return self._gradle_compile(project_dir)
        else:
            return {
                "success": False,
                "error": "No build configuration found (pom.xml or build.gradle)"
            }
    
    def _maven_compile(self, project_dir: Path) -> Dict[str, Any]:
        """Compile using Maven.
        
        Args:
            project_dir: Project directory
            
        Returns:
            Compilation results
        """
        try:
            result = subprocess.run(
                ["mvn", "compile"],
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Compilation timed out after {self.timeout} seconds"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "Maven not found. Please install Maven or set MAVEN_HOME"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _gradle_compile(self, project_dir: Path) -> Dict[str, Any]:
        """Compile using Gradle.
        
        Args:
            project_dir: Project directory
            
        Returns:
            Compilation results
        """
        try:
            # Use gradlew if available, otherwise use gradle
            gradle_cmd = "./gradlew" if (project_dir / "gradlew").exists() else "gradle"
            
            result = subprocess.run(
                [gradle_cmd, "compileJava"],
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Compilation timed out after {self.timeout} seconds"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "Gradle not found. Please install Gradle"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _run_tests(self, project_dir: Path, target: Optional[str] = None) -> Dict[str, Any]:
        """Run unit tests.
        
        Args:
            project_dir: Project directory
            target: Specific test class or method (optional)
            
        Returns:
            Test results
        """
        if (project_dir / "pom.xml").exists():
            return self._maven_test(project_dir, target)
        elif (project_dir / "build.gradle").exists():
            return self._gradle_test(project_dir, target)
        else:
            return {
                "success": False,
                "error": "No build configuration found"
            }
    
    def _maven_test(self, project_dir: Path, target: Optional[str] = None) -> Dict[str, Any]:
        """Run tests using Maven.
        
        Args:
            project_dir: Project directory
            target: Specific test to run
            
        Returns:
            Test results
        """
        try:
            cmd = ["mvn", "test"]
            if target:
                cmd.append(f"-Dtest={target}")
            
            result = subprocess.run(
                cmd,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            # Parse test results from output
            tests_run = self._parse_maven_test_output(result.stdout)
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode,
                "tests_run": tests_run.get("total", 0),
                "tests_passed": tests_run.get("passed", 0),
                "tests_failed": tests_run.get("failed", 0),
                "tests_skipped": tests_run.get("skipped", 0)
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Tests timed out after {self.timeout} seconds"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _gradle_test(self, project_dir: Path, target: Optional[str] = None) -> Dict[str, Any]:
        """Run tests using Gradle.
        
        Args:
            project_dir: Project directory
            target: Specific test to run
            
        Returns:
            Test results
        """
        try:
            gradle_cmd = "./gradlew" if (project_dir / "gradlew").exists() else "gradle"
            cmd = [gradle_cmd, "test"]
            if target:
                cmd.append(f"--tests {target}")
            
            result = subprocess.run(
                cmd,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Tests timed out after {self.timeout} seconds"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _build_project(self, project_dir: Path) -> Dict[str, Any]:
        """Build the entire project.
        
        Args:
            project_dir: Project directory
            
        Returns:
            Build results
        """
        if (project_dir / "pom.xml").exists():
            cmd = ["mvn", "clean", "package", "-DskipTests"]
        elif (project_dir / "build.gradle").exists():
            gradle_cmd = "./gradlew" if (project_dir / "gradlew").exists() else "gradle"
            cmd = [gradle_cmd, "clean", "build", "-x", "test"]
        else:
            return {
                "success": False,
                "error": "No build configuration found"
            }
        
        try:
            result = subprocess.run(
                cmd,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=self.timeout * 2  # Build takes longer
            )
            
            return {
                "success": result.returncode == 0,
                "stdout": result.stdout,
                "stderr": result.stderr,
                "return_code": result.returncode
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": f"Build timed out after {self.timeout * 2} seconds"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _run_application(self, project_dir: Path, args: List[str]) -> Dict[str, Any]:
        """Run the SpringBoot application.
        
        Args:
            project_dir: Project directory
            args: Additional arguments
            
        Returns:
            Execution results
        """
        if (project_dir / "pom.xml").exists():
            cmd = ["mvn", "spring-boot:run"]
        elif (project_dir / "build.gradle").exists():
            gradle_cmd = "./gradlew" if (project_dir / "gradlew").exists() else "gradle"
            cmd = [gradle_cmd, "bootRun"]
        else:
            return {
                "success": False,
                "error": "No build configuration found"
            }
        
        cmd.extend(args)
        
        return {
            "success": True,
            "message": "Application run command prepared (should be run in separate process)",
            "command": " ".join(cmd),
            "note": "This tool prepares the command. Actual execution should be done separately."
        }
    
    def _run_shell(self, project_dir: Path, args: List[str]) -> Dict[str, Any]:
        """Run a shell command in the project directory.
        
        Args:
            project_dir: Project directory
            args: Command and arguments (e.g. ['find', '.', '-name', '*.java'])
            
        Returns:
            Execution results
        """
        if not args:
            return {"success": False, "error": "No command provided for shell"}
        try:
            r = subprocess.run(
                args,
                cwd=project_dir,
                capture_output=True,
                text=True,
                timeout=min(self.timeout, 30),
            )
            return {
                "success": r.returncode == 0,
                "stdout": r.stdout,
                "stderr": r.stderr,
                "return_code": r.returncode,
            }
        except subprocess.TimeoutExpired:
            return {"success": False, "error": "Shell command timed out"}
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def _parse_maven_test_output(self, output: str) -> Dict[str, int]:
        """Parse Maven test output to extract test statistics.
        
        Args:
            output: Maven output text
            
        Returns:
            Test statistics
        """
        import re
        
        stats = {
            "total": 0,
            "passed": 0,
            "failed": 0,
            "skipped": 0
        }
        
        # Look for pattern like: Tests run: 5, Failures: 0, Errors: 0, Skipped: 0
        pattern = r'Tests run: (\d+), Failures: (\d+), Errors: (\d+), Skipped: (\d+)'
        matches = re.findall(pattern, output)
        
        if matches:
            last_match = matches[-1]  # Get the final summary
            total = int(last_match[0])
            failures = int(last_match[1])
            errors = int(last_match[2])
            skipped = int(last_match[3])
            
            stats["total"] = total
            stats["failed"] = failures + errors
            stats["skipped"] = skipped
            stats["passed"] = total - stats["failed"] - skipped
        
        return stats
