# 设计规范 v0.1

> 图片水印系统 - 视觉与交互设计规范

---

## 🎨 配色方案

### 亮色模式（默认）

```css
:root {
  /* 主色调 - 科技蓝紫渐变 */
  --primary-50:  #f0f4ff;
  --primary-100: #e0e7ff;
  --primary-200: #c7d2fe;
  --primary-300: #a5b4fc;
  --primary-400: #818cf8;
  --primary-500: #667eea;  /* 主品牌色 */
  --primary-600: #4f46e5;
  --primary-700: #4338ca;
  --primary-800: #3730a3;
  --primary-900: #312e81;

  /* 成功色 */
  --success-50:  #f0fdf4;
  --success-100: #dcfce7;
  --success-500: #10b981;
  --success-600: #059669;
  --success-900: #064e3b;

  /* 警告色 */
  --warning-50:  #fffbeb;
  --warning-100: #fef3c7;
  --warning-500: #f59e0b;
  --warning-600: #d97706;
  --warning-900: #78350f;

  /* 错误色 */
  --error-50:  #fef2f2;
  --error-100: #fee2e2;
  --error-500: #ef4444;
  --error-600: #dc2626;
  --error-900: #7f1d1d;

  /* 中性色 */
  --gray-50:  #f9fafb;
  --gray-100: #f3f4f6;
  --gray-200: #e5e7eb;
  --gray-300: #d1d5db;
  --gray-400: #9ca3af;
  --gray-500: #6b7280;
  --gray-600: #4b5563;
  --gray-700: #374151;
  --gray-800: #1f2937;
  --gray-900: #111827;

  /* 语义化别名 */
  --bg-primary:   #ffffff;
  --bg-secondary: #f9fafb;
  --bg-tertiary:  #f3f4f6;
  --text-primary: #111827;
  --text-secondary: #4b5563;
  --text-muted:   #9ca3af;
  --border-color: #e5e7eb;
  --border-focus: #667eea;
  --shadow-sm: 0 1px 2px rgba(0,0,0,.05);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,.1), 0 2px 4px -1px rgba(0,0,0,.06);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,.1), 0 4px 6px -2px rgba(0,0,0,.05);
  --shadow-xl: 0 20px 25px -5px rgba(0,0,0,.1), 0 10px 10px -5px rgba(0,0,0,.04);
}
```

### 暗黑模式

```css
[data-theme="dark"] {
  --bg-primary:   #0f172a;
  --bg-secondary: #1e293b;
  --bg-tertiary:  #334155;
  --text-primary: #f1f5f9;
  --text-secondary: #cbd5e1;
  --text-muted:   #64748b;
  --border-color: #334155;
  --border-focus: #818cf8;
  --shadow-sm: 0 1px 2px rgba(0,0,0,.3);
  --shadow-md: 0 4px 6px -1px rgba(0,0,0,.4), 0 2px 4px -1px rgba(0,0,0,.3);
  --shadow-lg: 0 10px 15px -3px rgba(0,0,0,.4), 0 4px 6px -2px rgba(0,0,0,.3);
  --shadow-xl: 0 20px 25px -5px rgba(0,0,0,.4), 0 10px 10px -5px rgba(0,0,0,.2);

  /* 品牌色在暗黑模式下稍微提亮 */
  --primary-500: #818cf8;
  --primary-600: #6366f1;
}
```

---

## 📐 布局规范

### 容器与栅格

| 断点 | 最大宽度 | 列数 | Gutter | 边距 |
|------|----------|------|--------|------|
| xs (<640px) | 100% | 4 | 12px | 16px |
| sm (≥640px) | 640px | 8 | 16px | 24px |
| md (≥768px) | 768px | 12 | 20px | 24px |
| lg (≥1024px) | 1024px | 12 | 24px | 24px |
| xl (≥1280px) | 1200px | 12 | 24px | 32px |

- **容器最大宽度**：1200px
- **页面内边距**：移动端 16px，桌面端 24px
- **卡片圆角**：12px
- **按钮圆角**：8px
- **输入框圆角**：8px

### 间距系统

基于 4px 基准单位：

| 名称 | 值 | 用途 |
|------|----|------|
| space-1 | 4px | 图标与文字间距 |
| space-2 | 8px | 表单元素内部间距 |
| space-3 | 12px | 卡片内部 padding |
| space-4 | 16px | 组件间距、移动端页面边距 |
| space-5 | 20px | 卡片间距 |
| space-6 | 24px | 桌面端页面边距、区块间距 |
| space-8 | 32px | 大区块间距 |
| space-10 | 40px | 页面级大间距 |
| space-12 | 48px | Hero 区块间距 |

---

## 🎭 动效规范

### 缓动函数

