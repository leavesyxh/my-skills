#!/usr/bin/env python3
"""
批量校验工作区内所有 Skill。
读取 registry.json 中登记的 skill，逐一校验：
  1. 目录与 SKILL.md 存在
  2. name 符合 ^[a-z0-9-]+$，与目录名一致
  3. description 存在且不含尖括号
用法：python scripts/validate_all.py
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def load_registry():
    p = ROOT / "registry.json"
    with p.open(encoding="utf-8") as f:
        return json.load(f)


def validate_skill(entry):
    """返回 (ok: bool, errors: list[str])"""
    errors = []
    name = entry.get("name", "")
    rel = entry.get("path", "")
    skill_dir = ROOT / rel

    if not skill_dir.is_dir():
        return False, [f"目录不存在: {rel}"]

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return False, ["SKILL.md 不存在"]

    try:
        content = skill_md.read_text(encoding="utf-8")
    except Exception as e:
        return False, [f"SKILL.md 读取失败: {e}"]

    m = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not m:
        return False, ["frontmatter 格式无效（须以 --- 包裹）"]
    fm = m.group(1)

    name_m = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
    if not name_m:
        errors.append("缺少 name 字段")
    else:
        actual = name_m.group(1).strip()
        if not re.match(r"^[a-z0-9-]+$", actual):
            errors.append(f"name 不是小写连字符格式: {actual}")
        if actual != skill_dir.name:
            errors.append(f"name({actual}) 与目录名({skill_dir.name}) 不一致")
        if actual != name:
            errors.append(f"name({actual}) 与 registry 登记({name}) 不一致")

    desc_m = re.search(r"^description:\s*(.+)$", fm, re.MULTILINE)
    if not desc_m:
        errors.append("缺少 description 字段")
    else:
        desc = desc_m.group(1).strip()
        if "<" in desc or ">" in desc:
            errors.append("description 含尖括号")

    if not (skill_dir / "CHANGELOG.md").is_file():
        errors.append("缺少 CHANGELOG.md")

    return (len(errors) == 0), errors


def main():
    registry = load_registry()
    skills = registry.get("skills", [])
    if not skills:
        print("registry.json 中未登记任何 skill")
        return 0

    failed = 0
    print(f"校验 {len(skills)} 个 Skill...\n")
    for entry in skills:
        ok, errors = validate_skill(entry)
        mark = "OK  " if ok else "FAIL"
        print(f"[{mark}] {entry.get('name')}")
        for e in errors:
            print(f"       - {e}")
        if not ok:
            failed += 1

    print(f"\n结果：{len(skills) - failed}/{len(skills)} 通过")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
