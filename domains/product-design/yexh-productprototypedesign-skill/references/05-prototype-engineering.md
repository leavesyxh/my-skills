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

### 给更多卡片加同类图表：先诊断，再扩展选择器

当业务说"某个模块没有趋势图"时，**先判断是没做、做了没渲染、还是缓存旧版**，不要直接重写：

```text
1. 搜同类功能是否已有函数（如 drawSpark）与 CSS
2. 用浏览器确认目标卡片 DOM 里是否已有 svg 容器
   - 已有 → 是缓存或显示问题，刷新破缓存即可
   - 没有但函数/CSS 都在 → 扩展选择器让它覆盖新卡片
3. 复用同一函数，只加选择器 + 数据属性，不复制一份逻辑
```

扩展示例——把顶部 KPI 的趋势图复用到模块指标卡：

```js
// 选择器从单一容器扩到两类容器
document.querySelectorAll('#kpiCards .kpi, .modblock .mstat').forEach(card=>{
  const raw=card.dataset.spark; if(!raw)return;
  // ...同一套 resample + SVG 生成逻辑...
});
```

- 数据用属性驱动：每张卡加 `data-spark="..."`（序列）与 `data-tone="red|green|amber"`（颜色）；
- 颜色跟随指标语义：净流出/恶化走红、增长走绿、中性预警走橙，负数序列同样能正确归一化；
- 新容器样式复用同款 `.sparkwrap/.spark-cap/.spark`，只调尺寸，保证视觉一致。

## 复杂筛选器的工程模式

带搜索、分组、级联的筛选器是 B 端原型的高频件，按以下模式做才不会反复返工。

### 原生 select → 自定义搜索下拉

需要搜索时，把 `<select>` 换成"按钮 + 弹层"结构：

```html
<div class="gameres" id="chanWrap">
  <button class="stsel" id="chanBtn" onclick="toggleChan(event)">
    <span id="chanBtnLb">全部渠道</span><span class="caret">▾</span>
  </button>
  <div class="gamepop" id="chanPop">
    <div class="gsearch"><input id="chanSearch" placeholder="搜索渠道 / siteid" oninput="renderChanList(this.value)"></div>
    <div class="glist" id="chanList"></div>
  </div>
</div>
```

- 打开时清空搜索框、聚焦输入框；`render*List(filter)` 按关键词过滤；
- **搜索时不强制显示"全部"项**——否则用户点搜索结果第一项会误选全选，应让"全部"只在无搜索词时出现；
- 点击外部关闭：用**各自容器的 id** 判断（`composedPath().some(n=>n.id==='chanWrap')`），不要用公共 class——两个下拉共用 class 会互相干扰关闭；
- 每项数据带可读后缀（如 `siteid 10003 · 微信`），中文名或 id 都能搜到。

### 分组标题可点击 + 不展开的单选项

级联下拉常有两种特殊项，用标记区分：

```js
const GROUPS=[
  {label:'全部(APP+H5)', solo:true, items:[['全部(APP+H5)','all|all']]},        // 点它直接选中，不展开
  {label:'APP全部', pick:{val:'grp|APP',prod:'all',term:'APP'}, items:[...]},  // 标题可点，选中整组
];
```

- `solo` 项：渲染成单个可点击项（加粗 + 分隔线），点击直接选中全部，不再展开子项；
- 可点击分组标题：`pick` 带 `grp|` 前缀的值，点击选中整组；下游解析时识别前缀取 `prod/term`：
  ```js
  if(curGame.indexOf('grp|')===0){const pk=GROUP_PICK[curGame];prod=pk.prod;term=pk.term;grpLabel=pk.label;}
  else{[prod,term]=curGame.split('|');}
  ```
- 分组标题要有 hover 高亮与 `title` 提示；选中态要反映到标题上。

### 状态读写点必须同步（最容易漏）

改造一个筛选器的值域后，**所有读写该值的地方都要改**，否则收藏视图恢复、重置、结果定位会错乱。逐一排查：

| 读写点 | 函数 | 说明 |
|---|---|---|
| 采集 | `captureState()` | 保存当前值 + 显示文案 `chanLb` |
| 恢复 | `applyView(id)` | 还原值 + 回填按钮文案 |
| 重置 | `resetAll()` | 回到默认值 + 默认文案 |
| 结果计算 | `renderResult()` | 解析值、生成定位文案与基数 |
| 初始化 | 文件末尾 | 首次渲染列表 |

每项改造后用全局搜索（如 `chanSel`）确认旧引用清零。忘记同步的典型症状：保存视图后再加载，界面显示旧文案但数据不对。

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
| 内嵌 iframe 子页改动不生效 | 同步递增父页 iframe 的 `src="子页.html?v=N"`，只改子页版本号无效 |
| 搜索下拉点第一项误选"全部" | 搜索词非空时不渲染"全部"项 |
| 两个下拉互相干扰关闭 | 外部点击用各自容器 id 判断，不用公共 class |
| 改了筛选值域后视图恢复错乱 | 同步 captureState/applyView/resetAll/renderResult/初始化 五处读写点 |
| 跳转后用户找不到对象 | 高亮 + scrollIntoView + 直接开详情弹窗 |
