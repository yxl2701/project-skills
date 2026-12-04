"""Check tracked working-tree files for common accidental publication leaks.

This is a narrow heuristic check, not a guarantee that files contain no secrets.
It prints locations and categories, never the matched sensitive values.
"""
from pathlib import Path
import re
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[1]
PATTERNS = {
    "personal absolute path": re.compile(r"/(?:home|Users)/[A-Za-z0-9_.-]+/|[A-Z]:\\Users\\[^\\\s]+", re.I),
    "GitHub token": re.compile(r"\b(?:gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,})\b"),
    "API key": re.compile(r"\bsk-(?:proj-)?[A-Za-z0-9_-]{24,}\b"),
    "private key": re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"),
    "AWS access key": re.compile(r"\b(?:AKIA|ASIA)[A-Z0-9]{16}\b"),
}
EMAIL = re.compile(r"\b[A-Za-z0-9._%+-]+@([A-Za-z0-9.-]+\.[A-Za-z]{2,})\b")
PUBLIC_EMAIL_DOMAINS = {"users.noreply.github.com", "example.com", "example.org", "example.net"}


def findings(path, text):
    result = []
    for number, line in enumerate(text.splitlines(), 1):
        for category, pattern in PATTERNS.items():
            if pattern.search(line):
                result.append((path, number, category))
        # Third-party attribution is preserved verbatim; manually review new vendors.
        if not path.startswith("upstream/"):
            if any(match.group(1).lower() not in PUBLIC_EMAIL_DOMAINS for match in EMAIL.finditer(line)):
                result.append((path, number, "non-public email address"))
    return result


def main():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    issues = []
    count = 0
    for relative in filter(None, tracked):
        path = ROOT / relative
        if not path.exists():
            continue  # A deleted tracked file will not be published in the new commit.
        count += 1
        if path.is_symlink():
            issues.append((relative, 0, "unexpected symbolic link"))
            continue
        if path.name == ".env" or (path.name.startswith(".env.") and path.name != ".env.example"):
            issues.append((relative, 0, "environment file"))
        if path.suffix.lower() in {".log", ".pem", ".key", ".pyc", ".zip", ".sqlite", ".db"}:
            issues.append((relative, 0, "local data or credential file"))
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError:
            issues.append((relative, 0, "unexpected binary file"))
            continue
        issues.extend(findings(relative, text))
    for path, line, category in issues:
        print(f"{path}:{line}: {category}")
    if issues:
        sys.exit(f"Public file check failed: {len(issues)} findings; review before publishing.")
    print(f"Public file check passed: {count} tracked files; no configured patterns found.")


if __name__ == "__main__":
    main()
