---
name: dm-inventory-erp-management
metadata:
  author: Daniel Ma <msdanima@gmail.com>
description: >
  DM Inventory ERP Management — a full inventory and ERP management skill for alcohol distribution
  businesses, created by Daniel Ma. Use this skill whenever the user mentions alcohol inventory,
  liquor distribution, beverage stock, wine/beer/spirits tracking, or asks about product stock
  levels, reorder alerts, sales by channel, or distribution reports. Also trigger when the user
  uploads CSV or Excel files containing alcohol product data (look for columns like SKU, product
  name, cases, bottles, price, channel, etc.), asks for dashboards about beverage sales, wants to
  know what to reorder, needs sales breakdowns by retail/bar/grocery/online channels, or mentions
  seasonal planning for alcohol sales (holidays, events, summer). Trigger even if the user just
  says "inventory report", "what should I order", "stock levels", "sales dashboard", or
  "distribution summary" in the context of an alcohol or beverage business.
---

# DM Inventory ERP Management

A comprehensive inventory and ERP management skill for alcohol distributors, built by
**Daniel Ma** (msdanima@gmail.com). It reads uploaded CSV/Excel data and produces interactive
HTML dashboards, low-stock alerts, demand trend analysis, channel-by-channel sales breakdowns,
seasonal recommendations, and periodic reports.

## Overview

This skill serves alcohol distributors who manage wine, beer/craft beer, spirits/liquor, and
whisky across four sales channels: retail stores, bars & restaurants, grocery stores, and
online/e-commerce. The user uploads their inventory and sales data as CSV or Excel files, and
this skill analyzes it to produce actionable business intelligence.

## Data Expectations

The user will upload one or more CSV/Excel files. The skill should be flexible about column names
but look for these core data points:

### Inventory Data
Expect columns similar to (be flexible with naming):
- **Product identifier**: SKU, product_id, item_code
- **Product name**: name, product_name, description
- **Category**: category, type — values like Wine, Beer, Craft Beer, Spirits, Liquor, Whisky
- **Subcategory/varietal**: subcategory, varietal, style (e.g., Cabernet, IPA, Bourbon)
- **Current stock**: quantity, stock, cases_on_hand, units
- **Unit type**: unit, pack_size (cases, bottles, kegs)
- **Cost/wholesale price**: cost, wholesale_price, unit_cost
- **Retail/selling price**: price, retail_price, selling_price
- **Minimum threshold**: min_stock, reorder_point, min_threshold (if not present, default to 50 cases)
- **Supplier**: supplier, vendor, distributor

### Sales Data
Expect columns similar to:
- **Date**: date, sale_date, order_date
- **Product identifier**: matching the inventory data
- **Quantity sold**: qty_sold, quantity, cases_sold, units_sold
- **Revenue**: revenue, total, amount, sales_amount
- **Channel**: channel, sales_channel — values like Retail, Bar, Restaurant, Grocery, Online
- **Customer/account**: customer, account_name, buyer

If columns are ambiguous, make your best inference and tell the user what you assumed.

### Inbound/Receiving Data (optional — for Warehouse role)
Expect columns similar to:
- **Receiving date**: receive_date, inbound_date
- **Supplier**: supplier, vendor
- **Product identifier**: matching inventory data
- **Quantity received**: qty_received, cases_received
- **Batch/lot**: lot_number, batch_id
- **Expiration date**: expiration_date, exp_date, best_by
- **Purchase order**: po_number, purchase_order

### Order Data (optional — for Warehouse role)
If order tracking data is uploaded, expect:
- **Order number**: order_id, order_number
- **Order date**: order_date, created_date
- **Customer**: customer, account_name
- **Channel**: channel, sales_channel
- **Products & quantities**: may be in a separate order_lines file or embedded
- **Status**: status, order_status — values like Draft, Pending, Approved, Shipped, Cancelled
- **Ship date**: ship_date, shipped_date
- **Total value**: order_total, total_amount

