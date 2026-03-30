# New Roles: Procurement (采购) & Customer Service (客服)

## Role 5: 🛒 Procurement (采购)

**Purpose**: Manage purchasing, supplier comparison, PO tracking, logistics monitoring,
and receiving confirmation. The procurement role ensures the right products are bought
at the best prices, delivered on time, and received correctly.

**Visible tabs**: Procurement Dashboard, Price Comparison (比价), Purchase Orders,
Logistics Tracking, Receiving, Suppliers, Inventory Turnover

### Workflows

#### 5a. Supplier Price Comparison (采购比价)

The core procurement tool — compare prices across suppliers for the same or similar products.

1. **Comparison matrix**: For each product, show prices from all known suppliers side by side
   - Columns: Product, Supplier A price, Supplier B price, Supplier C price, Best Price, Savings
   - Highlight the lowest price in green
   - Show potential savings if switching to cheapest supplier
2. **Historical price trends**: Track how each supplier's prices have changed over time
   - Alert when a supplier raises prices more than 5% in a quarter
3. **Volume discount modeling**: If buying X cases instead of Y, what's the unit cost?
   Input: product + quantity → show tiered pricing from each supplier
4. **Quick comparison form**: Procurement staff can input a new quote from a supplier
   and instantly compare against existing prices in the system
5. **Recommendation engine**: For each product needing restocking, auto-recommend which
   supplier to order from based on: price (60% weight), delivery speed (20%), reliability (20%)

#### 5b. Quantity Estimation (采购数量评估)

Help procurement decide how much to order.

1. **Demand-based calculation**: Use sales velocity data to project demand for next 30/60/90 days
2. **Safety stock**: `safety_stock = avg_daily_sales × lead_time × safety_factor`
3. **Reorder quantity**: `(target_stock - current_stock + safety_stock)` rounded up to supplier MOQ
4. **Budget impact**: Show total cost of proposed order by supplier
5. **Smart order form**: Pre-filled with recommended quantities, procurement can adjust and submit

#### 5c. Purchase Order (PO) Management

Track the lifecycle of every purchase order.

1. **Create PO**: Form with supplier, products, quantities, agreed prices, expected delivery date
2. **PO Status tracking**:
   - Draft → Submitted → Confirmed → Shipped → In Transit → Delivered → Received → Closed
3. **PO dashboard**: Table of all active POs with status badges, expected vs actual delivery dates
4. **Overdue alerts**: Flag POs where expected delivery date has passed without receiving
5. **PO history**: Searchable archive of all completed POs

#### 5d. Logistics Upload & Monitoring (物流跟踪)

Track shipments from supplier to warehouse.

1. **Upload tracking info**: Form to enter carrier, tracking number, expected delivery date
   (or upload a CSV of tracking numbers for bulk POs)
2. **Status monitoring dashboard**:
   - Visual pipeline: Ordered → Shipped → In Transit → Arrived → Received
   - Color-coded by urgency: green (on time), yellow (arriving today), red (overdue)
3. **Follow-up / 催促 (Urge delivery)**:
   - Auto-generate follow-up messages when shipment is overdue
   - Template: "尊敬的[供应商]，订单[PO号]预计[日期]到货，目前已逾期[X]天，请尽快安排发货/提供最新物流信息。"
   - Log all follow-up actions with timestamps
4. **Carrier performance tracking**: Measure on-time delivery rate per carrier

#### 5e. Receiving Confirmation (收货确认)

Confirm goods received and flag discrepancies.

1. **Receiving form**: Match received goods against PO:
   - Product, PO quantity, Received quantity, Condition (good/damaged/short)
   - Batch/lot number, expiration date (critical for beer/wine)
2. **Discrepancy handling**:
   - Short shipment: Auto-flag and generate follow-up to supplier
   - Damaged goods: Log with notes, generate claim/return request
   - Wrong product: Flag for immediate supplier contact
3. **Auto-update inventory**: On confirmation, add received quantities to stock
4. **Supervisor notification**: If discrepancy > 5% of order value, escalate to 老板

---

## Role 6: 🎧 Customer Service (客服)

**Purpose**: Handle post-sale support, returns, complaints, and customer communication.
Ensure customer satisfaction and resolve issues quickly.

**Visible tabs**: Service Dashboard, Active Tickets, Customer Lookup, Returns/Exchanges,
Communication Log, FAQ/Knowledge Base

### Workflows

#### 6a. Service Ticket Management

1. **Create ticket**: Customer name, order number, issue type, description, priority
   - Issue types: Quality complaint (品质投诉), Wrong product (发错货), Short delivery (少发),
     Late delivery (物流延迟), Return request (退货), Exchange request (换货),
     Pricing dispute (价格争议), General inquiry (咨询)
2. **Ticket status**: Open → In Progress → Waiting Customer → Resolved → Closed
3. **Priority levels**: Urgent (24h SLA), Normal (48h SLA), Low (72h SLA)
4. **Assignment**: Assign to specific CS agent, or auto-assign based on load
5. **Dashboard**: Open tickets by status, priority, type. SLA compliance rate.

#### 6b. Customer Lookup (客户查询)

Quick access to everything about a customer for context during support:

1. **Customer profile**: Name, channel, contact info, account status
2. **Order history**: All past orders with dates, products, amounts, delivery status
3. **Previous tickets**: Any past complaints or issues
4. **Account health**: Credit status, payment history
5. **Preferences**: What they typically buy, preferred delivery method
6. **Quick actions**: Create new ticket, view latest order, send message

