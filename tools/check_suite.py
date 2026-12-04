"""Validate the collection index, bundled resources and portable project links."""
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parents[1]


def require(truth, message):
    if not truth:
        raise ValueError(message)


def check_entry(entry):
    src = ROOT / entry["path"]
    skill_id = entry["id"]
    require(src.parent.name == skill_id and src.name == "SKILL.md", f"目录与入口名不符：{skill_id}")
    text = src.read_text(encoding="utf-8")
    require(text.startswith("---\n") and "\n---\n" in text[4:], f"缺少 frontmatter：{skill_id}")
    header = text.split("---\n", 2)[1]
    require(re.search(rf"^name: {re.escape(skill_id)}\s*$", header, re.M), f"标识不一致：{skill_id}")
    require(re.search(r"^description:\s+\S", header, re.M), f"缺少触发描述：{skill_id}")
    require(entry.get("when") and entry.get("output"), f"目录项不完整：{skill_id}")
    for section in entry.get("execution_sections", []):
        marker = "## " + section
        require(marker in text, f"缺少 Agent 执行段落：{skill_id} {section}")
        body = text.split(marker, 1)[1].split("\n## ", 1)[0].strip()
        require(bool(body), f"执行段落为空：{skill_id} {section}")
    if "upstream" in entry:
        require((src.parent / "LICENSE").is_file(), f"缺少上游许可证：{skill_id}")
        require(hashlib.sha256(src.read_bytes()).hexdigest() == entry["sha256"], f"原版文件已变更：{skill_id}")


def check_links():
    count = 0
    for path in ROOT.rglob("*.md"):
        if any(part.startswith(".") for part in path.relative_to(ROOT).parts):
            continue
        in_code = False
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.lstrip().startswith(("```", "~~~")):
                in_code = not in_code
                continue
            if in_code:
                continue
            for link in re.findall(r"\[[^\]]*\]\(([^)\s]+)\)", line):
                url = urlsplit(link)
                if url.scheme or url.netloc or not url.path:
                    continue
                target = (path.parent / unquote(url.path)).resolve()
                require(target == ROOT or ROOT in target.parents, f"链接指向集合之外：{path.name} {link}")
                require(target.exists(), f"失效链接：{path.relative_to(ROOT)} → {link}")
                count += 1
    return count


def check_openapi():
    path = ROOT / "skills/project-api/references/claim-ticket.openapi.json"
    document = json.loads(path.read_text(encoding="utf-8"))
    def visit(node):
        if isinstance(node, list):
            for child in node:
                visit(child)
        elif isinstance(node, dict):
            if "$ref" in node:
                ref = node["$ref"]
                require(ref.startswith("#/"), f"契约要求未打包的引用：{ref}")
                current = document
                for part in ref[2:].split("/"):
                    current = current[part.replace("~1", "/").replace("~0", "~")]
            for child in node.values():
                visit(child)
    visit(document)


def check_workflow(catalog):
    path = (ROOT / catalog["workflow"]).resolve()
    require(ROOT in path.parents, "工作流文件必须在集合中")
    graph = json.loads(path.read_text(encoding="utf-8"))
    entries = {entry["id"]: entry for entry in catalog["skills"]}
    require(graph["entry_skill"] == catalog["entry"], "工作流与索引入口不一致")
    require(entries[catalog["entry"]]["kind"] == "orchestrator", "总入口类型错误")
    stages = {stage["id"]: stage for stage in graph["stages"]}
    require(len(stages) == len(graph["stages"]), "工作流阶段重复")
    skills = {stage["skill"] for stage in stages.values()}
    require(len(skills) == len(stages), "多个阶段指向相同 Skill")
    require(skills == {key for key, value in entries.items() if value["kind"] == "workflow"},
            "工作流阶段与索引不一致")
    require(set(graph["modes"]) == {"plan", "review", "implement"}, "工作模式不完整")
    for mode, definition in graph["modes"].items():
        require(definition["end"] and definition["implementation"] == (mode == "implement"),
                f"工作模式范围错误：{mode}")
    for stage_id, stage in stages.items():
        require(stage["exit"], f"缺少阶段完成条件：{stage_id}")
        require(stage["next"] is None or stage["next"] in stages, f"未知下一阶段：{stage_id}")
        require(set(stage["uses"]) == set(entries[stage["skill"]]["related"]),
                f"阶段专项与索引不一致：{stage_id}")
        for skill in stage["uses"]:
            require(skill in entries and entries[skill]["kind"] == "capability", f"未知专项：{skill}")
        require(stage["returns"], f"缺少失败恢复路径：{stage_id}")
        for recovery in stage["returns"]:
            require(recovery["to"] in stages and recovery["when"], f"无效回退：{stage_id}")
    visited = set()
    current = "discovery"
    while current is not None:
        require(current in stages and current not in visited, "前向阶段遗漏或循环")
        visited.add(current)
        current = stages[current]["next"]
    require(visited == set(stages), "存在不可达阶段")
    routes = graph["routes"]
    require(len({route["task"] for route in routes}) == len(routes), "任务入口重复")
    for route in routes:
        require(route["entry"] in stages, f"未知任务入口：{route['task']}")
    return len(stages)


def main():
    catalog = json.loads((ROOT / "catalog.json").read_text(encoding="utf-8"))
    entries = catalog["skills"]
    ids = {entry["id"] for entry in entries}
    require(len(ids) == len(entries) and catalog["entry"] in ids, "索引标识重复或缺少总入口")
    discovered = {str(path.relative_to(ROOT)) for folder in ("skills", "upstream")
                  for path in (ROOT / folder).glob("*/SKILL.md")}
    require(discovered == {entry["path"] for entry in entries}, "实际 Skill 目录与索引不同")
    for entry in entries:
        check_entry(entry)
        require(set(entry["related"]) <= ids, f"未知相关 Skill：{entry['id']}")
    router = (ROOT / "skills/project-delivery/SKILL.md").read_text(encoding="utf-8")
    for entry in entries:
        if entry["default"] and entry["id"] != catalog["entry"]:
            require(entry["id"] in router, f"总入口未列出 {entry['id']}")
    check_openapi()
    stages = check_workflow(catalog)
    print(f"通过：{len(entries)} 个 Skill 入口、{stages} 个工作流阶段、{check_links()} 条本地资料链接、OpenAPI 内部引用和上游指纹。")


if __name__ == "__main__":
    try:
        main()
    except (OSError, ValueError, KeyError) as exc:
        sys.exit(f"校验失败：{exc}")
