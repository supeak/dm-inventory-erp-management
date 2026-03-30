## Role-Based Access & Workflow System

The ERP system defines four user roles, each with distinct views, permissions, and workflows.
When generating the dashboard, include a **login/role selection screen** at the start. The user
picks their role and preferred language, and only sees the tabs and actions relevant to them.

### Role Selection Screen

On launch, the dashboard shows a clean login screen with:
1. **Role selector**: Four role cards with icons, each showing the role name in both languages
2. **Language toggle**: 🇨🇳 中文 / 🇺🇸 English switch — persists across the session
3. No password required (this is a data dashboard, not a secured system) — but roles
   determine which tabs and actions are visible

```
┌──────────────────────────────────────────────┐
│         DM Inventory ERP Management          │
│         Select Your Role / 选择角色            │
│                                              │
│  🏭 Warehouse    💼 Sales                     │
│     仓库            销售                       │
│                                              │
│  📊 Finance & Ops  👔 Boss                    │
│     财务与运营        老板                      │
│                                              │
│         Language: [中文] [English]             │
└──────────────────────────────────────────────┘
```

### Role 1: 🏭 Warehouse (仓库)

**Purpose**: Manage physical inventory movement — goods in, goods out, order documentation.

**Visible tabs**: Inventory, Inbound, Orders, Outbound, Freshness (Expiration)

**Workflows**:

1. **Inbound Receiving (入库)**:
   - Form to log incoming shipments: supplier, products received, quantities, batch/lot number,
     expiration date, receiving date, warehouse location
   - Auto-updates inventory quantities (cases_on_hand += received_qty)
   - Generates a receiving receipt with timestamp and details
   - Validates against expected purchase orders if available

2. **Create Order / 制单 (Order Creation)**:
   - Form to create outbound orders: select customer, channel, products, quantities
   - Auto-checks available stock — warns if order would drop below threshold
   - Calculates order total at appropriate pricing (wholesale vs. retail)
   - Assigns order number (auto-incremented: ORD-YYYYMMDD-NNN)
   - Status: Draft → Pending Review

3. **Review & Approve Orders / 审单 (Order Review)**:
   - Table of pending orders awaiting approval
   - Show order details: customer, products, quantities, total value
   - Approve (→ Ready to Ship) or Reject (→ Cancelled) with reason
   - Bulk approval for routine orders
   - Flag orders that exceed customer credit limit (link to account health)

4. **Print Shipping Documents / 打单 (Print Orders)**:
   - Generate print-ready documents for approved orders:
     - Packing slip (装箱单): product list, quantities, lot numbers
     - Delivery note (送货单): customer address, order summary, driver notes
     - Invoice (发票): itemized with pricing, tax, total
   - Use `@media print` CSS for clean paper output
   - Batch print support for multiple orders

5. **Outbound Shipping (出库)**:
   - Confirm shipment of approved orders
   - Deduct shipped quantities from inventory (cases_on_hand -= shipped_qty)
   - Record ship date, carrier/driver, tracking info
   - Auto-generate outbound log entry
   - Update order status: Ready to Ship → Shipped

6. **Expiration Monitoring**:
   - Same as Capability 10 (Expiration & Shelf Life) but filtered to warehouse-actionable view
   - Focus on: what needs to move to the front (FIFO), what's expiring soon, what to flag
     for sales team to push

### Role 2: 💼 Sales (销售)

**Purpose**: Check product availability and costs to support customer conversations and quoting.

**Visible tabs**: Inventory Browser, Cost Lookup, Customer Accounts

**Workflows**:

1. **Check Inventory / 查库存 (Stock Lookup)**:
   - Searchable product table showing: product name, category, available stock, status
   - Color-coded availability: green (in stock), yellow (low), red (critical), gray (out of stock)
   - Filter by category (Wine/Beer/Spirits/Whisky) and search by product name
   - Does NOT show wholesale cost or margin data — only retail pricing and stock levels
   - Quick "can I promise X cases?" check: input product + quantity, get yes/no availability

2. **Check Cost / 查成本 (Cost Lookup)**:
   - Product cost reference table showing: wholesale price, retail price, margin %
   - Supports price quoting for customer negotiations
   - Filter by category, sort by price or margin
   - Shows price tiers if applicable (volume discounts)

3. **Customer Quick View**:
   - Simplified customer list showing: name, channel, account status, credit available
   - Helps sales rep check if customer is in good standing before taking an order
   - Does NOT show full credit details or payment history (that's Finance's view)

### Role 3: 📊 Finance & Ops (财务与运营)

**Purpose**: Generate sales reports, financial summaries, and operational analytics.

**Visible tabs**: Sales Reports, Financial Reports, Margins, Channels, Customers, Suppliers

**Workflows**:

1. **Pull Sales Reports / 拉销售表 (Sales Data Export)**:
   - Generate sales reports for any date range with flexible grouping:
     - By day / week / month / quarter / year
     - By product / category / subcategory
     - By channel / customer / supplier
   - Export options: view in dashboard, or download as data
   - Include totals, subtotals, and comparison to prior period
   - Support custom filters: date range, category, channel, customer

