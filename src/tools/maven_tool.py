"""Maven operations tool for managing Maven projects."""

import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List, Optional
import re

from .base_tool import BaseDevTool
from pydantic import Field


class MavenTool(BaseDevTool):
    """Manage Maven operations and dependencies."""
    
    name: str = "Maven Tool"
    description: str = (
        "Manages Maven operations including adding dependencies, "
        "updating pom.xml, running Maven goals, and analyzing project structure."
    )
    
    project_path: str = Field(
        ...,
        description="Path to the Maven project"
    )
    
    def _run(
        self,
        operation: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute Maven operation.
        
        Args:
            operation: Operation to perform (required)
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
                "hint": "Specify operation: add_dependency, remove_dependency, clean, install, etc.",
                "available_operations": [
                    "add_dependency (group_id, artifact_id, version, scope)",
                    "remove_dependency (group_id, artifact_id)",
                    "update_property (property_name, value)",
                    "list_dependencies",
                    "dependency_tree",
                    "clean",
                    "install",
                ]
            }
        
        operation = str(operation).strip()
        logger.tool_execution(self.name, f"operation={operation}")
        
        project_dir = Path(self.project_path)
        pom_file = project_dir / "pom.xml"
        
        if not pom_file.exists():
            return {
                "success": False,
                "error": f"pom.xml not found in {self.project_path}"
            }
        
        operations = {
            "add_dependency": self._add_dependency,
            "remove_dependency": self._remove_dependency,
            "update_property": self._update_property,
            "list_dependencies": self._list_dependencies,
            "dependency_tree": self._dependency_tree,
            "clean": self._clean_project,
            "install": self._install_project,
        }
        
        if operation not in operations:
            return {
                "success": False,
                "error": f"Unknown operation: {operation}"
            }
        
        return operations[operation](pom_file, **kwargs)
    
    def _add_dependency(
        self,
        pom_file: Path,
        group_id: str,
        artifact_id: str,
        version: Optional[str] = None,
        scope: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Add a dependency to pom.xml.
        
        Args:
            pom_file: Path to pom.xml
            group_id: Maven group ID
            artifact_id: Maven artifact ID
            version: Version (optional)
            scope: Dependency scope (optional)
            
        Returns:
            Operation result
        """
        try:
            tree = ET.parse(pom_file)
            root = tree.getroot()
            
            # Define namespace
            ns = {'maven': 'http://maven.apache.org/POM/4.0.0'}
            ET.register_namespace('', 'http://maven.apache.org/POM/4.0.0')
            
            # Find or create dependencies section
            dependencies = root.find('.//maven:dependencies', ns)
            if dependencies is None:
                dependencies = ET.SubElement(root, 'dependencies')
            
            # Check if dependency already exists
            for dep in dependencies.findall('maven:dependency', ns):
                g = dep.find('maven:groupId', ns)
                a = dep.find('maven:artifactId', ns)
                if g is not None and a is not None:
                    if g.text == group_id and a.text == artifact_id:
                        return {
                            "success": False,
                            "error": f"Dependency {group_id}:{artifact_id} already exists"
                        }
            
            # Create new dependency element
            dependency = ET.SubElement(dependencies, 'dependency')
            
            group_elem = ET.SubElement(dependency, 'groupId')
            group_elem.text = group_id
            
            artifact_elem = ET.SubElement(dependency, 'artifactId')
            artifact_elem.text = artifact_id
            
            if version:
                version_elem = ET.SubElement(dependency, 'version')
                version_elem.text = version
            
            if scope:
                scope_elem = ET.SubElement(dependency, 'scope')
                scope_elem.text = scope
            
            # Write back to file
            tree.write(pom_file, encoding='utf-8', xml_declaration=True)
            
            return {
                "success": True,
                "dependency": f"{group_id}:{artifact_id}" + (f":{version}" if version else ""),
                "message": "Dependency added successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _remove_dependency(
        self,
        pom_file: Path,
        group_id: str,
        artifact_id: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Remove a dependency from pom.xml.
        
        Args:
            pom_file: Path to pom.xml
            group_id: Maven group ID
            artifact_id: Maven artifact ID
            
        Returns:
            Operation result
        """
        try:
            tree = ET.parse(pom_file)
            root = tree.getroot()
            
            ns = {'maven': 'http://maven.apache.org/POM/4.0.0'}
            ET.register_namespace('', 'http://maven.apache.org/POM/4.0.0')
            
            dependencies = root.find('.//maven:dependencies', ns)
            if dependencies is None:
                return {
                    "success": False,
                    "error": "No dependencies section found"
                }
            
            # Find and remove the dependency
            removed = False
            for dep in dependencies.findall('maven:dependency', ns):
                g = dep.find('maven:groupId', ns)
                a = dep.find('maven:artifactId', ns)
                if g is not None and a is not None:
                    if g.text == group_id and a.text == artifact_id:
                        dependencies.remove(dep)
                        removed = True
                        break
            
            if not removed:
                return {
                    "success": False,
                    "error": f"Dependency {group_id}:{artifact_id} not found"
                }
            
            tree.write(pom_file, encoding='utf-8', xml_declaration=True)
            
            return {
                "success": True,
                "dependency": f"{group_id}:{artifact_id}",
                "message": "Dependency removed successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _update_property(
        self,
        pom_file: Path,
        property_name: str,
        property_value: str,
        **kwargs
    ) -> Dict[str, Any]:
        """Update a property in pom.xml.
        
        Args:
            pom_file: Path to pom.xml
            property_name: Property name
            property_value: New property value
            
        Returns:
            Operation result
        """
        try:
            tree = ET.parse(pom_file)
            root = tree.getroot()
            
            ns = {'maven': 'http://maven.apache.org/POM/4.0.0'}
            ET.register_namespace('', 'http://maven.apache.org/POM/4.0.0')
            
            properties = root.find('.//maven:properties', ns)
            if properties is None:
                properties = ET.SubElement(root, 'properties')
            
            # Find or create property
            prop = properties.find(f'maven:{property_name}', ns)
            if prop is None:
                prop = ET.SubElement(properties, property_name)
            
            prop.text = property_value
            
            tree.write(pom_file, encoding='utf-8', xml_declaration=True)
            
            return {
                "success": True,
                "property": property_name,
                "value": property_value,
                "message": "Property updated successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _list_dependencies(self, pom_file: Path, **kwargs) -> Dict[str, Any]:
        """List all dependencies in pom.xml.
        
        Args:
            pom_file: Path to pom.xml
            
        Returns:
            List of dependencies
        """
        try:
            tree = ET.parse(pom_file)
            root = tree.getroot()
            
            ns = {'maven': 'http://maven.apache.org/POM/4.0.0'}
            
            dependencies = []
            deps = root.findall('.//maven:dependencies/maven:dependency', ns)
            
            for dep in deps:
                group_id = dep.find('maven:groupId', ns)
                artifact_id = dep.find('maven:artifactId', ns)
                version = dep.find('maven:version', ns)
                scope = dep.find('maven:scope', ns)
                
                if group_id is not None and artifact_id is not None:
                    dependencies.append({
                        "groupId": group_id.text,
                        "artifactId": artifact_id.text,
                        "version": version.text if version is not None else "inherited",
                        "scope": scope.text if scope is not None else "compile"
                    })
            
            return {
                "success": True,
                "dependencies": dependencies,
                "count": len(dependencies)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _dependency_tree(self, pom_file: Path, **kwargs) -> Dict[str, Any]:
        """Get Maven dependency tree.
        
        Args:
            pom_file: Path to pom.xml
            
        Returns:
            Dependency tree
        """
        try:
            result = subprocess.run(
                ["mvn", "dependency:tree"],
                cwd=pom_file.parent,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "success": result.returncode == 0,
                "tree": result.stdout if result.returncode == 0 else None,
                "error": result.stderr if result.returncode != 0 else None
            }
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Command timed out"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "Maven not found"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _clean_project(self, pom_file: Path, **kwargs) -> Dict[str, Any]:
        """Run Maven clean.
        
        Args:
            pom_file: Path to pom.xml
            
        Returns:
            Operation result
        """
        try:
            result = subprocess.run(
                ["mvn", "clean"],
                cwd=pom_file.parent,
                capture_output=True,
                text=True,
                timeout=60
            )
            
            return {
                "success": result.returncode == 0,
                "message": "Project cleaned successfully" if result.returncode == 0 else "Clean failed",
                "output": result.stdout,
                "error": result.stderr if result.returncode != 0 else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _install_project(self, pom_file: Path, **kwargs) -> Dict[str, Any]:
        """Run Maven install.
        
        Args:
            pom_file: Path to pom.xml
            
        Returns:
            Operation result
        """
        try:
            result = subprocess.run(
                ["mvn", "install", "-DskipTests"],
                cwd=pom_file.parent,
                capture_output=True,
                text=True,
                timeout=180
            )
            
            return {
                "success": result.returncode == 0,
                "message": "Project installed successfully" if result.returncode == 0 else "Install failed",
                "output": result.stdout,
                "error": result.stderr if result.returncode != 0 else None
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
