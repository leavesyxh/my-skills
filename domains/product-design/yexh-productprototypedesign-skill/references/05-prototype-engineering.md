# 单文件 HTML 原型工程规范

用单文件 HTML（内联 CSS/JS）做原型：无需构建、双击可开、便于演示与迭代。从 `assets/prototype-skeleton.html` 起步。

## 设计 token 先定义

统一颜色/阴影变量，全原型复用，避免散落的硬编码色值：

```css
:root{
  --bg:#f4f6fb; --panel:#fff; --line:#e6eaf1; --ink:#182234; --sub:#63718a; --dim:#9aa6b8;
  --ai:#7c3aed; --ai-bg:#f3edff; --blue:#2563eb; --green:#059669;
  --amber:#d97706; --red:#dc2626;
  --shadow:0 1px 3px rgba(20,30,60,.06),0 8px 24px rgba(20,30,60,.04);
}
```

## 页面与导航

用 class 显隐控制页面，导航项用 `data-p` 关联页面 id：

```css
.page{display:none}
.page.on{display:block}
.nav.on{background:var(--ai-bg);color:var(--ai)}
```

```js
function goPage(id){
  document.querySelectorAll('.page').forEach(p=>p.classList.remove('on'));
  document.querySelectorAll('.nav').forEach(n=>n.classList.remove('on'));
  document.getElementById(id).classList.add('on');
  document.querySelector(`.nav[data-p="${id}"]`)?.classList.add('on');
  document.querySelector('.main').scrollTop=0;
}
```

## 弹窗与抽屉

统一 `.modal` 开关模式，抽屉是带过渡的变体：

```css
.modal{position:fixed;inset:0;background:rgba(15,20,40,.42);z-index:80;display:none;align-items:center;justify-content:center}
.modal.on{display:flex}
```

每个弹窗配 `openXxx()` / `closeXxx()`，打开时填充内容，关闭时只移除 `.on`。

## 数据驱动渲染

```text
数据源（const 数组对象）→ render 函数 → innerHTML 生成 DOM
```

- 所有列表、表格、KPI 都由数据生成，不写死 DOM；
- 每项数据带足够字段（证据短名、tone、checked、来源等）供渲染与联动使用；
- 渲染函数内部完成事件绑定的 HTML 注入（`onclick="fn(...)"`）。

## 图表：纯 SVG，无外部依赖

趋势图用 JS 拼 SVG 字符串，避免引入图表库：

```js
function renderTrend(series, opts){
  const W=1100,H=300,L=64,R=26,T=24,B=46;
  const px=i=>L+(W-L-R)*i/(series.length-1);
  const py=v=>T+(H-T-B)*(1-(v-lo)/(hi-lo||1));
  // 网格线 + 坐标标签 + 目标虚线 + 面积 + 折线 + 数据点(<title>悬停提示)
  svg.innerHTML = grid + area + polyline + points;
}
```

要点：数据点用 `<circle><title>日期：数值</title></circle>` 做原生悬停提示；目标/阈值线用 `stroke-dasharray`。

## 验证流程（每次改动必做）

```text
1. read_lints        → 静态检查无报错
2. 浏览器复现验证     → 用 playwright 真实点击，确认交互与数据流
3. preview_url 刷新  → 加版本号 ?v=N 绕过缓存
```

浏览器验证的价值：能发现"看起来对、实际跳转错"的问题（如点击效果评估策略却跳到了别的页面）。写临时脚本验证后要删除，不要留在项目里。

无 npm 环境时，Python playwright 是可靠替代：

```python
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(); page=b.new_page()
    page.goto("file:///.../原型.html")
    page.click('.nav[data-p="eval"]')
    # 断言 DOM 状态、class、文本、高亮行数等
    b.close()
```

## 常见坑

| 坑 | 解法 |
|---|---|
| 隐藏卡片内勾选被误统计 | 用 `offsetParent!==null` 判断真实可见 |
| 外部数据被提前消费 | 先切入口渲染默认值，再注入，再重渲染 |
| 点击跳错页面 | 浏览器实测点击链路，不靠肉眼读代码 |
| 多处数据不一致 | 单一数据源 + 统一 render |
| 预览看不到改动 | URL 加版本号 `?v=N` |
| 跳转后用户找不到对象 | 高亮 + scrollIntoView + 直接开详情弹窗 |
