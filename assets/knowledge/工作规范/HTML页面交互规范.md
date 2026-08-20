# 统一 HTML 页面交互设计规范

> 适用于**所有板块**输出的 HTML 报告页面。向 **Dashboard（仪表盘）** 方向设计，而非传统长网页。

---

## 一、页面结构顺序（强制）

每份 HTML 报告按以下顺序组织：

```
Hero → AI执行进度条 → 导航栏 → AI综合摘要 → KPI卡片 → 各模块(可折叠) → 汇总 → 右侧浮动目录 → 返回顶部
```

---

## 二、配色方案（强制 — 蓝白配色）

禁止使用深色主题。

```css
:root {
    --bg-primary: #f0f4f8;
    --bg-card: #ffffff;
    --text-primary: #1a202c;
    --text-secondary: #4a5568;
    --text-muted: #a0aec0;
    --accent-blue: #3182ce;
    --accent-green: #38a169;
    --accent-red: #e53e3e;
    --accent-yellow: #d69e2e;
    --border: #e2e8f0;
    --shadow: 0 2px 8px rgba(0,0,0,0.06);
    --radius: 10px;
    --radius-sm: 6px;
}
```

Hero 渐变：
```css
.hero { background: linear-gradient(135deg, #1a365d 0%, #2b6cb0 50%, #2c5282 100%); }
.hero h1, .hero .subtitle { color: #fff; }
```

---

## 三、核心组件规范

以下 9 个组件**每份 HTML 报告必须包含**：

### 3.0 专家署名标识（Hero 左上角，强制）

Hero 区域左上角放置出具报告的专家头像和署名声明。头像从 `avatars/` 目录以 base64 data URI 内嵌。

```html
<div class="hero">
  <div class="expert-badge">
    <div class="avatar"><img src="data:image/jpeg;base64,..." alt="{专家名}"></div>
    <div class="label">{业务描述}由报表专家<strong>{专家名}</strong>出具，最终结果由人工审核负责。</div>
  </div>
  <h1>{报告标题}</h1>
  ...
</div>
```

```css
.expert-badge {
  position: absolute; top: 16px; left: 20px; z-index: 2;
  display: flex; align-items: center; gap: 10px;
}
.expert-badge .avatar {
  width: 32px; height: 32px; border-radius: 50%;
  border: 2px solid rgba(255,255,255,0.35);
  flex-shrink: 0; overflow: hidden;
}
.expert-badge .avatar img { width: 100%; height: 100%; object-fit: cover; }
.expert-badge .label {
  font-size: 13px; color: rgba(255,255,255,0.92); font-weight: 500;
  white-space: nowrap; letter-spacing: 0.4px;
}
.expert-badge .label strong { color: #fff; font-weight: 700; }
```

**专家 → 头像 → 署名声明 对照：**

| 专家 | 头像文件 | 署名声明模板 |
|------|---------|-------------|
| 报表专家小八 | `avatars/reporting.jpg` | `{合同审查/财报分析}报告由报表专家**小八**出具，最终结果由人工审核负责。` |
| 税务专家乌萨奇 | `avatars/tax.jpg` | `纳税申报分析报告由税务专家**乌萨奇**出具，最终结果由人工审核负责。` |
| 记账专家吉伊 | `avatars/accounting.jpg` | `记账凭证由记账专家**吉伊**出具，最终结果由人工审核负责。` |

### 3.1 AI 执行进度条

Hero 下方横向步骤条，展示 AI 处理流程：

```html
<div class="progress-bar">
  <span class="step done">✓ 资料解析</span> → 
  <span class="step done">✓ {领域}识别</span> → 
  <span class="step done">✓ 数据计算</span> → 
  <span class="step done">✓ 勾稽校验</span> → 
  <span class="step done">✓ 报告生成</span>
</div>
```

步骤文字按实际业务替换（合同审查→"条款识别+风险分析"，报税→"税种识别+税额计算"）。

### 3.2 AI 综合摘要面板

6 格卡片，一屏展示核心结论：

```html
<div class="ai-summary">
  <h2>AI 综合分析结论</h2>
  <div class="summary-grid-6">
    <div class="as-item">🏢 {企业/合同方}</div>
    <div class="as-item">📄 {资料概况}</div>
    <div class="as-item">📊 {核心指标}</div>
    <div class="as-item">💰 {金额/税额}</div>
    <div class="as-item">🔴/🟡/🟢 风险等级</div>
    <div class="as-item">💡 {关键建议}</div>
  </div>
</div>
```

### 3.3 顶部导航栏

Sticky 定位，包含锚点链接 + 搜索框（可选）：

```html
<nav class="top-nav">
  <a href="#ai-summary">总览</a>
  <a href="#section-a">模块A</a>
  <a href="#section-b">模块B</a>
  <a href="#summary">汇总</a>
</nav>
```

```css
.top-nav { position: sticky; top: 0; z-index: 100; background: #fff; border-bottom: 1px solid var(--border); }
```

### 3.4 可折叠 Section

外层 section + 内层 `.inner-fold` 双层折叠：

- **默认展开**：AI 摘要、汇总
- **默认收起**：其余所有模块

