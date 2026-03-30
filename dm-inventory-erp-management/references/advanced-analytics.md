# Advanced Analytics Capabilities

## 13. Customer Deep-Dive (LTV, Repeat Buyers, Churn Risk)

Analyze customer behavior patterns to maximize lifetime value and prevent churn.

### 13a. Customer Lifetime Value (LTV)

1. **LTV Calculation**: For each customer, compute:
   - Total lifetime revenue (all-time sum of 实际金额)
   - Total lifetime profit (sum of 商品实际利润)
   - Average order value (total revenue / number of orders)
   - Purchase frequency (orders per month active)
   - Customer lifespan (first order date to last order date)
   - Predicted future value: `avg_monthly_revenue × expected_remaining_months`
2. **LTV Tiers**: Segment customers into:
   - **VIP** (top 5% by LTV): Personalized service, exclusive products, priority support
   - **High Value** (top 5-20%): Loyalty incentives, early access to new products
   - **Regular** (20-60%): Standard promotions, cross-sell opportunities
   - **Low Value** (bottom 40%): Activation campaigns, volume discounts
3. **LTV by Channel**: Compare average customer LTV across channels
4. **Visualize**: LTV distribution histogram, LTV by channel bar chart, top 20 customer table

### 13b. Repeat Buyer Analysis

1. **Repeat rate**: % of customers who ordered more than once
2. **Frequency distribution**: How many customers ordered 1×, 2×, 3-5×, 6-10×, 10+×
3. **Time between orders**: Average days between repeat purchases
4. **Repeat by channel**: Which channels drive the most repeat business
5. **Product affinity**: When customers reorder, what do they buy? Cross-sell matrix
6. **First-to-second purchase**: Average time from first order to second — this is the
   critical conversion window for retention marketing

### 13c. Churn Risk Detection

1. **Definition**: A customer is "at risk" if their time since last order exceeds 2× their
   average inter-purchase interval
2. **Churn stages**:
   - **Active**: Ordered within expected interval
   - **Cooling** (yellow): 1.5× expected interval without order
   - **At Risk** (orange): 2× expected interval
   - **Churned** (red): 3× expected interval or 180+ days inactive
3. **Churn prediction signals**:
   - Declining order frequency
   - Declining average order value
   - Shift from high-margin to low-margin products
   - Complaints or returns (if data available)
4. **Win-back recommendations**: Auto-generate targeted offers for at-risk customers
   based on their purchase history (e.g., "Customer X used to buy 格兰多纳12 monthly —
   hasn't ordered in 90 days — suggest a bundle deal")

---

## 14. Product Lifecycle Analysis

Track products from launch through growth, maturity, and decline.

### Lifecycle Stages

1. **New Launch** (introduced within last 90 days):
   - Track adoption rate: how quickly sales ramp up
   - Compare to benchmark: how did similar products perform at launch?
   - Early signal: if week-4 sales < 50% of week-2, flag as slow starter

2. **Growing** (sales velocity increasing month-over-month):
   - Identify products with 3+ consecutive months of growth
   - Recommend: increase stock, expand to more channels, feature in promotions

3. **Mature** (stable sales, 6+ months on market):
   - Consistent demand, predictable ordering
   - Monitor for early signs of decline
   - Optimize: ensure pricing maximizes margin at current demand level

4. **Declining** (sales velocity decreasing for 3+ months):
   - Flag for review: is demand genuinely falling or is it seasonal?
   - Recommend: discount to clear stock, bundle with popular items, phase out

5. **Dead Stock** (no sales in 60+ days with stock remaining):
   - Calculate carrying cost: `remaining_stock × wholesale_price × holding_cost_rate`
   - Recommend: deep discount, return to supplier, write off

### Visualize
- Lifecycle stage pie chart (% of products in each stage)
- New product launch tracker (weekly sales curve for recent launches)
- Declining product alert table
- Dead stock list with estimated carrying cost

---

## 15. Competitor Pricing Intelligence

Help the procurement team compare prices across suppliers and market benchmarks.

**Note**: This requires either manual input of competitor prices or an uploaded comparison file.
If no competitor data is available, the skill can still provide internal cost benchmarking.

### Internal Benchmarking (always available)
1. **Price variance by supplier**: For products available from multiple suppliers,
   compare wholesale costs. Flag where you're paying 10%+ more than the cheapest option.
2. **Price change tracking**: If historical data spans 6+ months, detect products where
   your cost has increased. Calculate annual cost inflation per product.
3. **Margin erosion alerts**: Products where margin has declined over time (cost rising
   faster than selling price)

### Competitor Comparison (when competitor data is uploaded)
1. **Price matrix**: Side-by-side comparison table: Your cost vs. Competitor A, B, C
2. **Gap analysis**: Where are you priced higher/lower than competitors?
3. **Opportunity finder**: Products where competitors charge significantly more — room to
   increase your selling price without losing competitiveness
4. **Dashboard**: Scatter plot of your price vs. market average, color-coded by margin

---

## 16. Inventory Turnover & Dead Stock Analysis

Measure how efficiently inventory moves and identify slow/dead stock.

### Turnover Metrics
1. **Inventory turnover ratio**: `COGS / average_inventory_value` (annualized)
   - Good: >6× per year for spirits, >12× for beer (perishable)
   - Warning: <4× for spirits, <8× for beer
2. **Days sales of inventory (DSI)**: `365 / turnover_ratio` — how many days of stock you hold
3. **Turnover by category**: Compare Wine/Beer/Spirits/Whisky
4. **Turnover by product**: Rank all products by turnover — fastest and slowest movers

### Dead Stock Detection
1. **Zero velocity**: Products with no sales in 60+ days but stock > 0
2. **Slow movers**: Products selling < 1 unit/week with 50+ units in stock
3. **Value at risk**: Total wholesale cost of dead/slow stock
4. **Aging analysis**: How long has each dead stock item been sitting? Group by 60-90d,
   90-180d, 180d+ — older items are harder to sell

### Recommendations
- Dead stock > 180 days: Write off or return to supplier
- Dead stock 90-180 days: Deep discount (30-50% off) or bundle
- Slow movers: Promote via different channels, offer to bars as specials
