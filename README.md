# Skills Workspace

个人 Skill 资产的唯一真相源（source of truth）。所有 Skill 在此仓库内开发、版本化、校验、打包，通过目录联接挂载到 CodeBuddy 的加载目录。

## 目录结构

```text
skills-workspace/
├── registry.json          # 机器可读索引（工作台/CI/脚本读取）
├── README.md              # 本文件
├── .gitignore
├── templates/             # 新 Skill 模板
│   └── skill-template/
├── domains/               # 按领域分组
│   ├── product-design/
│   ├── data-analysis/
│   └── ai-workflow/
├── scripts/               # 管理脚本
│   ├── validate_all.py    # 批量校验所有 Skill
│   ├── sync.py            # 挂载/卸载 Skill 到加载区
│   └── package.py         # 按 Skill 打包为 zip
└── .github/workflows/     # CI
    └── validate.yml
```

## 常用命令

在本仓库根目录执行：

```powershell
# 校验所有 Skill（提交前必做）
python scripts/validate_all.py

# 挂载所有 Skill 到 CodeBuddy 加载区（Windows，需管理员或开发者模式）
python scripts/sync.py

# 卸载挂载
python scripts/sync.py --uninstall

# 打包指定 Skill 到 dist/
python scripts/package.py yexh-productprototypedesign-skill
```

> Windows 下若脚本报中文编码错误，先执行 `$env:PYTHONUTF8=1`。

## 新增一个 Skill

1. 复制 `templates/skill-template/` 到 `domains/<领域>/<skill-name>/`
2. 按模板填写 `SKILL.md`、`CHANGELOG.md`、`references/`、`assets/`
3. 在 `registry.json` 的 `skills` 数组中登记条目
4. 运行 `python scripts/validate_all.py` 校验
5. 运行 `python scripts/sync.py` 挂载，验证 CodeBuddy 能加载
6. git 提交并打 tag：`<skill-name>/vX.Y.Z`

## Skill 目录规范

```text
<skill-name>/
├── SKILL.md          # 必需：frontmatter(name/description) + 指令正文
├── CHANGELOG.md      # 必需：语义化版本变更记录
├── references/       # 可选：按需加载的详细文档
└── assets/           # 可选：模板、骨架等输出资源
```

- `name` 必须是小写字母、数字、连字符（`^[a-z0-9-]+$`），与目录名一致
- `description` 包含"做什么"和"何时使用"
- 版本写在 `CHANGELOG.md`，不写入 frontmatter

## 版本与发布

- 语义化版本 `MAJOR.MINOR.PATCH`
- 每个 Skill 独立 tag：`<skill-name>/vX.Y.Z`
- `dist/` 下的 zip 是构建产物，不入库
