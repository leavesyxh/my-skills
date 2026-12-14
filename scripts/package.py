#!/usr/bin/env python3
"""
按 Skill 打包为可分发的 zip。
用法：python scripts/package.py <skill-name>
输出：dist/<skill-name>.zip
打包前自动校验该 skill。
"""
import json
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"


def find_entry(name):
    with (ROOT / "registry.json").open(encoding="utf-8") as f:
        skills = json.load(f).get("skills", [])
    return next((s for s in skills if s["name"] == name), None)


def check_skill(skill_dir):
    """返回 (ok, errors)，复用 validate_all 的规则"""
    errors = []
    md = skill_dir / "SKILL.md"
    if not md.is_file():
        return False, ["SKILL.md 不存在"]
    content = md.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---", content, re.DOTALL)
    if not m:
        return False, ["frontmatter 格式无效"]
    fm = m.group(1)
    nm = re.search(r"^name:\s*(.+)$", fm, re.MULTILINE)
    if not nm:
        errors.append("缺少 name")
    elif not re.match(r"^[a-z0-9-]+$", nm.group(1).strip()):
        errors.append("name 格式不合规")
    if not re.search(r"^description:\s*(.+)$", fm, re.MULTILINE):
        errors.append("缺少 description")
    return (len(errors) == 0), errors


def main():
    if len(sys.argv) < 2:
        print("用法: python scripts/package.py <skill-name>")
        return 1
    name = sys.argv[1]
    entry = find_entry(name)
    if not entry:
        print(f"registry.json 中未找到 skill: {name}")
        return 1

    skill_dir = ROOT / entry["path"]
    ok, errors = check_skill(skill_dir)
    if not ok:
        print("校验失败，未打包:")
        for e in errors:
            print(f"  - {e}")
        return 1

    DIST.mkdir(exist_ok=True)
    version = entry.get("version", "0.0.0")
    zip_path = DIST / f"{name}-v{version}.zip"
    with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
        for f in skill_dir.rglob("*"):
            if f.is_file():
                zf.write(f, f.relative_to(skill_dir.parent))
    print(f"已打包: {zip_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
