"""Install complete, independently discoverable skills from this local collection."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import tempfile


ROOT = Path(__file__).resolve().parents[1]
PROJECT_DIRS = {"codex": ".agents/skills", "claude": ".claude/skills", "opencode": ".opencode/skills"}


def fingerprint(folder):
    """Compare names and contents, including additional files in an installed copy."""
    result = {}
    for path in folder.rglob("*"):
        relative = path.relative_to(folder).as_posix()
        if path.is_symlink():
            result[relative] = ("link", os.readlink(path))
        elif path.is_file():
            result[relative] = ("file", hashlib.sha256(path.read_bytes()).hexdigest())
        elif path.is_dir():
            result[relative] = ("directory",)
        else:
            result[relative] = ("special",)
    return result


def state(source, target):
    if not os.path.lexists(target):
        return "new"
    if target.is_dir() and fingerprint(target) == fingerprint(source):
        return "same"
    return "conflict"


def target_directory(args):
    if args.project is not None:
        project = args.project.expanduser().resolve()
        if not project.is_dir():
            raise ValueError(f"项目目录不存在：{project}")
        return project / PROJECT_DIRS[args.tool]
    if args.tool == "opencode":
        config_home = Path(os.environ.get("XDG_CONFIG_HOME") or Path.home() / ".config")
        return config_home / "opencode" / "skills"
    return Path.home() / PROJECT_DIRS[args.tool]


def run(args):
    entries = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))["skills"]
    by_id = {entry["id"]: entry for entry in entries}
    selected = list(dict.fromkeys(args.only)) if args.only else [e["id"] for e in entries if e["default"]]
    unknown = sorted(set(selected) - by_id.keys())
    if unknown:
        raise ValueError("未知 Skill：" + ", ".join(unknown))
    destination = target_directory(args)
    pending = []
    collisions = []
    unchanged = []
    for skill_id in selected:
        source_file = ROOT / by_id[skill_id]["path"]
        if not source_file.is_file():
            raise ValueError(f"找不到源入口：{source_file}")
        output = destination / skill_id
        current = state(source_file.parent, output)
        if current == "conflict":
            collisions.append(str(output))
        elif current == "same":
            unchanged.append(skill_id)
        else:
            pending.append((source_file.parent, output))
    if collisions:
        raise ValueError("同名目录内容不同，请先人工核对：" + ", ".join(collisions))

    print(f"目标目录 {destination}")
    for skill_id in unchanged:
        print(f"已有相同版本 {skill_id}")
    if args.dry_run:
        for source, _ in pending:
            print(f"将安装 {source.name}")
        return
    if not pending:
        return

    destination.mkdir(parents=True, exist_ok=True)
    # Prepare complete folders before publishing them; interrupted runs can be retried.
    with tempfile.TemporaryDirectory(prefix=".project-skills-stage-", dir=destination) as tmp:
        staging = Path(tmp)
        for source, output in pending:
            shutil.copytree(source, staging / output.name)
        for source, output in pending:
            current = state(source, output)
            if current == "same":
                continue
            if current == "conflict":
                raise ValueError(f"安装过程中出现同名目录：{output}")
            try:
                (staging / output.name).rename(output)
            except OSError:
                if state(source, output) != "same":
                    raise
            print(f"已安装 {output.name}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("tool", choices=PROJECT_DIRS)
    scope = parser.add_mutually_exclusive_group(required=True)
    scope.add_argument("--project", type=Path, metavar="PATH", help="已有项目的根目录")
    scope.add_argument("--user", action="store_true", help="当前账号的本机用户目录")
    parser.add_argument("--only", nargs="+", metavar="ID", help="只安装列出的标识（可含选配原版）")
    parser.add_argument("--dry-run", action="store_true", help="只检查并列出将安装的内容")
    args = parser.parse_args()
    try:
        run(args)
    except (ValueError, OSError) as exc:
        parser.exit(1, f"{exc}\n")


if __name__ == "__main__":
    main()