If inbound/order data files are not provided, the Warehouse role workflows will operate in
"form entry" mode — the dashboard provides input forms, and the data is managed in the
browser session (stored in JavaScript state). This is useful for demos and light usage.
For production use, the user should maintain these as separate CSV/Excel files.

### Customer Account Data (optional — for Credit Tracking)
Expect columns similar to:
- **Customer name**: customer, account_name
- **Channel**: channel
- **Contact**: contact_name, contact_email, phone
- **Credit limit**: credit_limit
- **Outstanding balance**: balance_due, outstanding
- **Payment terms**: payment_terms (e.g., Net 30)
- **Days outstanding**: days_outstanding, overdue_days
- **Last payment**: last_payment_date
- **Account status**: account_status (Active, Suspended)

## Core Capabilities

### 1. Inventory Browser with Price Range Filter

When the user asks to see inventory, view stock, or browse products:

1. Read the uploaded file(s) using pandas
2. Parse and normalize column names (lowercase, strip whitespace, map common aliases)
3. Build an interactive HTML dashboard with:
   - A searchable, sortable table of all products
   - Price range slider/filter (min-max based on actual data range)
   - Category filter (Wine / Beer / Spirits / Whisky)
   - Stock level color coding: green (healthy), yellow (approaching threshold), red (below threshold)
4. Show summary cards at the top: total SKUs, total cases on hand, total inventory value, average price

### 2. Low Inventory Risk Tracker

The user defines "low inventory" as **below a fixed minimum threshold** (default: 50 cases).
If the data includes a `min_stock` or `reorder_point` column, use those per-product thresholds instead.

When generating risk alerts:

1. Flag every product where current stock ≤ threshold as **CRITICAL** (red)
2. Flag products where current stock ≤ 1.5× threshold as **WARNING** (yellow)
3. Sort by urgency: critical first, then warning, then by lowest stock ratio
4. For each flagged product, calculate:
   - Days of supply remaining (if sales data available): `current_stock / avg_daily_sales`
   - Estimated stockout date
   - Revenue at risk (daily revenue × days until restock, assuming typical lead time)
5. Produce a dashboard section with a risk heatmap and sortable alert table

### 3. High Demand & Trend Dashboard

Analyze sales data to surface what's hot and what's trending:

1. **Top sellers**: Rank products by total units sold and revenue over selectable time windows (7d, 30d, 90d, YTD)
2. **Trending up**: Products with increasing sales velocity (compare recent 30d vs prior 30d)
3. **Trending down**: Products with declining velocity — may indicate overstock risk
4. **Category mix**: Pie/donut chart showing sales distribution across Wine/Beer/Spirits/Whisky
5. **Seasonal patterns**: If data spans multiple months, show month-over-month trends as a line chart

Visualize with Chart.js in the HTML dashboard. Use bar charts for rankings, line charts for trends,
and donut charts for category breakdowns.

### 4. Reorder Alerts & Recommendations

Generate a smart "What to Order" report:

1. Start with all products flagged as CRITICAL or WARNING from the risk tracker
2. For each, calculate a **suggested order quantity**:
   - If sales data exists: `(avg_daily_sales × lead_time_days × safety_factor) - current_stock`
   - Default lead time: 14 days, safety factor: 1.5
   - If no sales data: order up to 2× the minimum threshold
3. Estimate order cost: `suggested_qty × wholesale_cost`
4. Prioritize by: stockout urgency first, then revenue impact, then margin
5. Show as a dashboard table with columns: Product, Category, Current Stock, Threshold,
   Days of Supply, Suggested Order Qty, Estimated Cost, Priority (High/Medium/Low)
6. Include a summary card: total reorder cost, number of products to reorder, top 5 most urgent

### 5. Next Steps & Seasonal Recommendations

Generate actionable recommendations considering inventory state and upcoming events:

**Event priority hierarchy** (the user ranked these):
1. **Holiday spikes**: Thanksgiving, Christmas, New Year's Eve — heaviest demand periods.
   Recommend stocking up 4-6 weeks before. Champagne/sparkling wine for NYE, premium spirits
   for gifting season, beer for Thanksgiving gatherings.
