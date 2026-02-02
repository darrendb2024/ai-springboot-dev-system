"""Tests for custom tools."""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock

from src.tools.springboot_analyzer import SpringBootAnalyzer
from src.tools.file_operations import FileOperations
from src.tools.maven_tool import MavenTool
from src.tools.git_operations import GitOperations


class TestSpringBootAnalyzer:
    """Tests for SpringBootAnalyzer tool."""
    
    def test_analyzer_initialization(self, temp_dir):
        """Test analyzer initialization."""
        analyzer = SpringBootAnalyzer(project_path=str(temp_dir))
        assert analyzer.project_path == str(temp_dir)
        assert analyzer.name == "SpringBoot Project Analyzer"
    
    def test_analyze_nonexistent_project(self, temp_dir):
        """Test analyzing a nonexistent project."""
        analyzer = SpringBootAnalyzer(project_path=str(temp_dir / "nonexistent"))
        result = analyzer._run("full")
        
        assert "error" in result
        assert not result.get("exists", True)
    
    def test_analyze_structure(self, temp_dir, sample_pom_xml):
        """Test structure analysis."""
        # Create a sample project structure
        (temp_dir / "pom.xml").write_text(sample_pom_xml)
        (temp_dir / "src" / "main" / "java").mkdir(parents=True)
        (temp_dir / "src" / "test" / "java").mkdir(parents=True)
        
        analyzer = SpringBootAnalyzer(project_path=str(temp_dir))
        result = analyzer._run("structure")
        
        assert "structure" in result
        assert result["structure"]["build_tool"] == "maven"
        assert len(result["structure"]["source_dirs"]) > 0


class TestFileOperations:
    """Tests for FileOperations tool."""
    
    def test_read_file(self, temp_dir):
        """Test reading a file."""
        test_file = temp_dir / "test.txt"
        test_content = "Hello, World!"
        test_file.write_text(test_content)
        
        file_ops = FileOperations(base_path=str(temp_dir))
        result = file_ops._run("read", file_path="test.txt")
        
        assert result["success"]
        assert result["content"] == test_content
    
    def test_write_file(self, temp_dir):
        """Test writing a file."""
        file_ops = FileOperations(base_path=str(temp_dir))
        result = file_ops._run(
            "write",
            file_path="new_file.txt",
            content="Test content"
        )
        
        assert result["success"]
        assert (temp_dir / "new_file.txt").exists()
    
    def test_list_directory(self, temp_dir):
        """Test listing directory contents."""
        # Create some test files
        (temp_dir / "file1.txt").write_text("content1")
        (temp_dir / "file2.txt").write_text("content2")
        (temp_dir / "subdir").mkdir()
        
        file_ops = FileOperations(base_path=str(temp_dir))
        result = file_ops._run("list", dir_path=".")
        
        assert result["success"]
        assert result["file_count"] == 2
        assert result["dir_count"] == 1


class TestMavenTool:
    """Tests for MavenTool."""
    
    def test_list_dependencies(self, temp_dir, sample_pom_xml):
        """Test listing dependencies from pom.xml."""
        pom_file = temp_dir / "pom.xml"
        pom_file.write_text(sample_pom_xml)
        
        maven = MavenTool(project_path=str(temp_dir))
        result = maven._run("list_dependencies")
        
        assert result["success"]
        assert "dependencies" in result
        assert len(result["dependencies"]) > 0
    
    def test_add_dependency(self, temp_dir, sample_pom_xml):
        """Test adding a dependency."""
        pom_file = temp_dir / "pom.xml"
        pom_file.write_text(sample_pom_xml)
        
        maven = MavenTool(project_path=str(temp_dir))
        result = maven._run(
            "add_dependency",
            group_id="org.springframework.boot",
            artifact_id="spring-boot-starter-data-jpa",
            version="3.2.0"
        )
        
        assert result["success"]
        assert "spring-boot-starter-data-jpa" in result["dependency"]


class TestGitOperations:
    """Tests for GitOperations tool."""
    
    @pytest.fixture
    def git_repo(self, temp_dir):
        """Create a git repository for testing."""
        import git
        repo = git.Repo.init(temp_dir)
        
        # Configure git
        repo.config_writer().set_value("user", "name", "Test User").release()
        repo.config_writer().set_value("user", "email", "test@example.com").release()
        
        # Create initial commit
        test_file = temp_dir / "README.md"
        test_file.write_text("# Test Repo")
        repo.index.add(["README.md"])
        repo.index.commit("Initial commit")
        
        return repo
    
    def test_get_status(self, temp_dir, git_repo):
        """Test getting git status."""
        git_ops = GitOperations(repo_path=str(temp_dir))
        result = git_ops._run("status")
        
        assert result["success"]
        assert "branch" in result
        assert "is_dirty" in result
    
    def test_create_branch(self, temp_dir, git_repo):
        """Test creating a new branch."""
        git_ops = GitOperations(repo_path=str(temp_dir))
        result = git_ops._run("branch", branch_name="feature/test")
        
        assert result["success"]
        assert result["branch"] == "feature/test"
    
    def test_stage_and_commit(self, temp_dir, git_repo):
        """Test staging and committing files."""
        # Create a new file
        new_file = temp_dir / "test.txt"
        new_file.write_text("Test content")
        
        git_ops = GitOperations(repo_path=str(temp_dir))
        
        # Stage the file
        stage_result = git_ops._run("stage", files=["test.txt"])
        assert stage_result["success"]
        
        # Commit
        commit_result = git_ops._run("commit", message="Add test file")
        assert commit_result["success"]
        assert "commit_hash" in commit_result
