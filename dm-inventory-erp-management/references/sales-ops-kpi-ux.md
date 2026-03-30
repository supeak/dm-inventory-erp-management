# Sales Ops, KPI, Automation & UX Enhancements

## Sales Role Enhancements

### Sales Task Assignment (销售任务分配)

Allow managers to assign sales targets and tasks to individual salespeople.

1. **Task creation form**:
   - Assignee (salesperson name)
   - Task type: Product push (推品), Customer follow-up (客户跟进), Channel development (渠道开发),
     Promotion execution (促销执行), Collection (回款催收)
   - Target: specific product, customer, or revenue goal
   - Deadline, priority, notes
2. **Task board**: Kanban-style view with columns: To Do → In Progress → Done
   - Filter by salesperson, date range, task type
   - Overdue tasks highlighted in red
3. **Progress tracking**: Sales rep updates task status and adds notes
4. **Manager overview**: See all team tasks, completion rate, overdue count

### Quick Product Recommendations (快速推荐产品)

AI-powered product suggestions for sales conversations.

1. **For a specific customer**: Input customer name → system analyzes their purchase history →
   recommends products they haven't tried but similar customers buy
   - "This customer buys 格兰多纳12 regularly. Customers who buy 格兰多纳12 also frequently
     buy 格兰多纳15 and 泰斯卡风暴. Recommend these as upsell."
2. **For a channel**: Select channel → show top trending products in that channel that the
   salesperson's accounts haven't ordered yet
3. **Seasonal picks**: Based on current month and upcoming events, suggest products to push
4. **Margin optimizer**: Suggest high-margin alternatives to commonly-ordered low-margin products
   - "Customer usually orders 白占边 (margin 8%). Suggest 帝王12 (similar price, margin 22%)"

---

## KPI Goal-Setting & Progress Tracking

### KPI Framework

Available KPIs (selectable per role):

**Sales KPIs**:
- Monthly revenue target (月度营收目标)
- Monthly profit target (月度利润目标)
- Number of new customers acquired (新客户数)
- Customer retention rate (客户留存率)
- Average order value target (客单价目标)
- Product-specific sales targets (单品销售目标)

**Procurement KPIs**:
- Cost savings vs. benchmark (采购节省金额)
- Supplier on-time delivery rate (供应商准时率)
- PO processing time (采购周期)
- Price comparison savings achieved (比价节省金额)

**Customer Service KPIs**:
- Average resolution time (平均解决时间)
- SLA compliance rate (SLA达标率)
- Customer satisfaction score (客户满意度)
- First-contact resolution rate (一次解决率)
- Return rate (退货率)

**Boss/Company KPIs**:
- Total monthly/quarterly/annual revenue
- Gross margin target
- YoY growth rate
- Inventory turnover rate
- Accounts receivable days

### KPI Dashboard Elements

1. **Goal setter**: Form to set KPI targets per person/team/company for a time period
2. **Progress gauges**: Circular progress indicators showing % to goal
   - Green: ≥80% of target, Yellow: 50-80%, Red: <50%
3. **Trend sparklines**: Mini line chart showing daily progress toward monthly goal
4. **Leaderboard**: Rank salespeople by KPI achievement
5. **Alerts**: Notify when someone falls behind pace (e.g., "Day 20 of month, only at 40% of target")

---

## Automated Reports (Email-Style Summaries)

Generate formatted report summaries that can be copied/pasted into email or WeChat.

### Daily Summary (日报)
```
📊 DM 日报 — [日期]
━━━━━━━━━━━━━━━━━━
💰 今日营收: ¥XX,XXX (昨日: ¥XX,XXX, 环比: +X.X%)
📦 今日订单: XX单
🔥 今日热销: [产品1] x[数量], [产品2] x[数量]
⚠️ 库存预警: [X]款产品低于安全库存
📈 本月累计: ¥XX,XXX / ¥XX,XXX目标 (XX%)
```