2. **Local events**: Concerts, sports events, festivals — check if user mentions any.
   Recommend increasing bar/restaurant channel stock 2-3 weeks before.
3. **Summer/warm weather**: May-August — beer, rosé, light spirits trend upward.
   Recommend shifting inventory mix starting April.
4. **Regulatory deadlines**: License renewals, tax filing, compliance — mention if relevant.

**Recommendation engine logic:**
- "Order More" recommendations: Products that are low stock AND high demand AND have an upcoming
  seasonal event that will boost demand further
- "Sell More / Promote" recommendations: Products that are overstocked relative to their sales
  velocity — suggest discounts, bundle deals, or pushing to specific channels
- "Channel shift" recommendations: If a product sells well in one channel but poorly in another,
  suggest reallocation

Format recommendations as a prioritized action list with estimated impact.

### 6. Channel Sales Visualization

Break down sales performance by the four distribution channels:

1. **Channel comparison**: Side-by-side bar chart of total revenue by channel
2. **Channel mix over time**: Stacked area chart showing how channel proportions shift monthly
3. **Top products per channel**: For each of Retail / Bars & Restaurants / Grocery / Online,
   show the top 5 products by revenue
4. **Channel health metrics**: For each channel, show:
   - Total revenue and % of overall
   - Number of active accounts/customers
   - Average order size
   - Growth rate (vs prior period)
5. **Cross-channel insights**: Identify products that dominate one channel but underperform
   in others — these are expansion opportunities

### 7. Periodic Reports (Daily / Weekly / Monthly / Yearly)

Generate reports at the requested cadence. Each report is an interactive HTML dashboard
with print-friendly styling.

**Daily Report** — a quick operational snapshot:
- Today's sales summary (units, revenue, by channel)
- Stock alerts triggered today
- Products that crossed below threshold
- Top 5 movers of the day

**Weekly Report** — tactical view:
- Week-over-week sales comparison
- Channel performance summary
- New low-stock alerts since last week
- Reorder recommendations
- Top 10 products by revenue