#### 6c. Returns & Exchanges (退换货)

1. **Return request form**: Order number, product, quantity, reason, condition
   - Reasons: Quality issue, Wrong product received, Changed mind, Damaged in transit
2. **Approval workflow**: CS creates request → Supervisor reviews → Approve/Reject
3. **Return logistics**: Generate return shipping label, track return shipment
4. **Inventory update**: On return received, add back to stock (if condition = good)
   or flag for write-off (if damaged)
5. **Refund/exchange processing**: Calculate refund amount, process exchange order
6. **Return rate tracking**: Monitor return rate by product, channel, customer — high
   return rates on specific products signal quality issues

#### 6d. Communication Log (沟通记录)

1. **Log all customer interactions**: Phone, WeChat, email, platform messages
2. **Templates**: Pre-written response templates for common issues:
   - 物流查询: "您好，您的订单[单号]已由[物流公司]发出，单号[物流单号]，预计[日期]送达。"
   - 退货确认: "您好，您的退货申请已受理，请将商品寄至[地址]，退款将在收到商品后[X]个工作日内处理。"
   - 品质投诉: "非常抱歉给您带来不便，我们将立即核实并为您处理，请提供商品照片以便我们跟进。"
3. **Timeline view**: Per-customer communication history in chronological order
4. **Follow-up reminders**: If a ticket is waiting on customer response for 48h+, auto-remind

#### 6e. Service Analytics (for CS managers)

1. **Ticket volume**: Daily/weekly/monthly trend
2. **Resolution time**: Average time to resolve by issue type
3. **SLA compliance**: % of tickets resolved within SLA
4. **Customer satisfaction**: If feedback is collected, track CSAT score
5. **Top issues**: What are the most common complaint types — flag for product/ops team
6. **Agent performance**: Tickets handled, resolution time, customer feedback per agent

---

## Updated Role-Permission Matrix (6 Roles)

| Feature / Tab                | 🏭 Warehouse | 💼 Sales | 📊 Finance | 👔 Boss | 🛒 Procurement | 🎧 CS |
|-----------------------------|:---:|:---:|:---:|:---:|:---:|:---:|
| Inventory Browser            | ✅  | ✅  | ✅  | ✅  | ✅  | ❌  |
| Inbound Receiving (入库)      | ✅  | ❌  | ❌  | ❌  | ❌  | ❌  |
| Create/Review/Print Orders   | ✅  | ❌  | ❌  | ❌  | ❌  | ❌  |
| Outbound Shipping (出库)      | ✅  | ❌  | ❌  | ❌  | ❌  | ❌  |
| Cost Lookup (查成本)          | ❌  | ✅  | ✅  | ✅  | ✅  | ❌  |
| Product Recommendations      | ❌  | ✅  | ❌  | ❌  | ❌  | ❌  |
| Sales Task Assignment        | ❌  | ✅  | ✅  | ✅  | ❌  | ❌  |
| Low Stock Alerts             | ✅  | ✅  | ✅  | ✅  | ✅  | ❌  |
| Expiration Monitoring        | ✅  | ❌  | ✅  | ✅  | ✅  | ❌  |
| Sales Reports (拉销售表)      | ❌  | ❌  | ✅  | ✅  | ❌  | ❌  |
| Financial Reports (做报表)    | ❌  | ❌  | ✅  | ✅  | ❌  | ❌  |
| Margin Analysis              | ❌  | ❌  | ✅  | ✅  | ✅  | ❌  |
| Channel Analytics            | ❌  | ❌  | ✅  | ✅  | ❌  | ❌  |
| Customer LTV & Churn         | ❌  | 🔵  | ✅  | ✅  | ❌  | 🔵  |
| Product Lifecycle            | ❌  | ❌  | ✅  | ✅  | ✅  | ❌  |
| Inventory Turnover           | ✅  | ❌  | ✅  | ✅  | ✅  | ❌  |
| Supplier Performance         | ❌  | ❌  | ✅  | ✅  | ✅  | ❌  |
| Price Comparison (比价)       | ❌  | ❌  | ❌  | ✅  | ✅  | ❌  |
| PO Management                | ❌  | ❌  | ❌  | ❌  | ✅  | ❌  |
| Logistics Tracking           | ✅  | ❌  | ❌  | ❌  | ✅  | 🔵  |
| Receiving Confirmation       | ✅  | ❌  | ❌  | ❌  | ✅  | ❌  |
| Service Tickets              | ❌  | ❌  | ❌  | ❌  | ❌  | ✅  |
| Returns & Exchanges          | ❌  | ❌  | ❌  | ❌  | ❌  | ✅  |
| Customer Lookup              | ❌  | ✅  | ✅  | ❌  | ❌  | ✅  |
| Communication Log            | ❌  | ❌  | ❌  | ❌  | ❌  | ✅  |
| Demand Forecasting           | ✅  | ✅  | ✅  | ✅  | ✅  | ❌  |
| Revenue Forecasting          | ❌  | ❌  | ✅  | ✅  | ❌  | ❌  |
| KPI Goals & Tracking         | ❌  | ✅  | ✅  | ✅  | ✅  | ✅  |
| Executive Dashboard          | ❌  | ❌  | ❌  | ✅  | ❌  | ❌  |
| Alert Review Center          | ❌  | ❌  | ❌  | ✅  | ❌  | ❌  |
| AI Recommendations           | ❌  | ❌  | ✅  | ✅  | ✅  | ❌  |

🔵 = Limited view
