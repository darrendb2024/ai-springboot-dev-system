"""File operations tool for reading and writing files."""

from pathlib import Path
from typing import Dict, Any, Optional, List
import os
import shutil

from .base_tool import BaseDevTool
from pydantic import Field


class FileOperations(BaseDevTool):
    """Perform file and directory operations."""

    name: str = "File Operations"
    description: str = (
        "Reads, writes, creates, deletes, and manipulates files and directories. "
        "Supports text files, creating directory structures, and file searching. "
        "Operations: read/read_file, write/write_file, list/list_files/list_dir/ls, "
        "create_dir/create_directory/mkdir, delete/delete_file, exists/check_exists, "
        "copy/copy_file, move/move_file, search/search_files, append. "
        "Args: operation (str), path/file_path (str), content (for write), encoding, etc."
    )

    base_path: str = Field(
        ...,
        description="Base path for file operations"
    )

    def _run(
        self,
        operation: Optional[str] = None,
        **kwargs
    ) -> Dict[str, Any]:
        """Execute file operation.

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
                "hint": "Specify operation: read, write, list, create_dir, delete, etc.",
                "available_operations": [
                    "read/read_file (file_path)",
                    "write/write_file (file_path, content)",
                    "list/list_files/list_dir/ls (dir_path)",
                    "create_dir/mkdir (dir_path)",
                    "delete/delete_file (file_path)",
                    "exists/check_exists (file_path)",
                    "copy/copy_file (source, destination)",
                    "move/move_file (source, destination)",
                    "search/search_files (pattern, dir_path)",
                    "append (file_path, content)",
                ]
            }

        # Normalize: agent/LLM may send "read <path>" or "write <path> <content>" in one string
        operation = str(operation).strip()
        if " " in operation:
            parts = operation.split(None, 1)
            op_name = parts[0].strip().lower()
            rest = parts[1].strip() if len(parts) > 1 else ""
            # All supported operation names for string splitting
            valid_ops = (
                "read", "read_file", "write", "write_file", "delete", "delete_file",
                "exists", "check_exists", "list", "list_files", "list_dir", "ls",
                "create_dir", "create_directory", "mkdir", "copy", "copy_file",
                "move", "move_file", "search", "search_files", "append"
            )
            if op_name in valid_ops:
                operation = op_name
                if rest and "path" not in kwargs and "file_path" not in kwargs:
                    kwargs = dict(kwargs)
                    kwargs["path"] = rest

        logger.tool_execution(self.name, f"operation={operation}")

        # Aliases: agent/LLM may use variations; map to same handler
        operations = {
            "read": self._read_file,
            "read_file": self._read_file,
            "write": self._write_file,
            "write_file": self._write_file,
            "append": self._append_file,
            "delete": self._delete_file,
            "delete_file": self._delete_file,
            "exists": self._check_exists,
            "check_exists": self._check_exists,
            "list": self._list_directory,
            "list_files": self._list_directory,
            "list_dir": self._list_directory,
            "ls": self._list_directory,
            "create_dir": self._create_directory,
            "create_directory": self._create_directory,
            "mkdir": self._create_directory,
            "copy": self._copy_file,
            "copy_file": self._copy_file,
            "move": self._move_file,
            "move_file": self._move_file,
            "search": self._search_files,
            "search_files": self._search_files,
        }

        if operation not in operations:
            return {
                "success": False,
                "error": f"Unknown operation: {operation}"
            }

        # Normalize: agents/LLM may send path as "path", "file_path", "file", "filename", "filePath", etc.
        kwargs = dict(kwargs)
        path_keys = ("path", "file_path", "file", "filename", "filePath", "target_file", "source")
        path_val = None
        for k in path_keys:
            if k in kwargs:
                path_val = kwargs.pop(k)
                break
        list_ops = ("list", "list_files", "list_dir", "ls", "create_dir", "create_directory", "mkdir", "search", "search_files")
        if path_val is not None:
            if operation in list_ops:
                kwargs.setdefault("dir_path", path_val)
            else:
                kwargs.setdefault("file_path", path_val)

        # For read/write/delete/etc. require file_path; for list/search require dir_path
        if operation in ("read", "read_file", "write", "write_file", "append", "delete", "exists"):
            if "file_path" not in kwargs or not kwargs.get("file_path"):
                return {
                    "success": False,
                    "error": f"Operation '{operation}' requires 'file_path' (or 'path'). Got: {list(kwargs.keys())}"
                }
        if operation in list_ops:
            kwargs.setdefault("dir_path", ".")

        return operations[operation](**kwargs)

    def _resolve_path(self, file_path: str) -> Path:
        """Resolve file path relative to base path."""
        path = Path(file_path)
        if not path.is_absolute():
            path = Path(self.base_path) / path
        return path

    def _read_file(self, file_path: str, encoding: str = "utf-8", **kwargs) -> Dict[str, Any]:
        """Read file contents."""
        try:
            path = self._resolve_path(file_path)
            if not path.exists():
                return {"success": False, "error": f"File not found: {file_path}"}
            if not path.is_file():
                return {"success": False, "error": f"Not a file: {file_path}"}
            content = path.read_text(encoding=encoding)
            return {
                "success": True,
                "content": content,
                "file_path": str(path),
                "size": path.stat().st_size,
                "lines": len(content.splitlines())
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _write_file(
        self,
        file_path: str,
        content: str,
        encoding: str = "utf-8",
        create_dirs: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """Write content to file."""
        try:
            path = self._resolve_path(file_path)
            if create_dirs:
                path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding=encoding)
            return {
                "success": True,
                "file_path": str(path),
                "size": len(content),
                "lines": len(content.splitlines()),
                "message": f"File written successfully: {file_path}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _append_file(
        self,
        file_path: str,
        content: str,
        encoding: str = "utf-8",
        **kwargs
    ) -> Dict[str, Any]:
        """Append content to file."""
        try:
            path = self._resolve_path(file_path)
            with open(path, "a", encoding=encoding) as f:
                f.write(content)
            return {
                "success": True,
                "file_path": str(path),
                "appended_size": len(content),
                "message": f"Content appended to: {file_path}"
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _delete_file(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Delete a file or directory."""
        try:
            path = self._resolve_path(file_path)
            if not path.exists():
                return {"success": False, "error": f"File not found: {file_path}"}
            if path.is_file():
                path.unlink()
            elif path.is_dir():
                shutil.rmtree(path)
            return {"success": True, "file_path": str(path), "message": f"Deleted: {file_path}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _check_exists(self, file_path: str, **kwargs) -> Dict[str, Any]:
        """Check if file exists."""
        try:
            path = self._resolve_path(file_path)
            return {
                "success": True,
                "exists": path.exists(),
                "is_file": path.is_file() if path.exists() else False,
                "is_dir": path.is_dir() if path.exists() else False,
                "file_path": str(path)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _list_directory(
        self,
        dir_path: str = ".",
        pattern: str = "*",
        recursive: bool = False,
        **kwargs
    ) -> Dict[str, Any]:
        """List directory contents."""
        try:
            path = self._resolve_path(dir_path)
            if not path.exists():
                resolved = str(path)
                return {
                    "success": False,
                    "error": f"Directory not found: {dir_path}",
                    "resolved_path": resolved,
                    "hint": "List parent (e.g. src/main/resources) to see available folders.",
                }
            if not path.is_dir():
                return {"success": False, "error": f"Not a directory: {dir_path}"}
            items = list(path.rglob(pattern)) if recursive else list(path.glob(pattern))
            files = []
            directories = []
            for item in items:
                rel = str(item.relative_to(path))
                if item.is_file():
                    files.append({"name": item.name, "path": rel, "size": item.stat().st_size})
                elif item.is_dir():
                    directories.append({"name": item.name, "path": rel})
            return {
                "success": True,
                "directory": str(path),
                "files": files,
                "directories": directories,
                "file_count": len(files),
                "dir_count": len(directories)
            }
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _create_directory(
        self,
        dir_path: str,
        parents: bool = True,
        **kwargs
    ) -> Dict[str, Any]:
        """Create directory."""
        try:
            path = self._resolve_path(dir_path)
            if path.exists():
                return {"success": False, "error": f"Directory already exists: {dir_path}"}
            path.mkdir(parents=parents)
            return {"success": True, "directory": str(path), "message": f"Directory created: {dir_path}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _copy_file(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Copy file or directory."""
        try:
            src = self._resolve_path(source)
            dst = self._resolve_path(destination)
            if not src.exists():
                return {"success": False, "error": f"Source not found: {source}"}
            if src.is_file():
                shutil.copy2(src, dst)
            else:
                shutil.copytree(src, dst)
            return {"success": True, "source": str(src), "destination": str(dst), "message": f"Copied {source} to {destination}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _move_file(self, source: str, destination: str, **kwargs) -> Dict[str, Any]:
        """Move file or directory."""
        try:
            src = self._resolve_path(source)
            dst = self._resolve_path(destination)
            if not src.exists():
                return {"success": False, "error": f"Source not found: {source}"}
            shutil.move(str(src), str(dst))
            return {"success": True, "source": str(src), "destination": str(dst), "message": f"Moved {source} to {destination}"}
        except Exception as e:
            return {"success": False, "error": str(e)}

    def _search_files(
        self,
        pattern: str,
        search_content: Optional[str] = None,
        dir_path: str = ".",
        **kwargs
    ) -> Dict[str, Any]:
        """Search for files by name or content."""
        try:
            path = self._resolve_path(dir_path)
            if not path.is_dir():
                return {"success": False, "error": f"Not a directory: {dir_path}"}
            matches = []
            for fp in path.rglob(pattern):
                if fp.is_file():
                    match = {"path": str(fp.relative_to(path)), "name": fp.name, "size": fp.stat().st_size}
                    if search_content:
                        try:
                            content = fp.read_text(encoding="utf-8", errors="ignore")
                            if search_content in content:
                                lines = content.splitlines()
                                match["content_matches"] = [(i + 1, line) for i, line in enumerate(lines) if search_content in line][:5]
                                matches.append(match)
                        except Exception:
                            pass
                    else:
                        matches.append(match)
            return {"success": True, "matches": matches, "count": len(matches)}
        except Exception as e:
            return {"success": False, "error": str(e)}