| 名称 | cubic-bezier | 适用场景 |
|------|--------------|----------|
| ease-out | `cubic-bezier(0.25, 1, 0.5, 1)` | 进入动画、展开、滑入 |
| ease-in | `cubic-bezier(0.5, 0, 1, 0)` | 退出动画、收起 |
| ease-out-quick | `cubic-bezier(0.25, 1, 0.5, 1)` | 快速响应（按钮、Toast） |
| spring | `cubic-bezier(0.34, 1.56, 0.64, 1)` | 弹性效果（模态框、弹窗） |

### 动效时长表

| 场景 | 时长 | 缓动 | 说明 |
|------|------|------|------|
| 页面切换/路由转场 | 200ms | ease-out | 淡入 + 上滑 8px |
| 模态框/抽屉展开 | 200ms | spring | 背景淡入 + 缩放 0.95→1 |
| Toast 提示弹出 | 150ms | spring | 弹性入场，右下角滑入 |
| 按钮 hover/active | 100ms | ease-out-quick | 上浮 2px + 阴影变化 |
| 输入框 focus | 150ms | ease-out-quick | 边框颜色过渡 + 阴影展开 |
| 下拉菜单展开 | 150ms | ease-out | 淡入 + 下滑 4px |
| 进度条更新 | 300ms | linear | 平滑过渡 |
| 加载骨架屏闪烁 | 1.5s | ease-in-out | 无限循环 |
| 标签页切换 | 150ms | ease-out | 淡入 + 水平滑动 4px |

### 减少动效偏好

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}
```

---

## 🧩 组件库规范

### 按钮

| 变体 | 用途 | 样式 |
|------|------|------|
| Primary | 主要操作 | `bg-primary-500 text-white hover:bg-primary-600` |
| Secondary | 次要操作 | `bg-gray-100 text-gray-900 hover:bg-gray-200 dark:bg-gray-700 dark:text-gray-100` |
| Outline | 辅助操作 | `border border-gray-300 text-gray-700 hover:bg-gray-50` |
| Ghost | 低优先级 | `text-gray-600 hover:bg-gray-100` |
| Danger | 破坏性操作 | `bg-red-500 text-white hover:bg-red-600` |

**尺寸**：

| 尺寸 | padding | 字号 | 用途 |
|------|---------|------|------|
| sm | 6px 12px | 13px | 紧凑空间、表格行操作 |
| md | 10px 20px | 14px | 默认 |
| lg | 14px 28px | 15px | 主要 CTA、Hero 区域 |

**状态**：

- `:hover` - 背景色加深、上浮 1px、阴影加深
- `:active` - 缩放 0.98、背景色再加深
- `:focus-visible` - `outline: 2px solid var(--border-focus); outline-offset: 2px`
- `:disabled` - `opacity: 0.5; cursor: not-allowed; transform: none`

### 输入框

```css
.input-base {
  width: 100%;
  padding: 10px 14px;
  font-size: 14px;
  line-height: 1.5;
  color: var(--text-primary);
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  transition: border-color 150ms ease-out-quick, box-shadow 150ms ease-out-quick;
}

