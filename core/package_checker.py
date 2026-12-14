import importlib.util
import os
import sys
import re
import fnmatch
from typing import List, Set, Tuple
import logging
import traceback

def parse_gitignore(gitignore_path: str) -> List[str]:
    """
    Parse .gitignore file and return a list of patterns to exclude.

    Args:
        gitignore_path: Path to the .gitignore file

    Returns:
        List of patterns to exclude
    """
    if not os.path.exists(gitignore_path):
        return []

    patterns = []
    with open(gitignore_path, 'r') as f:
        for line in f:
            line = line.strip()
            # Skip empty lines and comments
            if not line or line.startswith('#'):
                continue
            patterns.append(line)

    return patterns

def is_ignored(path: str, ignore_patterns: List[str], base_dir: str) -> bool:
    """
    Check if a path should be ignored based on gitignore patterns.

    Args:
        path: Path to check
        ignore_patterns: List of patterns to ignore
        base_dir: Base directory for relative paths

    Returns:
        True if path should be ignored, False otherwise
    """
    # Convert path to be relative to base_dir for matching
    rel_path = os.path.relpath(path, base_dir)

    for pattern in ignore_patterns:
        # Determine if pattern has a slash in the middle
        has_slash_in_middle = '/' in pattern.rstrip('/')
        path_parts = rel_path.split(os.sep)

        if not has_slash_in_middle:
            clean_pat = pattern.rstrip('/')
            for part in path_parts:
                if fnmatch.fnmatch(part, clean_pat):
                    return True
        else:
            clean_pat = pattern.lstrip('/')
            if pattern.endswith('/'):
                clean_dir_pat = clean_pat.rstrip('/')
                if fnmatch.fnmatch(rel_path, clean_dir_pat) or fnmatch.fnmatch(rel_path + '/', clean_pat):
                    return True
                for i in range(len(path_parts)):
                    parent_path = '/'.join(path_parts[:i+1])
                    if fnmatch.fnmatch(parent_path, clean_dir_pat) or fnmatch.fnmatch(parent_path + '/', clean_pat):
                        return True
            else:
                if fnmatch.fnmatch(rel_path, clean_pat):
                    return True
                for i in range(len(path_parts)):
                    parent_path = '/'.join(path_parts[:i+1])
                    if fnmatch.fnmatch(parent_path, clean_pat):
                        return True

    return False

def scan_imports_from_file(file_path: str) -> Set[str]:
    """
    Scan a Python file for import statements and extract module names.

    Args:
        file_path: Path to the Python file

    Returns:
        Set of imported module names
    """
    imports = set()
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()

        # Regular expressions to match different types of imports
        # 1. import module
        # 2. import module as alias
        # 3. from module import something
        import_patterns = [
            r'^\s*import\s+([a-zA-Z0-9_]+)',  # import module
            r'^\s*import\s+([a-zA-Z0-9_]+)(?:\s+as\s+[a-zA-Z0-9_]+)',  # import module as alias
            r'^\s*from\s+([a-zA-Z0-9_]+)(?:\.[a-zA-Z0-9_]+)*\s+import'  # from module import ...
        ]

        for line in content.split('\n'):
            for pattern in import_patterns:
                matches = re.findall(pattern, line)
                imports.update(matches)

    except Exception as e:
        logging.error(f"Error scanning imports from file {file_path}: {str(e)}")
        traceback.print_exc()
        sys.exit(1)

    return imports

def find_all_python_files(base_dir: str) -> List[str]:
    """
    Recursively find all Python files in the given directory,
    respecting .gitignore patterns.

    Args:
        base_dir: Base directory to search

    Returns:
        List of Python file paths
    """
    # Parse .gitignore file
    gitignore_path = os.path.join(base_dir, '.gitignore')
    ignore_patterns = parse_gitignore(gitignore_path)
    # Add non-code data directories that shouldn't be scanned
    ignore_patterns.append('piper_models/')

    python_files = []

    for root, dirs, files in os.walk(base_dir):
        # Check if the current directory should be ignored
        if is_ignored(root, ignore_patterns, base_dir):
            # Skip this directory
            dirs.clear()  # This prevents os.walk from recursing into this directory
            continue

        # Filter out ignored directories
        dirs[:] = [d for d in dirs if not is_ignored(os.path.join(root, d), ignore_patterns, base_dir)]

        # Add Python files that aren't ignored
        for file in files:
            if file.endswith('.py'):
                file_path = os.path.join(root, file)
                if not is_ignored(file_path, ignore_patterns, base_dir):
                    python_files.append(file_path)

    return python_files

def is_module_importable(module_name: str) -> bool:
    """
    Check if a module can be imported without actually importing it.

    Args:
        module_name: Name of the module to check

    Returns:
        True if the module can be imported, False otherwise
    """
    try:
        # Check if the module can be imported without actually importing it
        spec = importlib.util.find_spec(module_name)
        return spec is not None
    except (ImportError, AttributeError, ValueError):
        return False

def check_imports(modules: Set[str]) -> Tuple[bool, List[str]]:
    """
    Check if modules are importable without actually importing them.

    Args:
        modules: Set of module names to check

    Returns:
        Tuple of (all_importable, missing_modules)
    """
    missing_modules = []

    # Skip standard library modules and local project modules
    std_lib_modules = set(sys.builtin_module_names)
    project_modules = {'core', 'pipeline_components', 'performance_tests', 'power_measurement', 'benchmarks'}

    for module in modules:
        # Skip standard library and local project modules
        if module in std_lib_modules or module in project_modules:
            continue

        # Check if the module is importable without importing it
        if not is_module_importable(module):
            missing_modules.append(module)

    return len(missing_modules) == 0, missing_modules

def check_dependencies() -> None:
    """
    Scan the codebase for imports and check if they are importable.
    Exit with error message if any required packages are missing.
    """
    # Get the project root directory
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    print("Checking dependencies...")

    # Find all Python files, respecting .gitignore
    python_files = find_all_python_files(base_dir)

    # Extract all imports
    all_imports = set()
    for file_path in python_files:
        # Skip the current file to avoid circular dependency
        if os.path.basename(file_path) == os.path.basename(__file__):
            continue

        file_imports = scan_imports_from_file(file_path)
        all_imports.update(file_imports)

    # Check if all imports are importable
    all_importable, missing_modules = check_imports(all_imports)

    # Exit if imports are missing
    if not all_importable:
        print("\nError: Missing required packages. Please install them or activate the correct virtual environment.")
        print("\nMissing packages:")
        for module in missing_modules:
            print(f"  - {module}")
        print("\nYou might need to run: ./setup.sh --run-parts=python-config")
        sys.exit(1)

    print("All dependencies are available.")
