import argparse
import os
import sys
import re

ALLOWED_EXTENSIONS = {
    '.py', '.js', '.ts', '.jsx', '.tsx', '.java', '.cpp', '.c', '.h', '.hpp',
    '.go', '.rs', '.sh', '.bash', '.md', '.txt', '.yaml', '.yml', '.json',
    '.html', '.css', '.scss', '.php'
}
SKIP_DIRS = {
    '.git', '__pycache__', 'node_modules', '.svn', 'venv', '.venv', 'env',
    'dist', 'build', '.idea', '.vscode', 'target'
}

def extract_todos_from_file(file_path, todos):
    rel_path = os.path.relpath(file_path)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line_num, line in enumerate(f, 1):
                if re.search(r'\bTODO\b', line, re.IGNORECASE):
                    todos.append({
                        'file': rel_path,
                        'line': line_num,
                        'text': line.rstrip('\r\n')
                    })
    except Exception as e:
        print(f"Warning: Could not process {rel_path}: {e}", file=sys.stderr)

def main():
    parser = argparse.ArgumentParser(
        description='Extract TODO comments from files or directories.'
    )
    parser.add_argument(
        'path',
        help='Path to file or directory to scan'
    )
    parser.add_argument(
        '-r', '--recursive',
        action='store_true',
        help='Recurse into subdirectories'
    )
    parser.add_argument(
        '-o', '--output',
        help='Output file (default: stdout)'
    )
    args = parser.parse_args()

    todos = []

    path = os.path.abspath(args.path)
    if not os.path.exists(path):
        print(f"Error: Path does not exist: {args.path}", file=sys.stderr)
        sys.exit(1)

    if os.path.isfile(path):
        if any(path.endswith(ext) for ext in ALLOWED_EXTENSIONS):
            extract_todos_from_file(path, todos)
    elif os.path.isdir(path):
        if args.recursive:
            for root, dirs, files in os.walk(path):
                dirs[:] = [d for d in dirs if d not in SKIP_DIRS and not d.startswith('.')]
                for filename in files:
                    if filename.startswith('.') or not any(filename.endswith(ext) for ext in ALLOWED_EXTENSIONS):
                        continue
                    file_path = os.path.join(root, filename)
                    extract_todos_from_file(file_path, todos)
        else:
            for filename in os.listdir(path):
                if filename.startswith('.'):
                    continue
                file_path = os.path.join(path, filename)
                if os.path.isfile(file_path) and any(filename.endswith(ext) for ext in ALLOWED_EXTENSIONS):
                    extract_todos_from_file(file_path, todos)
    else:
        print(f"Error: Invalid path: {args.path}", file=sys.stderr)
        sys.exit(1)

    todos.sort(key=lambda t: (t['file'], t['line']))

    if args.output:
        try:
            with open(args.output, 'w', encoding='utf-8') as out:
                for todo in todos:
                    print(f"{todo['file']}:{todo['line']}:{todo['text']}", file=out)
        except Exception as e:
            print(f"Error: Could not write to {args.output}: {e}", file=sys.stderr)
            sys.exit(1)
    else:
        for todo in todos:
            print(f"{todo['file']}:{todo['line']}:{todo['text']}")

if __name__ == "__main__":
    main()