```html
<section id="section-a" class="collapsible">
  <div class="section-hd" onclick="this.parentElement.classList.toggle('open')">
    <span class="status-dot green"></span> 模块A <span class="arrow">▼</span>
  </div>
  <div class="section-bd">
    <!-- 模块摘要 -->
    <div class="module-summary">关键指标 / 状态 / 数据来源 / AI结论</div>
    <!-- 详细内容 -->
    <!-- 内层折叠：明细/公式默认收起 -->
    <div class="inner-fold">
      <div class="inner-fold-hd" onclick="this.parentElement.classList.toggle('open')">详细明细 ▶</div>
      <div class="inner-fold-bd"><table>...</table></div>
    </div>
  </div>
</section>
```

### 3.5 KPI 卡片（可点击跳转）

```html
<div class="kpi-cards">
  <div class="kpi-card" onclick="document.getElementById('section-a').scrollIntoView({behavior:'smooth'})">
    <div class="kpi-label">指标名</div>
    <div class="kpi-value">XXX</div>
  </div>
</div>
```

### 3.6 模块状态标识 + 数据来源

每个 section 标题前加颜色圆点：

| 状态 | 颜色 | 示例 |
|------|------|------|
| 正常/通过 | 🟢 `#38a169` | `<span class="dot green">` |
| 关注/警告 | 🟡 `#d69e2e` | `<span class="dot yellow">` |
| 异常/错误 | 🔴 `#e53e3e` | `<span class="dot red">` |
| 不适用 | ⚪ `#a0aec0` | `<span class="dot gray">` |

模块顶部必须标注数据来源：`<span class="source-tag">✔ 发票 / ✔ 台账 / ✔ 合同</span>`

### 3.7 右侧浮动目录

桌面端固定右侧，移动端隐藏：

```html
<div class="side-toc" id="sideToc">
  <a class="toc-item active" onclick="scrollToSection('ai-summary')"><span class="toc-dot"></span>AI摘要</a>
  <a class="toc-item" onclick="scrollToSection('overview')"><span class="toc-dot"></span>总览</a>
  ...
</div>
```

```css
.side-toc { position: fixed; right: 20px; top: 50%; transform: translateY(-50%); z-index: 200; }
.toc-dot { width: 6px; height: 6px; border-radius: 50%; background: #a0aec0; display: inline-block; }
.toc-item.active .toc-dot { background: #3182ce; width: 8px; height: 8px; }
@media (max-width: 768px) { .side-toc { display: none; } }
```

### 3.8 返回顶部按钮

```html
<button class="back-top" id="backTop" onclick="window.scrollTo({top:0,behavior:'smooth'})">↑</button>
```

```javascript
window.addEventListener('scroll', function() {
  document.getElementById('backTop').classList.toggle('visible', window.scrollY > 400);
});
```

---

## 四、交互行为规范

### 4.1 滚动导航高亮（强制方案：scroll + offsetTop）

**禁止使用 IntersectionObserver**（可折叠面板展开时会同时触发多个 section，smooth scroll 过程中会跳变）。

```javascript
let isClickScrolling = false;
let clickScrollTimer = null;
const NAV_OFFSET = 150;

// 点击导航 → 手动控制 active
document.querySelectorAll('.toc-item').forEach(a => {
  a.addEventListener('click', e => {
    e.preventDefault();
    const target = document.getElementById(a.dataset.target);
    if (target) target.classList.add('open');
    document.querySelectorAll('.toc-item').forEach(i => i.classList.remove('active'));
    a.classList.add('active');
    isClickScrolling = true;
    clearTimeout(clickScrollTimer);
    target.scrollIntoView({ behavior: 'smooth', block: 'start' });
    clickScrollTimer = setTimeout(() => { isClickScrolling = false; }, 700);
  });
});

// 用户滚动 → offsetTop 判断
window.addEventListener('scroll', () => {
  if (isClickScrolling) return;
  const current = window.scrollY + NAV_OFFSET;
  document.querySelectorAll('section[id]').forEach(s => {
    if (current >= s.offsetTop && current < s.offsetTop + s.offsetHeight) {
      document.querySelectorAll('.toc-item').forEach(i => i.classList.remove('active'));
      const nav = document.querySelector(`.toc-item[data-target="${s.id}"]`);
      if (nav) nav.classList.add('active');
    }
  });
}, { passive: true });
```

所有 anchor/section 加 `scroll-margin-top: 80px` 防止 sticky nav 遮挡。

### 4.2 CSS 柱状图（按需）

报税/财报类页面需要展示税额或指标占比时使用，纯 CSS，不引入图表库：

```css
.bar-track { flex: 1; height: 20px; background: #f0f4f8; border-radius: 10px; overflow: hidden; }
.bar-fill { height: 100%; border-radius: 10px; font-size: 11px; color: #fff; padding: 0 10px; }
.bar-fill.primary { background: linear-gradient(90deg, #3182ce, #63b3ed); }
.bar-fill.secondary { background: linear-gradient(90deg, #319795, #4fd1c5); }
```

---

## 五、禁止项

- ❌ 深色背景/主题（`body` 或 `section` 背景禁止使用 `#1a202c`、`#2d3748`、`#000`）
- ❌ IntersectionObserver 做导航高亮
- ❌ 引入第三方图表库（Chart.js / ECharts 等）
- ❌ 写外部 CSS/JS 文件 — 全部内联

---

> 📅 更新日期：2026-07-12（V2 精简版，654行 → ~180行）
> 🏷 标签：#UX #Dashboard #AI报告 #交互设计 #统一规范