### Weekly Summary (周报)
```
📊 DM 周报 — [日期范围]
━━━━━━━━━━━━━━━━━━
💰 本周营收: ¥XXX,XXX (上周: ¥XXX,XXX, 环比: +X.X%)
📦 本周订单: XXX单 | 客单价: ¥XXX
🏆 渠道排名: 1.[渠道] ¥XXX,XXX  2.[渠道] ¥XXX,XXX
🔥 本周TOP5: [产品列表]
📉 下滑产品: [需关注的产品]
⚠️ 库存预警: [X]款需补货
👤 业务员排名: 1.[姓名] ¥XXX,XXX  2.[姓名] ¥XXX,XXX
📈 月度进度: ¥XXX,XXX / ¥XXX,XXX目标 (XX%)
```

### Monthly Summary (月报)
Full summary with YoY comparison, channel analysis, margin analysis, top/bottom products,
customer metrics, and recommendations. Same content as the Monthly Report (Capability 7)
but formatted as plain text for email/WeChat sharing.

### Implementation
- Generate the summary text in the dashboard with a "Copy to Clipboard" button
- Include both Chinese and English versions
- Use emoji for visual scanning in chat platforms (WeChat, DingDing, etc.)
- Keep daily reports under 10 lines, weekly under 20, monthly under 50

---

## UX Enhancements

### Dark/Light Theme Toggle

```javascript
// Theme variables
const themes = {
  dark: {
    '--bg': '#0b0e14', '--sf': '#151921', '--sf2': '#1c2130',
    '--bd': '#262d3d', '--tx': '#e2e5ea', '--tx2': '#7d8698',
    '--ac': '#5b8def'
  },
  light: {
    '--bg': '#f5f7fa', '--sf': '#ffffff', '--sf2': '#f0f2f5',
    '--bd': '#e2e5ea', '--tx': '#1a1d27', '--tx2': '#6b7280',
    '--ac': '#3b72d9'
  }
};

function setTheme(name) {
  const t = themes[name];
  for (const [k, v] of Object.entries(t)) {
    document.documentElement.style.setProperty(k, v);
  }
  // Update Chart.js colors
  Chart.defaults.color = t['--tx2'];
  Chart.defaults.borderColor = t['--bd'];
  // Re-render charts
  Object.values(charts).forEach(c => c.update());
}
```

### Color Themes

Offer 4 preset color schemes beyond dark/light:
1. **Midnight** (default dark): Deep navy/charcoal with blue accents
2. **Light Professional**: Clean white with navy accents
3. **Whisky Warm**: Dark amber/brown tones (brand-appropriate for whisky business)
4. **Modern Minimal**: Light gray with teal accents

### Better Mobile Layout

1. **Responsive breakpoints**:
   - Desktop: ≥1024px — full grid layout
   - Tablet: 768-1023px — 2-column grids collapse where needed
   - Mobile: <768px — single column, stacked cards
2. **Mobile-specific adjustments**:
   - Tab bar becomes horizontally scrollable pill selector
   - Cards stack vertically, reduce padding
   - Tables become horizontally scrollable with sticky first column
   - Charts resize to full width with reduced height
   - Login screen: role buttons stack 2×2 at full width
3. **Touch-friendly**: Increase tap targets to 44px minimum, add swipe for tab switching

### Dashboard Customization (Drag & Rearrange)

Allow users to customize their dashboard layout per role.

1. **Edit mode**: Toggle button to enter/exit customization mode
2. **Draggable widgets**: Each chart/card/table is a draggable widget
   - Use HTML5 drag-and-drop API or CSS Grid with `order` property
3. **Show/hide widgets**: Toggle visibility of individual widgets
4. **Layout persistence**: Save layout to browser localStorage per role+user
   (Note: localStorage resets between sessions in Claude.ai artifacts — this is
   for standalone deployment usage)
5. **Reset to default**: One-click restore original layout

### Print-Friendly Mode

1. **Print stylesheet** via `@media print`:
   - White background, black text
   - Hide navigation, tabs, interactive controls
   - Show all tabs/sections sequentially
   - Page breaks between major sections
   - Charts render at reduced size for paper
   - Tables paginate properly
2. **Print button** in header: triggers `window.print()`
3. **PDF export note**: Users can "Print to PDF" from browser for a permanent copy
