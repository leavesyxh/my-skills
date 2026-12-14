# 入口裁剪、状态联动与跨模块流转

## 入口裁剪（Entry Clipping）

当一个工具服务多种对象时，最忌讳"一个通用大查询框 + 一屏平铺所有结果"。正确做法是按入口定义输出。

### 定义入口的三要素

对每个入口明确：

```text
入口名 = 输入对象 + 专属输出模块 + 查询上下文
```

示例（研判台）：

| 入口 | 输入对象 | 专属输出 | 公共输出 |
|---|---|---|---|
| 工单带入 | 工单 ID | 工单情况（压进摘要顶部） | 智能研判摘要 + 场景用户群 |
| 用户 UID | 脱敏 UID | 用户画像明细 + 团伙关联 | 同上 |
| 场地 mp_id | 场地 ID | 用户画像分布 + AI 水平分析 | 同上 |

### 语义有效性检查

不是所有模块对所有入口都有意义。对每个模块问："它的计算口径是否依赖这个入口的对象类型？

- AI 水平分析依赖"场地 TOP 用户对局比对"口径 → 只在场地入口显示；
- 团伙关联依赖"单账号关联关系" → 只在 UID 入口显示。

错误做法：所有入口平铺全部模块，用户要在无关信息里找自己要的。

### 声明式布局控制

用一个函数集中控制显示/隐藏，避免散落的 DOM 操作：

```js
let queryMode='ticket'; // ticket | uid | track

function setQueryMode(m){
  queryMode=m;
  updateModeButtons(m);          // 高亮当前入口按钮
  document.getElementById('qInput').value=PLACEHOLDER[m];
  runQuery();                    // 切换入口即重查
}

function applyModeLayout(){
  const m=queryMode;
  show('ticketCard', false);                  // 工单情况压进摘要
  show('ticketInline', m==='ticket');
  show('profileCard', m==='uid');
  show('gangCard', m==='uid');
  show('aiCard', m==='track');                // 只在场地入口
  show('trackCard', m==='track');
  show('summaryCard', true);                  // 公共模块常驻
  grid.style.gridTemplateColumns = '1fr';     // 单列，布局一致
}
```

## 状态联动（Linkage）

联动的目标是：用户的每个操作都产生真实、可观察的结果。

### 四类必做联动

1. **勾选 → 依据**：表格勾选项带证据短名（`data-ev`），勾选后汇总进研判摘要。
2. **筛选 → 行集**：筛选器按 tag/risk/keyword 真实过滤数据行，且只作用于当前可见数据。
3. **入口 → 人群**：场景用户群随查询入口/对象切换（工单=涉及号，UID=本人+关联号，场地=TOP 风险用户）。
4. **选择 → 下一模块**：勾选人群 → 批量送入处置中心，并标注来源。

### 可见性判断的坑

统计勾选时，隐藏卡片内的勾选不应计入。用 `offsetParent` 判断真实可见，而不是只看 `style.display`：

```js
const picked=[...document.querySelectorAll('#invest .qev:checked')]
  .filter(c=>c.offsetParent!==null)   // 真实渲染可见
  .map(c=>c.dataset.ev);
```

### 数据驱动渲染

所有列表用数组对象 + `render*()` 函数生成，不写一个死 DOM：

```js
const UG_DB={ ticket:[...], uid:[...], track:[...] };

function renderUG(inp){
  const rows=UG_DB[queryMode];
  document.getElementById('ugRows').innerHTML=rows.map(r=>`<tr>...</tr>`).join('');
  updateUgCount();
}
```

## 跨模块流转（Handoff）

模块之间的数据交接，要"来源透传 + 一次性消费"。

### 来源透传

每一跳都带上来源标识，让下游知道对象从哪来、为什么来：

```text
工单 → 研判台：工单号 + 规则名 + 命中条件 + 命中人数
研判台 → 处置中心：来自研判台 · 工单/UID/场地 · N 人
处置 → 评估：策略名 + 处置动作 + 效果数据
```

### 一次性消费上下文

外部注入的数据（如场景包工单送入的人群包）应消费一次后清空，避免污染下一次普通查询：

```js
let EXTERNAL_UG=null;

function renderUG(){
  const rows = EXTERNAL_UG ? EXTERNAL_UG.rows : UG_DB[queryMode];
  // ...渲染...
  EXTERNAL_UG=null;   // 消费后清空
}

function sendCrowdToInvest(){
  closeDrawer();
  setQueryMode('ticket');    // 先切入口（内部 runQuery 用默认数据）
  EXTERNAL_UG={...};         // 再注入外部人群包
  runQuery();                // 最后重渲染消费它
}
```

注意顺序：先切入口（会触发一次默认渲染），再注入，再重渲染。顺序错了会导致外部数据被提前消费。

### 跳转后定位

从 A 页面跳到 B 页面看某个对象时，不要只跳过去让用户自己找。要定位并高亮：

```js
function viewPolicyEval(){
  closePolicy();
  if(!evalPage.classList.contains('on'))goPage('eval');
  highlightRow(curPolicyName);  // 高亮 + scrollIntoView
  openTrend(curPolicyName);     // 直接弹出该对象的详情
}
```

## 单一数据源

一处数据、多处展示时，必须共用一份数据源和渲染函数，否则两处会不一致。实战中"处置中心策略清单"和"效果评估策略效果表"共用 `POLICIES` 数组与 `renderPolicies()`，避免各写一份导致数据对不上。