2. **Generate Financial Reports / 做报表 (Report Generation)**:
   - **Revenue Report**: Total revenue breakdown by category, channel, time period
   - **Cost of Goods Sold (COGS)**: wholesale cost of all units sold
   - **Gross Profit Report**: Revenue - COGS, by category and channel
   - **Margin Analysis**: Full margin dashboard (Capability 8)
   - **Inventory Valuation**: Current inventory valued at wholesale cost and retail price
   - **Accounts Receivable Aging**: Full credit exposure report (from Capability 11)
   - **Supplier Spend Report**: Total purchases by supplier with cost analysis
   - All reports available as Daily / Weekly / Monthly / Yearly (Capability 7)

3. **Full Access to Analytics**:
   - Channel sales visualization (Capability 6)
   - Customer & account management (Capability 11)
   - Supplier performance tracking (Capability 9)
   - Profit margin analysis (Capability 8)

### Role 4: 👔 Bosses (老板们)

**Purpose**: High-level oversight — review dashboards, approve alerts, make strategic decisions.

**Visible tabs**: Executive Dashboard, Alerts Center, Recommendations

**Workflows**:

1. **Sales & Profit Dashboard / 审核销售和利润 (Review Sales & Profits)**:
   - Executive summary cards at the top:
     - Total Revenue (today / this week / this month / YTD)
     - Gross Profit and Margin %
     - Total Orders and Average Order Value
     - Inventory Value (at cost and at retail)
   - Trend sparklines showing direction (up/down arrows with % change)
   - Category performance: revenue and margin by Wine/Beer/Spirits/Whisky
   - Channel performance: revenue by Retail/Bars/Grocery/Online
   - Top 10 products by revenue and by profit
   - Year-over-year comparison if data available
   - Everything at a glance — this is a "CEO dashboard", not a drill-down tool

2. **Alert Review Center / 审核预警信息 (Review Alerts)**:
   - Consolidated alert feed, sorted by severity and time:
     - 🔴 **Critical inventory alerts**: Products below threshold
     - 🟠 **Expiration warnings**: Products expiring within 30 days
     - 🟡 **Credit risk alerts**: Customers approaching or exceeding credit limits
     - 🔵 **Supplier risk alerts**: Supplier concentration or reliability issues
     - ⚪ **Trend alerts**: Products with significant sales velocity changes
   - Each alert shows: severity, category, affected product/customer, recommended action
   - Boss can mark alerts as: Acknowledged / Action Required / Dismissed
   - Alert count badge on the tab showing unreviewed alerts

3. **Strategic Recommendations**:
   - Same as Capability 5 (Next Steps & Seasonal Recommendations) but presented
     in executive summary format
   - Prioritized action list with estimated revenue/cost impact
   - Focus on: what to order, what to promote, what to discontinue, seasonal prep

### Role-Permission Matrix

| Feature / Tab              | 🏭 Warehouse | 💼 Sales | 📊 Finance | 👔 Boss |
|---------------------------|:---:|:---:|:---:|:---:|
| Inventory Browser          | ✅  | ✅  | ✅  | ✅  |
| Inbound Receiving (入库)    | ✅  | ❌  | ❌  | ❌  |
| Create Orders (制单)        | ✅  | ❌  | ❌  | ❌  |
| Review Orders (审单)        | ✅  | ❌  | ❌  | ❌  |
| Print Documents (打单)      | ✅  | ❌  | ❌  | ❌  |
| Outbound Shipping (出库)    | ✅  | ❌  | ❌  | ❌  |
| Cost Lookup (查成本)        | ❌  | ✅  | ✅  | ✅  |
| Low Stock Alerts           | ✅  | ✅  | ✅  | ✅  |
| Expiration Monitoring      | ✅  | ❌  | ✅  | ✅  |
| Sales Reports (拉销售表)    | ❌  | ❌  | ✅  | ✅  |
| Financial Reports (做报表)  | ❌  | ❌  | ✅  | ✅  |
| Margin Analysis            | ❌  | ❌  | ✅  | ✅  |
| Channel Analytics          | ❌  | ❌  | ✅  | ✅  |
| Customer & Credit          | ❌  | 🔵  | ✅  | ✅  |
| Supplier Performance       | ❌  | ❌  | ✅  | ✅  |
| Demand Forecasting (预测)   | ✅  | ✅  | ✅  | ✅  |
| Revenue Forecasting        | ❌  | ❌  | ✅  | ✅  |
| Inventory Depletion        | ✅  | ✅  | ✅  | ✅  |
| Seasonal Planning          | ❌  | ❌  | ✅  | ✅  |
| Executive Dashboard        | ❌  | ❌  | ❌  | ✅  |
| Alert Review Center        | ❌  | ❌  | ❌  | ✅  |
| Recommendations            | ❌  | ❌  | ✅  | ✅  |

🔵 = Limited view (Sales sees customer status but not full credit details)