.input-base:hover { border-color: var(--gray-400); }
.input-base:focus {
  outline: none;
  border-color: var(--border-focus);
  box-shadow: 0 0 0 3px color-mix(in srgb, var(--primary-500) 20%, transparent);
}
.input-base::placeholder { color: var(--text-muted); }
.input-base:disabled { background: var(--bg-tertiary); cursor: not-allowed; }
```

**尺寸**：sm (32px), md (40px), lg (48px)

### 选择器/下拉菜单

- 触发器：同输入框样式，右侧加 ChevronDown 图标
- 面板：`shadow-lg`，`border-radius: 8px`，`max-height: 240px`，滚动平滑
- 选项：`padding: 10px 14px`，hover `bg-gray-100`，选中 `bg-primary-50 text-primary-600`
- 分组标签：`px-3 py-1.5 text-xs font-medium text-gray-500 uppercase`

### 滑块

- 轨道：`h-2 bg-gray-200 dark:bg-gray-700 rounded-full`
- 滑块：`w-5 h-5 bg-primary-500 rounded-full shadow-md border-2 border-white`
- 进度填充：`bg-primary-500` 从左侧填充到滑块中心
- 禁用：`opacity-50 cursor-not-allowed`

### 进度条

- 容器：`h-2 bg-gray-200 dark:bg-gray-700 rounded-full overflow-hidden`
- 填充：`h-full bg-primary-500 rounded-full transition-all duration-300 ease-linear`
- 条纹动画：`bg-gradient-to-r with animation`

### Toast 提示

| 类型 | 图标 | 背景色 | 用途 |
|------|------|--------|------|
| Success | CheckCircle | `bg-green-500` | 操作成功 |
| Error | XCircle | `bg-red-500` | 操作失败 |
| Warning | AlertTriangle | `bg-amber-500` | 警告提示 |
| Info | Info | `bg-blue-500` | 信息提示 |

**动画**：从右侧滑入 + 淡入 (spring, 150ms)，3s 后自动滑出淡出

### 模态框

- 遮罩：`bg-black/50 backdrop-blur-sm`，淡入 150ms
- 容器：`bg-white dark:bg-gray-900 rounded-xl shadow-xl max-w-lg w-full mx-4`
- 头部：`px-6 py-4 border-b`，标题 `text-lg font-semibold`
- 主体：`px-6 py-4`，内容区
- 底部：`px-6 py-4 border-t flex justify-end gap-3`，按钮组

### 卡片

```css
.card {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 20px;
  transition: box-shadow 200ms ease-out, transform 200ms ease-out;
}
.card:hover {
  box-shadow: var(--shadow-lg);
  transform: translateY(-2px);
}
```

### 表格

- 表头：`bg-gray-50 dark:bg-gray-800`，`text-left text-xs font-medium text-gray-500 uppercase tracking-wider`
- 行：`border-b border-gray-100 dark:border-gray-800`，hover `bg-gray-50 dark:bg-gray-800/50`
- 单元格：`px-4 py-3 text-sm text-gray-900 dark:text-gray-100`

---

## 🎯 交互状态规范

### 焦点可见性

```css
:focus-visible {
  outline: 2px solid var(--border-focus);
  outline-offset: 2px;
}
```

### 加载状态

- **按钮加载**：禁用按钮，显示内联 Spinner (16px)，文字改为"处理中..."
- **页面加载**：Skeleton 骨架屏，脉冲动画 1.5s 循环
- **列表加载**：每行显示 3-4 个骨架卡片

### 空状态

- 插画 + 标题 + 描述 + 主要操作按钮
- 居中布局，`py-16 px-6`

### 错误提示

- 行内错误：`text-red-500 text-sm mt-1.5`，配合 Input `border-red-500`
- 全局错误：Toast + 可选的页面级 Banner

---

## ♿ 无障碍规范

| 规范 | 要求 |
|------|------|
| 颜色对比度 | 正文 4.5:1，大文本/图形 3:1 |
| 键盘导航 | 所有交互元素可 Tab 访问，焦点可见 |
| 语义化 HTML | 正确使用 heading、landmark、button、label |
| ARIA | 必要时补充 `aria-label`、`aria-describedby`、`aria-live` |
| 减少动效 | 支持 `prefers-reduced-motion` |
| 语言声明 | `<html lang="zh-CN">` |

---

## 📱 响应式断点策略

```css
/* Tailwind 风格断点 */
@media (min-width: 640px)  { /* sm */ }
@media (min-width: 768px)  { /* md */ }
@media (min-width: 1024px) { /* lg */ }
@media (min-width: 1280px) { /* xl */ }
@media (min-width: 1536px) { /* 2xl */ }
```

### 组件响应式行为

| 组件 | 移动端 (<640px) | 平板 (≥768px) | 桌面 (≥1024px) |
|------|-----------------|---------------|----------------|
| 导航 | 抽屉菜单 | 顶部栏 | 顶部栏 |
| 表单布局 | 单列堆叠 | 双列网格 | 多列网格 |
| 卡片网格 | 1 列 | 2 列 | 3-4 列 |
| 模态框 | 全屏抽屉 | 居中弹窗 | 居中弹窗 |
| 表格 | 横向滚动 + 固定首列 | 正常 | 正常 |

---

## 🌈 品牌与插图

### Logo 使用

- 最小宽度：32px
- 安全边距：Logo 高度的 0.5 倍
- 禁用：拉伸、变色、添加描边、旋转

### 图标规范

- 线性图标：2px 描边，24×24px 基准
- 填充图标：20×20px 基准
- 颜色继承：`currentColor`，随文字颜色变化

---

## 📦 实现技术栈

| 层级 | 技术选择 | 版本/说明 |
|------|----------|-----------|
| CSS 框架 | Tailwind CSS | 3.4+ (CDN 或构建时) |
| 交互库 | Alpine.js | 3.13+ (轻量、无虚拟 DOM) |
| 图标 | Lucide / Heroicons | 24px 基准 |
| 字体 | Noto Sans SC + Inter | 中英文混排最佳 |
| 代码高亮 | Prism.js / highlight.js | Monokai 暗色主题 |
| 图表 | Chart.js (如需要) | 按需引入 |

---

## 📋 交付清单

| 文件 | 位置 | 状态 |
|------|------|------|
| `docs/DESIGN.md` | 本文档 | ✅ |
| `tailwind.config.js` | 项目根目录 | ⏳ |
| `static/css/design-tokens.css` | 设计令牌 CSS 变量 | ⏳ |
| `templates/partials/` | 可复用组件模板 | ⏳ |
| `static/js/components/` | Alpine.js 组件 | ⏳ |

---

## 🔄 更新日志

| 版本 | 日期 | 变更 |
|------|------|------|
| v0.1 | 2027-01-01 | 初版发布，定义配色、布局、动效、组件、无障碍规范 |

---

> **维护提示**：设计规范是活文档，随项目迭代持续更新。重大变更需在 CHANGELOG.md 记录，并同步更新相关组件实现。