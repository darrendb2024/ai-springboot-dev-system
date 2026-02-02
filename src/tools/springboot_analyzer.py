"""SpringBoot project analyzer tool."""

import os
import re
from pathlib import Path
from typing import Dict, List, Any, Optional
import xml.etree.ElementTree as ET

from .base_tool import BaseDevTool
from pydantic import Field


class SpringBootAnalyzer(BaseDevTool):
    """Analyze SpringBoot project structure and components."""
    
    name: str = "SpringBoot Project Analyzer"
    description: str = (
        "Analyzes a SpringBoot project to understand its structure, "
        "dependencies, components (Controllers, Services, Repositories), "
        "database configuration, and architecture patterns."
    )
    
    project_path: str = Field(
        ...,
        description="Path to the SpringBoot project directory"
    )
    
    def _run(self, analysis_type: str = "full") -> Dict[str, Any]:
        """Analyze the SpringBoot project.
        
        Args:
            analysis_type: Type of analysis (full, structure, dependencies, components)
            
        Returns:
            Analysis results
        """
        from ..utils.logger import get_logger
        from ..utils.config import get_config
        from ..utils.project_cache import (
            get_cached_analysis,
            set_cached_analysis,
        )
        logger = get_logger()

        project_dir = Path(self.project_path).resolve()
        if not project_dir.exists():
            return {
                "error": f"Project directory not found: {self.project_path}",
                "exists": False
            }

        config = get_config()
        cache_enabled = getattr(config.settings, "cache_enabled", True)
        cache_ttl = getattr(config.settings, "cache_ttl", 3600)
        cache_dir = Path(getattr(config.settings, "workspace_path", "./workspace"))

        cacheable = analysis_type in ("full", "components")
        if cache_enabled and cacheable:
            cached = get_cached_analysis(
                str(project_dir), cache_dir, cache_ttl, analysis_type=analysis_type
            )
            if cached is not None:
                logger.tool_execution(self.name, "cache_hit")
                return cached

        logger.tool_execution(self.name, "started")

        result = {
            "project_path": str(project_dir),
            "project_name": project_dir.name,
        }

        if analysis_type in ["full", "structure"]:
            result["structure"] = self._analyze_structure(project_dir)

        if analysis_type in ["full", "dependencies"]:
            result["dependencies"] = self._analyze_dependencies(project_dir)

        if analysis_type in ["full", "components"]:
            result["components"] = self._analyze_components(project_dir)

        if analysis_type in ["full", "config"]:
            result["configuration"] = self._analyze_configuration(project_dir)

        if cache_enabled and cacheable:
            set_cached_analysis(
                str(project_dir), cache_dir, result, cache_ttl,
                analysis_type=analysis_type,
            )

        logger.tool_execution(self.name, "completed")

        return result
    
    def _analyze_structure(self, project_dir: Path) -> Dict[str, Any]:
        """Analyze project structure.
        
        Args:
            project_dir: Project directory path
            
        Returns:
            Structure analysis
        """
        structure = {
            "build_tool": None,
            "source_dirs": [],
            "test_dirs": [],
            "resource_dirs": [],
            "has_docker": False,
            "has_ci_cd": False
        }
        
        # Detect build tool
        if (project_dir / "pom.xml").exists():
            structure["build_tool"] = "maven"
        elif (project_dir / "build.gradle").exists() or (project_dir / "build.gradle.kts").exists():
            structure["build_tool"] = "gradle"
        
        # Find source directories
        src_dir = project_dir / "src"
        if src_dir.exists():
            main_java = src_dir / "main" / "java"
            if main_java.exists():
                structure["source_dirs"].append(str(main_java))
            
            test_java = src_dir / "test" / "java"
            if test_java.exists():
                structure["test_dirs"].append(str(test_java))
            
            main_resources = src_dir / "main" / "resources"
            if main_resources.exists():
                structure["resource_dirs"].append(str(main_resources))
        
        # Check for Docker
        structure["has_docker"] = (project_dir / "Dockerfile").exists() or \
                                  (project_dir / "docker-compose.yml").exists()
        
        # Check for CI/CD
        structure["has_ci_cd"] = (
            (project_dir / ".github" / "workflows").exists() or
            (project_dir / ".gitlab-ci.yml").exists() or
            (project_dir / "Jenkinsfile").exists()
        )
        
        return structure
    
    def _analyze_dependencies(self, project_dir: Path) -> Dict[str, Any]:
        """Analyze project dependencies.
        
        Args:
            project_dir: Project directory path
            
        Returns:
            Dependencies analysis
        """
        dependencies = {
            "springboot_version": None,
            "java_version": None,
            "dependencies_list": [],
            "dependency_count": 0
        }
        
        pom_file = project_dir / "pom.xml"
        if pom_file.exists():
            try:
                tree = ET.parse(pom_file)
                root = tree.getroot()
                
                # Define namespace
                ns = {'maven': 'http://maven.apache.org/POM/4.0.0'}
                
                # Get SpringBoot version
                parent = root.find('.//maven:parent', ns)
                if parent is not None:
                    version = parent.find('maven:version', ns)
                    if version is not None:
                        dependencies["springboot_version"] = version.text
                
                # Get Java version
                properties = root.find('.//maven:properties', ns)
                if properties is not None:
                    java_version = properties.find('maven:java.version', ns)
                    if java_version is not None:
                        dependencies["java_version"] = java_version.text
                
                # Get dependencies
                deps = root.findall('.//maven:dependencies/maven:dependency', ns)
                for dep in deps:
                    group_id = dep.find('maven:groupId', ns)
                    artifact_id = dep.find('maven:artifactId', ns)
                    version = dep.find('maven:version', ns)
                    
                    if group_id is not None and artifact_id is not None:
                        dep_info = {
                            "groupId": group_id.text,
                            "artifactId": artifact_id.text,
                            "version": version.text if version is not None else "inherited"
                        }
                        dependencies["dependencies_list"].append(dep_info)
                
                dependencies["dependency_count"] = len(dependencies["dependencies_list"])
                
            except Exception as e:
                dependencies["error"] = f"Failed to parse pom.xml: {str(e)}"
        
        return dependencies
    
    def _analyze_components(self, project_dir: Path) -> Dict[str, Any]:
        """Analyze SpringBoot components.
        
        Args:
            project_dir: Project directory path
            
        Returns:
            Components analysis
        """
        components = {
            "controllers": [],
            "services": [],
            "repositories": [],
            "entities": [],
            "configs": [],
            "total_components": 0
        }
        
        src_dir = project_dir / "src" / "main" / "java"
        if not src_dir.exists():
            return components
        
        # Scan for Java files
        for java_file in src_dir.rglob("*.java"):
            content = java_file.read_text(encoding='utf-8', errors='ignore')
            
            # Check for component annotations
            if '@Controller' in content or '@RestController' in content:
                components["controllers"].append(str(java_file.relative_to(src_dir)))
            elif '@Service' in content:
                components["services"].append(str(java_file.relative_to(src_dir)))
            elif '@Repository' in content:
                components["repositories"].append(str(java_file.relative_to(src_dir)))
            elif '@Entity' in content:
                components["entities"].append(str(java_file.relative_to(src_dir)))
            elif '@Configuration' in content:
                components["configs"].append(str(java_file.relative_to(src_dir)))
        
        components["total_components"] = (
            len(components["controllers"]) +
            len(components["services"]) +
            len(components["repositories"]) +
            len(components["entities"]) +
            len(components["configs"])
        )
        
        return components
    
    def _analyze_configuration(self, project_dir: Path) -> Dict[str, Any]:
        """Analyze project configuration files.
        
        Args:
            project_dir: Project directory path
            
        Returns:
            Configuration analysis
        """
        config = {
            "application_properties": None,
            "application_yml": None,
            "database_config": None,
            "server_port": None,
            "profiles": []
        }
        
        resources_dir = project_dir / "src" / "main" / "resources"
        if not resources_dir.exists():
            return config
        
        # Check for application.properties
        app_props = resources_dir / "application.properties"
        if app_props.exists():
            config["application_properties"] = True
            content = app_props.read_text(encoding='utf-8')
            
            # Extract common configurations
            port_match = re.search(r'server\.port\s*=\s*(\d+)', content)
            if port_match:
                config["server_port"] = port_match.group(1)
            
            db_match = re.search(r'spring\.datasource\.url\s*=\s*(.+)', content)
            if db_match:
                config["database_config"] = db_match.group(1).strip()
        
        # Check for application.yml
        app_yml = resources_dir / "application.yml"
        if app_yml.exists():
            config["application_yml"] = True
        
        # Check for profile-specific configs
        for profile_file in resources_dir.glob("application-*.properties"):
            profile_name = profile_file.stem.replace("application-", "")
            config["profiles"].append(profile_name)
        
        for profile_file in resources_dir.glob("application-*.yml"):
            profile_name = profile_file.stem.replace("application-", "")
            if profile_name not in config["profiles"]:
                config["profiles"].append(profile_name)
        
        return config
