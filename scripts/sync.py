#!/usr/bin/env python3
"""
将工作区内登记的 Skill 挂载到 CodeBuddy 加载目录（Windows 目录联接 junction）。
卸载：python scripts/sync.py --uninstall
说明：junction 对应用透明，无需管理员权限（普通用户即可创建）。
"""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOAD_DIR = Path.home() / ".codebuddy" / "skills"


def load_skills():
    with (ROOT / "registry.json").open(encoding="utf-8") as f:
        return json.load(f).get("skills", [])


def is_junction(p: Path) -> bool:
    if not p.exists():
        return False
    # Windows junction 表现为 reparse point
    # 用 lstat：stat 会跟随 junction 到目标目录，丢失 reparse 标志
    return bool(p.is_dir() and p.lstat().st_file_attributes & 0x400)


def create_junction(link: Path, target: Path) -> bool:
    for p in (link, target):
        if not p.parent.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
    cmd = f'cmd /c mklink /J "{link}" "{target}"'
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if r.returncode != 0:
        print(f"       挂载失败: {r.stdout.strip()} {r.stderr.strip()}")
        return False
    return True


def remove_link(p: Path) -> bool:
    if not p.exists():
        return True
    if p.is_dir():
        r = subprocess.run(f'cmd /c rmdir "{p}"', shell=True, capture_output=True, text=True)
        return r.returncode == 0
    else:
        p.unlink()
        return True


def main():
    uninstall = "--uninstall" in sys.argv
    skills = load_skills()
    if not skills:
        print("registry.json 中未登记任何 skill")
        return 0

    LOAD_DIR.mkdir(parents=True, exist_ok=True)
    print(f"加载目录: {LOAD_DIR}")
    print("操作: " + ("卸载挂载" if uninstall else "挂载 Skill") + "\n")

    failed = 0
    for entry in skills:
        name = entry["name"]
        target = ROOT / entry["path"]
        link = LOAD_DIR / name

        if uninstall:
            if link.exists() or is_junction(link):
                ok = remove_link(link)
                print(f"[{'OK  ' if ok else 'FAIL'}] 卸载 {name}")
                if not ok:
                    failed += 1
            else:
                print(f"[SKIP] {name} 未挂载")
            continue

        if not target.is_dir():
            print(f"[FAIL] {name}: 源目录不存在 {target}")
            failed += 1
            continue

        if is_junction(link):
            print(f"[SKIP] {name} 已挂载")
            continue
        if link.exists():
            print(f"[FAIL] {name}: 加载区已存在同名实体目录，请先手动处理: {link}")
            failed += 1
            continue

        ok = create_junction(link, target)
        print(f"[{'OK  ' if ok else 'FAIL'}] 挂载 {name} -> {target.name}")
        if not ok:
            failed += 1

    print(f"\n完成，失败 {failed} 项")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
