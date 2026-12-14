---
name: yexh-skill-lifecycle-skill
description: "一套用于创建、更新、发布 CodeBuddy skill 的固定流程规范。当用户要求新加一个 skill、创建 skill、更新/修改/修复已有 skill、发布 skill、把 skill 同步到 GitHub 或挂载到 CodeBuddy 时，必须加载本 skill。本 skill 固化了从建目录、写 CHANGELOG、登记 registry、校验、挂载 junction 到 git 提交打 tag 推送的完整步骤。"
---

# Skill 生命周期管理（yexh · Skill Lifecycle）

## Overview

把 skill 的创建与发布固化为一条确定性流水线，避免每次凭记忆操作出错。唯一真相源是 `D:\skills-workspace`（远程 `my-skills.git`）；CodeBuddy 加载目录 `~/.codebuddy/skills/` 只放 junction 挂载，不放实体文件。

## 何时必须加载

- 新加 / 创建 skill
- 更新 / 修改 / 修复已有 skill
- 发布 skill、同步到 GitHub、挂载到 CodeBuddy
- 盘点 skill 仓库时（可选）

## 核心原则

1. **唯一真相源**：所有 skill 在 `D:\skills-workspace` 内开发、版本化、校验、打包；绝不在 `~/.codebuddy/skills/` 直接编辑实体文件。
2. **加载区只放 junction**：通过 `sync.py` 建目录联接，对应用透明。
3. **每个 skill 独立版本**：`CHANGELOG.md` 记语义化版本，git tag 名 `<skill-name>/vX.Y.Z`。
4. **不 force push**：除非用户明确要求。

## 完整流程

按顺序执行，不要跳步。

### Step 1：确定领域与目录

- 领域从现有 `domains/` 中选：product-design / data-analysis / ai-workflow；没有合适的再新建领域目录。
- 目录名 = skill 的 `name`，必须是小写字母、数字、连字符（`^[a-z0-9-]+$`）。
- 目标路径：`D:\skills-workspace\domains\<领域>\<skill-name>\`

### Step 2：写 SKILL.md 与 CHANGELOG.md

- 参照 `D:\skills-workspace\templates\skill-template\` 的结构。
- `SKILL.md`：YAML frontmatter（name、description）+ 指令正文。description 必须包含“做什么”和“何时使用”。
- `CHANGELOG.md`：语义化版本 `MAJOR.MINOR.PATCH`，初始 `1.0.0`，日期用当天。
- 按需建 `references/`（详细文档）和 `assets/`（模板、资源）。

### Step 3：登记 registry.json

在 `skills` 数组追加一条，字段如下，并把顶层 `updated` 改为当天日期：

```json
{
  "name": "<skill-name>",
  "version": "1.0.0",
  "description": "一句话说明",
  "domain": "<领域>",
  "path": "domains/<领域>/<skill-name>",
  "entry": "SKILL.md",
  "tags": ["标签1", "标签2"],
  "created": "YYYY-MM-DD",
  "updated": "YYYY-MM-DD"
}
```

### Step 4：校验

在仓库根目录执行：

```powershell
$env:PYTHONUTF8=1
python scripts/validate_all.py
```

必须全部 `[OK]` 才继续。校验项：目录与 SKILL.md 存在、name 合法且与目录名和 registry 一致、description 无尖括号、CHANGELOG.md 存在。

### Step 5：挂载到 CodeBuddy

```powershell
$env:PYTHONUTF8=1
python scripts/sync.py
```

- 若加载区 `~/.codebuddy/skills/<name>` 是实体目录，先删除再 sync；若已是 junction，跳过即可。
- 验证：`~/.codebuddy/skills` 下该目录 `Attributes` 含 `ReparsePoint`，且 `<name>\SKILL.md` 可读。

### Step 6：提交、打 tag、推送

```powershell
git add domains/<领域>/<skill-name> registry.json
git status --short          # 确认没有混入无关文件
git commit -m "feat: add <skill-name> vX.Y.Z"
git tag "<skill-name>/vX.Y.Z"
git push origin master
git push origin "<skill-name>/vX.Y.Z"
```

推送后用 `git ls-remote --tags origin "<skill-name>/*"` 确认远程 tag 存在。

## 更新已有 skill 的版本规则

- 修 bug / 改文档 → PATCH +1（1.0.0 → 1.0.1）
- 加功能 → MINOR +1（1.0.0 → 1.1.0）
- 破坏性改动 → MAJOR +1
- 同步更新 `CHANGELOG.md`、`registry.json` 的 `version` 与 `updated`，重新校验，再 commit / push / 打新 tag。

## 已知问题（不必修）

- `sync.py` 用 `stat()` 判断 junction，会把**已存在**的 junction 误判为实体目录并报 `[FAIL]`；这是脚本自身缺陷，新 skill 挂载本身会 `[OK]`，不影响使用。
- Windows 默认 GBK 编码读不了中文 SKILL.md，所有 python 脚本前先设 `$env:PYTHONUTF8=1`。

## 资源

- `D:\skills-workspace\templates\skill-template\`：新 skill 骨架
- `D:\skills-workspace\scripts\validate_all.py`：批量校验
- `D:\skills-workspace\scripts\sync.py`：挂载 / 卸载（`--uninstall`）
- `D:\skills-workspace\scripts\package.py`：按 skill 打包为 zip
