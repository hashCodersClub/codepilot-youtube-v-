from pathlib import Path
import subprocess


# ============================================================
# WORKSPACE CONFIGURATION
# ============================================================

WORKSPACE = Path("workspace").resolve()

IGNORED_DIRS = {
    ".git",
    ".pytest_cache",
    "__pycache__",
    ".venv",
    "node_modules",
}


# ============================================================
# SECURITY
# ============================================================

def _safe_path(path: str) -> Path | None:
    """
    Resolve a path and ensure it stays inside the workspace.
    """

    try:
        file_path = (WORKSPACE / path).resolve()
        file_path.relative_to(WORKSPACE)
        return file_path

    except (ValueError, OSError):
        return None


# ============================================================
# TOOL 1 — LIST FILES
# ============================================================

def list_files(path: str = ".") -> list[str] | str:
    """
    List files inside the CodePilot workspace.

    Args:
        path: Relative directory to inspect.
    """

    directory = _safe_path(path)

    if directory is None:
        return "Error: Access denied."

    if not directory.exists():
        return f"Error: Directory not found: {path}"

    if not directory.is_dir():
        return f"Error: Path is not a directory: {path}"

    files = []

    try:
        for file_path in directory.rglob("*"):

            if not file_path.is_file():
                continue

            if any(
                part in IGNORED_DIRS
                for part in file_path.parts
            ):
                continue

            files.append(
                str(file_path.relative_to(WORKSPACE))
            )

        return sorted(files)

    except Exception as error:
        return f"Error listing files: {error}"


# ============================================================
# TOOL 2 — SEARCH FILES
# ============================================================

def search_files(query: str) -> list[str] | str:
    """
    Search text files in the workspace for a query.

    Returns matching file paths with line numbers.
    """

    if not query or not query.strip():
        return "Error: Search query cannot be empty."

    results = []

    try:
        for file_path in WORKSPACE.rglob("*"):

            if not file_path.is_file():
                continue

            if any(
                part in IGNORED_DIRS
                for part in file_path.parts
            ):
                continue

            try:
                content = file_path.read_text(
                    encoding="utf-8"
                )

            except (UnicodeDecodeError, PermissionError):
                continue

            for line_number, line in enumerate(
                content.splitlines(),
                start=1,
            ):

                if query.lower() in line.lower():

                    relative_path = str(
                        file_path.relative_to(WORKSPACE)
                    )

                    results.append(
                        f"{relative_path}:{line_number}: "
                        f"{line.strip()}"
                    )

        if not results:
            return f"No matches found for: {query}"

        return results

    except Exception as error:
        return f"Error searching files: {error}"


# ============================================================
# TOOL 3 — READ FILE
# ============================================================

def read_file(path: str) -> str:
    """
    Read a UTF-8 text file from the workspace.
    """

    file_path = _safe_path(path)

    if file_path is None:
        return "Error: Access denied."

    if not file_path.exists():
        return f"Error: File not found: {path}"

    if not file_path.is_file():
        return f"Error: Path is not a file: {path}"

    try:
        return file_path.read_text(
            encoding="utf-8"
        )

    except UnicodeDecodeError:
        return (
            f"Error: Could not read '{path}' "
            "because it is not a UTF-8 text file."
        )

    except PermissionError:
        return (
            f"Error: Permission denied while "
            f"reading '{path}'."
        )

    except Exception as error:
        return f"Error reading '{path}': {error}"


# ============================================================
# TOOL 4 — WRITE FILE
# ============================================================

def write_file(
    path: str,
    content: str,
) -> str:
    """
    Write complete file contents inside the workspace.
    """

    file_path = _safe_path(path)

    if file_path is None:
        return "Error: Access denied."

    try:

        file_path.parent.mkdir(
            parents=True,
            exist_ok=True,
        )

        file_path.write_text(
            content,
            encoding="utf-8",
        )

        return f"Successfully wrote file: {path}"

    except PermissionError:
        return (
            f"Error: Permission denied while "
            f"writing '{path}'."
        )

    except Exception as error:
        return f"Error writing '{path}': {error}"


# ============================================================
# TOOL 5 — RUN COMMAND
# ============================================================

def run_command(command: str) -> str:
    """
    Execute a shell command inside the workspace.
    """

    if not command or not command.strip():
        return "Error: Command cannot be empty."

    try:

        result = subprocess.run(
            command,
            cwd=WORKSPACE,
            shell=True,
            capture_output=True,
            text=True,
            timeout=30,
        )

        return (
            f"Exit code: {result.returncode}\n\n"
            f"STDOUT:\n{result.stdout}\n\n"
            f"STDERR:\n{result.stderr}"
        )

    except subprocess.TimeoutExpired:
        return (
            "Error: Command timed out after "
            "30 seconds."
        )

    except Exception as error:
        return (
            f"Error executing command: {error}"
        )


# ============================================================
# TOOL REGISTRY
# ============================================================

AVAILABLE_TOOLS = {
    "list_files": list_files,
    "search_files": search_files,
    "read_file": read_file,
    "write_file": write_file,
    "run_command": run_command,
}