**Monthly Report** — strategic view:
- Full month sales analysis with daily trend line
- Channel deep-dive with month-over-month comparison
- Inventory turnover metrics
- Margin analysis by category
- Seasonal preparation checklist (what's coming next month)
- Detailed reorder plan

**Yearly Report** — executive summary:
- Annual sales by category and channel
- Year-over-year growth analysis
- Seasonal pattern visualization (12-month trend)
- Top 20 products and bottom 20 products
- Inventory efficiency metrics (turnover, carrying costs)
- Strategic recommendations for next year

### 8. Profit Margin Analysis

Deep-dive into profitability across products, categories, and channels:

1. **Per-product margin**: Calculate `(retail_price - wholesale_price) / retail_price × 100`
   for each product. Display as a sortable table with conditional coloring:
   - Green: margin ≥ 40%
   - Yellow: margin 25–39%
   - Red: margin < 25%
2. **Category margin comparison**: Grouped bar chart comparing average margin across
   Wine / Beer / Spirits / Whisky. Include min, max, and median for each category.
3. **Margin × volume quadrant chart**: Scatter plot where X = total units sold, Y = margin %.
   This reveals four quadrants:
   - **Stars** (high volume, high margin) — protect and promote these
   - **Cash cows** (high volume, low margin) — explore price increases
   - **Hidden gems** (low volume, high margin) — invest in marketing
   - **Dogs** (low volume, low margin) — consider discontinuing
4. **Channel margin analysis**: Some channels may erode margin (e.g., online discounting,
   bar/restaurant volume pricing). Show average effective margin per channel by comparing
   actual revenue per unit vs. retail price.
5. **Margin trend over time**: If sales data spans multiple months, show whether margins
   are improving or declining (could indicate pricing pressure or cost increases).
6. **Total gross profit**: Summary cards showing total revenue, total COGS, total gross profit,
   and overall blended margin percentage.

When the user asks about profitability, margins, or "which products make the most money",
trigger this analysis.

### 9. Supplier Performance Tracking

Evaluate and compare suppliers to optimize the supply chain:

1. **Supplier scorecard**: For each supplier, calculate:
   - Number of products supplied
   - Total inventory value at wholesale cost
   - Average product margin (are their products profitable?)
   - Number of products currently low-stock (supply reliability proxy)
   - Product category mix (are they diversified or single-category?)
2. **Supplier concentration risk**: Pie chart showing what % of total inventory value comes
   from each supplier. Flag if any single supplier exceeds 35% — that's a concentration risk.
3. **Cost comparison**: For products in the same subcategory from different suppliers,
   compare wholesale costs. Identify where you might be overpaying.
4. **Supplier reliability indicator**: If a supplier's products frequently fall into low-stock
   status, flag them as potentially unreliable (could indicate long lead times or inconsistent
   delivery). Calculate `low_stock_products / total_products` ratio per supplier.
5. **Supplier summary table**: Sortable table with columns: Supplier, # Products, Total
   Inventory Value, Avg Margin, Low-Stock Rate, Top Category, Risk Level (Low/Medium/High).

If supplier data is missing from the uploaded files, inform the user that adding a `supplier`
column would unlock this analysis, and skip this section gracefully.

### 10. Expiration Date & Shelf Life Monitoring

Track product freshness and minimize spoilage/write-off losses:

**Data expectations**: Look for columns like `expiration_date`, `exp_date`, `best_by`,
`shelf_life_days`, `production_date`, `batch_date`, `lot_number`. If none are present,
inform the user that this feature requires date information and suggest adding it.

When expiration data is available:

1. **Expiration risk tiers**:
   - **Expired** (red): Products past their expiration date — flag for immediate removal
   - **Critical** (orange): Expiring within 30 days — prioritize for quick sale or promotion
   - **Approaching** (yellow): Expiring within 31–90 days — monitor and plan promotions
   - **Safe** (green): Expiring beyond 90 days
2. **Spoilage risk dashboard**: Visual timeline showing upcoming expirations as a horizontal
   bar chart grouped by week. This gives a clear picture of the "expiration wave" coming.
3. **FIFO compliance check**: Flag products where older stock (earlier batch/production date)
   has higher quantities than newer stock — may indicate FIFO (first-in-first-out) violations.
4. **Write-off projections**: Estimate potential loss from products likely to expire before
   being sold: `at_risk_qty × wholesale_cost`. Based on current sales velocity, project which
   products won't sell through before expiration.
5. **Category shelf life profile**: Show average remaining shelf life by category. Beer and
   some wines are more perishable than spirits/whisky — highlight categories that need more
   attention.
6. **Action recommendations**:
   - Products expiring within 30 days → push discounts, bundle deals, bar/restaurant specials
   - Products expiring within 60 days with slow velocity → move to high-turnover channels
   - Products already expired → write off and remove from active inventory counts

This feature is especially important for beer and wine. Spirits and whisky generally have
indefinite shelf life when sealed — note this in the dashboard when relevant.

### 11. Customer & Account Management with Credit Tracking

Manage customer relationships and monitor credit/payment health:

**Data expectations**: Look for columns like `customer`, `account_name`, `buyer`,
`credit_limit`, `balance_due`, `payment_terms`, `days_outstanding`, `last_payment_date`,
`account_status`. This feature scales based on what data is available.

1. **Customer overview dashboard**:
   - Total active accounts by channel
   - Top 10 customers by revenue (with channel breakdown)
   - Customer concentration: % of revenue from top 5 / top 10 / top 20 customers
   - New vs. returning customer trend (if date data supports it)

2. **Account health scoring** (when credit data is available):
   - **Healthy** (green): Balance well within credit limit, payments on time
   - **Watch** (yellow): Balance > 70% of credit limit OR payments 15-30 days late
   - **At risk** (red): Balance > 90% of credit limit OR payments > 30 days late
   - **Suspended** (black): Over credit limit or payments > 60 days late

3. **Credit exposure analysis**:
   - Total outstanding receivables across all accounts
   - Aging report: buckets for Current, 1-30 days, 31-60 days, 61-90 days, 90+ days
   - Visualize as a stacked bar chart
   - Flag total exposure as % of monthly revenue — if it exceeds 50%, that's a cash flow risk

4. **Customer purchasing patterns**:
   - Frequency: how often each customer orders (weekly, biweekly, monthly)
   - Average order value by customer and channel
   - Product preferences: what categories/products each top customer buys most
   - Identify customers whose order frequency is declining — potential churn risk

5. **Channel-specific customer insights**:
   - **Retail**: Store-level performance ranking, reorder consistency
   - **Bars & Restaurants**: Account-level product mix, seasonal ordering patterns
   - **Grocery**: Volume and consistency, promotional lift tracking
   - **Online**: Customer acquisition trend, repeat purchase rate, average basket size

6. **Action recommendations**:
   - Customers approaching credit limit → alert before next order
   - Declining customers → suggest outreach or promotional offers
   - High-value customers → flag for relationship management priority
   - Overdue accounts → prioritize collection, consider order holds

If credit/payment data is not in the uploaded files, still generate the customer overview
and purchasing pattern analysis from sales data alone. Inform the user what additional
columns would unlock the full credit tracking features.

### 12. Forecasting & Predictive Analytics

Predict future demand, revenue, inventory depletion, and seasonal patterns. All forecasts
project **90 days (1 quarter) ahead** with a toggle between **Simple** (moving averages,
linear trends) and **Statistical** (Holt-Winters exponential smoothing, seasonal decomposition)
modes. Requires at least 60 days of sales history; 12+ months for seasonal analysis.

**Four forecast sub-modules**:
- **12a. Demand Forecasting**: Predict unit sales by product. Simple mode uses 7/30-day moving
  averages + linear trend. Statistical mode uses Holt-Winters with confidence intervals.
- **12b. Revenue Forecasting**: Predict income by channel and category. Includes projected
  quarterly totals with optimistic/expected/conservative scenarios.
- **12c. Inventory Depletion**: Calculate days-to-stockout per product, generate a reorder
  calendar, and auto-link to Capability 4 (Reorder Alerts) for products at risk.
- **12d. Seasonal Demand Planning**: Auto-detect seasonal patterns, project upcoming peaks,
  generate demand heatmap calendars, and cross-reference with event hierarchy (holidays,
  local events, summer, regulatory).

**Forecast tab structure**: `[Demand 需求预测] [Revenue 营收预测] [Depletion 库存消耗] [Seasonal 季节规律]`

**Role access**: Warehouse & Sales see Demand + Depletion (operational). Finance & Boss see all four.

→ **For full forecasting algorithms, chart specs, and implementation details**: read `references/forecasting.md`

### 13. Customer Deep-Dive (LTV, Repeat Buyers, Churn Risk)

Analyze customer behavior to maximize lifetime value and prevent churn. Includes customer
LTV calculation and tiering (VIP/High/Regular/Low), repeat buyer frequency analysis,
purchase interval tracking, cross-sell affinity matrix, and churn risk detection with
automated win-back recommendations.

→ **For full details**: read `references/advanced-analytics.md` §13

### 14. Product Lifecycle Analysis

Track products through launch → growth → maturity → decline stages. Identify new launches
with slow adoption, growing products to invest in, declining products to discount/phase out,
and dead stock (no sales 60+ days) with carrying cost estimates.

→ **For full details**: read `references/advanced-analytics.md` §14

### 15. Competitor Pricing Intelligence

Internal cost benchmarking (always available): price variance by supplier, cost inflation
tracking, margin erosion alerts. When competitor data is uploaded, adds side-by-side price
matrix, gap analysis, and opportunity finder.

→ **For full details**: read `references/advanced-analytics.md` §15

### 16. Inventory Turnover & Dead Stock Analysis

Measure inventory efficiency: turnover ratio, days sales of inventory (DSI), turnover by
category and product. Detect dead stock (zero velocity 60+ days) and slow movers with
aging analysis (60-90d, 90-180d, 180d+) and value-at-risk calculations.

→ **For full details**: read `references/advanced-analytics.md` §16

### 17. Sales Task Assignment & Product Recommendations

**Task assignment (销售任务分配)**: Kanban-style task board for sales managers to assign
product pushes, customer follow-ups, channel development, and collection tasks to salespeople
with deadlines and priority tracking.

**Quick product recommendations (快速推荐产品)**: AI-powered suggestions based on customer
purchase history, channel trends, seasonal picks, and margin optimization. Helps salespeople
upsell and cross-sell during customer conversations.

→ **For full details**: read `references/sales-ops-kpi-ux.md` §Sales

### 18. KPI Goal-Setting & Progress Tracking

Configurable KPI framework with role-specific metrics: revenue/profit targets for Sales,
cost savings for Procurement, SLA compliance for CS, company-level growth for Boss.
Dashboard includes progress gauges, trend sparklines, leaderboards, and pace alerts.

→ **For full details**: read `references/sales-ops-kpi-ux.md` §KPI

### 19. Automated Report Summaries (Daily/Weekly/Monthly)

Generate formatted text summaries for email or WeChat sharing with one-click copy.
Uses emoji for visual scanning. Daily: 10 lines max. Weekly: 20 lines. Monthly: 50 lines.
Both Chinese and English versions generated simultaneously.

→ **For full details**: read `references/sales-ops-kpi-ux.md` §Automation

## Role-Based Access & Workflow System

The ERP system defines **six user roles** with distinct views, permissions, and workflows.
The dashboard includes a **login/role selection screen** where users pick their role and
preferred language (Chinese 中文 / English). Only role-appropriate tabs and actions are shown.

**Six roles**:
- 🏭 **Warehouse (仓库)**: Inbound (入库), orders (制单/审单/打单), outbound (出库), expiration monitoring
- 💼 **Sales (销售)**: Inventory/cost lookup (查库存/查成本), task assignment (销售任务), product recommendations (快速推品), KPI tracking
- 📊 **Finance & Ops (财务与运营)**: Sales reports (拉销售表), financial reports (做报表), full analytics, AI recommendations
- 👔 **Bosses (老板们)**: Executive dashboard, alert review (审核预警), KPI oversight, AI recommendations
- 🛒 **Procurement (采购)** — NEW: Price comparison (采购比价), quantity estimation, PO management, logistics tracking (物流跟踪/催促), receiving confirmation (收货确认)
- 🎧 **Customer Service (客服)** — NEW: Service tickets, customer lookup, returns/exchanges (退换货), communication log (沟通记录), service analytics

→ **For original 4 roles**: read `references/roles-and-permissions.md`
→ **For Procurement & CS roles, updated permission matrix**: read `references/new-roles-procurement-cs.md`

## UX Enhancements

The dashboard includes these UX features:
- **Dark/Light theme toggle**: Switch between 4 color schemes (Midnight, Light Professional, Whisky Warm, Modern Minimal)
- **Mobile-responsive layout**: Breakpoints at 1024px, 768px with stacked cards, scrollable tables, touch-friendly targets
- **Dashboard customization**: Edit mode with draggable widgets, show/hide toggles, layout saved per role
- **Print-friendly mode**: Clean `@media print` styles, sequential sections, page breaks, print button in header

→ **For implementation details**: read `references/sales-ops-kpi-ux.md` §UX

## Internationalization (i18n)

The dashboard supports **Chinese (中文)** and **English** with user selection at login.
All UI labels, buttons, column headers, and status messages must have both translations
using a `t(key)` function pattern. Data values (product names, amounts) stay as-is.

Key rules:
- All user-facing text goes through `t()` — no hardcoded strings
- Number format: Chinese may use 万 (10K) for large numbers
- Currency: ¥ for Chinese, $ for English (configurable)
- Date format: Chinese → YYYY年MM月DD日, English → MM/DD/YYYY
- Language toggle accessible from any screen (top-right corner)

→ **For the full i18n translation dictionary and implementation code**: read `references/i18n-translations.md`

## Technical Implementation

### Reading the Data

```python
import pandas as pd

# Handle both CSV and Excel
def read_data(filepath):
    if filepath.endswith('.csv'):
        return pd.read_csv(filepath)
    elif filepath.endswith(('.xlsx', '.xls')):
        return pd.read_excel(filepath)
    else:
        raise ValueError(f"Unsupported file type: {filepath}")
```

Always normalize columns: lowercase, strip whitespace, replace spaces with underscores.

### Building Dashboards

All dashboards are single-file interactive HTML that includes:
- **Chart.js** via CDN: `https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.js`
- **Inline CSS** with a professional dark/light theme
- **Responsive design** that works on desktop and mobile
- **Print styles** via `@media print` for clean PDF export from browser
- **Tab navigation** for multi-section dashboards (don't make the user scroll forever)

Color palette for alcohol categories:
- Wine: `#722F37` (deep burgundy)
- Beer/Craft Beer: `#D4A017` (golden amber)
- Spirits/Liquor: `#4A90D9` (clean blue)
- Whisky: `#8B4513` (warm brown)

Channel colors:
- Retail: `#2ecc71` (green)
- Bars & Restaurants: `#e74c3c` (red)
- Grocery: `#3498db` (blue)
- Online: `#9b59b6` (purple)

Risk colors:
- Critical (below threshold): `#e74c3c`
- Warning (below 1.5× threshold): `#f39c12`
- Healthy: `#2ecc71`

### Dashboard Structure

Use a tabbed layout for comprehensive dashboards. Typical tab structure:

```
[Overview] [Inventory] [Alerts] [Trends] [Channels] [Brands] [Margins] [Discounts] [Suppliers] [Freshness] [Customers] [Forecasts] [Turnover] [Salespeople] [KPIs] [Procurement] [Service] [AI Insights] [Reports] [Recommendations]
```

Each tab loads its content without page refresh (CSS/JS tab switching).

### Generating the Dashboard

Use a Python script to:
1. Read and process the data with pandas
2. Compute all metrics, aggregations, and alerts
3. Inject the processed data as JSON into an HTML template
4. Write the final HTML file to the output directory

The HTML file should be completely self-contained (inline CSS, inline JS, data embedded as
JSON variables) so the user can open it in any browser without dependencies.

### Sample Data

If the user asks you to demo the skill or doesn't have data yet, generate realistic sample data
covering:
- 80-120 products across Wine (30%), Beer (25%), Spirits (25%), Whisky (20%)
- 6-12 months of daily sales data
- All four channels with realistic distribution (Retail 35%, Bars 25%, Grocery 25%, Online 15%)
- Some products deliberately low-stock to trigger alerts
- Seasonal patterns baked in (higher spirits in Dec, higher beer in summer)

Save sample data as CSV files the user can also inspect.

## Workflow

When the user triggers this skill, follow this sequence:

1. **Check for uploaded files** in `/mnt/user-data/uploads/`. List what's available.
2. **Read and validate** the data. Report what you found: row counts, columns detected,
   date range, product categories, channels present.
3. **Ask what the user wants** if not already clear. The seven capabilities above can be
   combined into a single dashboard or generated separately.
4. **Process the data** using pandas — compute all metrics, flags, and aggregations.
5. **Generate the HTML dashboard** — write a complete, self-contained HTML file.
6. **Save to `/mnt/user-data/outputs/`** and present to the user.
7. **Explain key findings** in conversation — don't just hand over the dashboard silently.
   Highlight the most important alerts, trends, and recommendations in your response.

## Important Notes

- Always handle missing data gracefully. If a column is missing, skip that metric and tell the
  user what additional data would unlock more features.
- Currency: Default to USD, but adapt if the user specifies otherwise.
- Units: Default to "cases" as the standard unit. Support bottles and kegs if specified.
- When calculating trends, require at least 2 data points. Don't project trends from a single
  month of data — say you need more history instead.
- The dashboard must work offline after generation — no external API calls, all data embedded.
- For large datasets (>10,000 rows), paginate tables and consider aggregating daily data to
  weekly for chart performance.
