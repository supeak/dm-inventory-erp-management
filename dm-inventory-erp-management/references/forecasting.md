### 12. Forecasting & Predictive Analytics

Predict future demand, revenue, inventory depletion, and seasonal patterns using both simple
trend-based methods (for quick at-a-glance views) and statistical methods (for deeper analysis).
All forecasts project **90 days (1 quarter) ahead** by default.

The dashboard should offer a **toggle between Simple and Statistical mode** so users can choose
their preferred view. Simple mode is fast and intuitive; Statistical mode adds confidence
intervals and decomposition charts.

**Data requirement**: Forecasting requires at least 60 days of sales history to be meaningful.
If less data is available, show only Simple mode and warn the user that predictions will improve
with more history. For seasonal decomposition, at least 12 months is ideal.

#### 12a. Demand Forecasting (by Product)

Predict future unit sales for each product.

**Simple mode** — Moving Average + Linear Trend:
1. Calculate 7-day and 30-day moving averages of daily unit sales per product
2. Fit a linear trend line on the last 90 days of data
3. Project the trend forward 90 days
4. Visualize: line chart showing historical sales (solid) + forecast (dashed) with the
   trend line extended. Show the 7-day MA as a smoothed overlay.

**Statistical mode** — Exponential Smoothing with Seasonality:
1. Apply Holt-Winters triple exponential smoothing (additive seasonality, weekly period=7)
2. If 12+ months of data: also detect monthly seasonal components
3. Generate point forecasts + 80% and 95% confidence intervals
4. Visualize: line chart with historical (solid), forecast (dashed), and shaded confidence
   bands. Add a seasonal decomposition subplot showing trend, seasonal, and residual components.

**Dashboard elements**:
- Product selector dropdown — forecast one product at a time, or "Top 10" overview
- Summary table: Product, Current Daily Avg, Forecasted Daily Avg (next 90d), Trend Direction
  (↑/↓/→), Confidence Level (High/Medium/Low based on data quality)
- Highlight products with the strongest upward and downward trends

Implementation note: Use numpy/scipy for exponential smoothing. If statsmodels is not available,
implement Holt-Winters manually with the standard recursive equations:
```
Level:    L_t = α(Y_t / S_{t-p}) + (1-α)(L_{t-1} + T_{t-1})
Trend:    T_t = β(L_t - L_{t-1}) + (1-β)T_{t-1}
Season:   S_t = γ(Y_t / L_t) + (1-γ)S_{t-p}
Forecast: F_{t+h} = (L_t + h*T_t) * S_{t-p+h}
```
Where α, β, γ are smoothing parameters (start with 0.3, 0.1, 0.3 and optimize via MSE).

#### 12b. Revenue Forecasting (by Channel & Category)

Predict future revenue at the channel and category level.

**Simple mode**:
1. Aggregate daily revenue by channel (Retail / Bars / Grocery / Online) and by category
   (Wine / Beer / Spirits / Whisky)
2. Calculate a weighted moving average (recent weeks weighted more heavily)
3. Project forward 90 days using the weighted trend
4. Visualize: grouped bar chart showing current monthly revenue vs. projected next 3 months,
   broken down by channel. Separate chart for category breakdown.

**Statistical mode**:
1. Apply exponential smoothing per channel and per category independently
2. Generate forecasts with confidence intervals
3. Calculate projected quarterly total with range (optimistic / expected / conservative)
4. Visualize: stacked area chart showing projected revenue by channel over 90 days with
   confidence bands. Include a "what-if" scenario comparison.

**Dashboard elements**:
- Summary cards: Projected Revenue Next 30d / 60d / 90d
- Channel forecast comparison table: Channel, Current Monthly Rev, Projected Monthly Rev,
  Growth %, Confidence
- Category mix projection: will the category proportions shift over the next quarter?
- Highlight channels/categories with strongest growth or decline signals

#### 12c. Inventory Depletion Projections

Predict when each product will run out of stock based on current inventory and forecasted demand.

**Simple mode**:
1. Calculate average daily sales rate per product (last 30 days)
2. Days until stockout = `cases_on_hand / avg_daily_sales`
3. Estimated stockout date = today + days_until_stockout
4. Visualize: horizontal bar chart sorted by days until stockout (shortest first),
   color-coded: red (<14 days), orange (14-30 days), yellow (30-60 days), green (60+ days)

**Statistical mode**:
1. Use the demand forecast from 12a to project inventory drawdown curves
2. For each product, simulate the depletion path: `stock_day_n = stock_day_{n-1} - forecast_day_n`
3. Find the crossing point where stock hits zero (or threshold)
4. Generate confidence intervals: "will stock out between Day X and Day Y with 80% confidence"
5. Visualize: line chart per product showing inventory level declining over time with the
   threshold line marked. Shade the confidence region around the depletion curve.

**Dashboard elements**:
- **Stockout risk table**: Product, Current Stock, Daily Burn Rate, Days to Stockout,
  Stockout Date (estimated), Risk Level, Suggested Reorder Date (stockout - lead_time)
- **Reorder calendar**: Visual calendar view showing which products need to be reordered on
  which dates to avoid stockout (assumes 14-day default lead time)
- **Auto-link to Reorder Alerts** (Capability 4): products projected to stock out within
  lead_time should automatically appear in the reorder recommendations
- Critical stat cards: "X products will stock out within 30 days", "Total revenue at risk: $Y"

#### 12d. Seasonal Demand Planning

Automatically detect seasonal patterns and predict upcoming demand peaks/valleys.

**Simple mode**:
1. If 6+ months of data: calculate monthly sales averages and identify which months are
   above/below the annual average
2. Build a simple seasonal index: `month_index = month_avg / overall_avg`
3. Classify months as: Peak (index > 1.15), Normal (0.85-1.15), Valley (< 0.85)
4. Visualize: bar chart of monthly seasonal index with peak/valley highlighting.
   Overlay with the event calendar (holidays, known events).

**Statistical mode**:
1. Apply seasonal decomposition (additive or multiplicative, auto-detect which fits better)
2. Extract: trend component, seasonal component, residual component
3. Project the seasonal component forward 90 days to predict upcoming peaks
4. Cross-reference with the event priority hierarchy (from Capability 5):
   - Holiday spikes (Thanksgiving, Christmas, NYE)
   - Local events
   - Summer/warm weather trends
   - Regulatory deadlines
5. Visualize: decomposition chart (4 subplots: observed, trend, seasonal, residual) +
   a forward-looking "demand heatmap" showing projected daily demand intensity for the
   next 90 days as a calendar grid (darker = higher expected demand)

**Category-specific seasonal signals to detect**:
- **Wine**: Spikes around holidays (Nov-Dec), Valentine's Day (Feb), summer rosé (Jun-Aug)
- **Beer**: Strong summer peak (May-Aug), Super Bowl weekend, St. Patrick's Day
- **Spirits**: Holiday gifting (Nov-Dec), cocktail season (summer), St. Patrick's Day
- **Whisky**: Winter warmth (Nov-Feb), Father's Day, holiday gifting peak

**Dashboard elements**:
- **Seasonal calendar**: 90-day forward view showing expected demand level per day,
  overlaid with known events and holidays
- **Prep checklist**: Auto-generated list of actions based on what's coming:
  "Thanksgiving in 5 weeks → stock up on beer and wine; increase bar channel allocation"
- **Historical pattern chart**: Show last 12 months with seasonal peaks annotated,
  then the projected next 3 months
- **Category seasonality comparison**: Side-by-side seasonal profiles for each category

#### Forecasting Tab Structure

Add a **Forecasts (预测)** tab to the dashboard with sub-tabs:

```
[Demand 需求预测] [Revenue 营收预测] [Depletion 库存消耗] [Seasonal 季节规律]
```

Each sub-tab has the Simple/Statistical toggle in the top-right corner.

#### Role Access for Forecasting

| Forecast Feature        | 🏭 Warehouse | 💼 Sales | 📊 Finance | 👔 Boss |
|------------------------|:---:|:---:|:---:|:---:|
| Demand Forecasting      | ✅  | ✅  | ✅  | ✅  |
| Revenue Forecasting     | ❌  | ❌  | ✅  | ✅  |
| Inventory Depletion     | ✅  | ✅  | ✅  | ✅  |
| Seasonal Planning       | ❌  | ❌  | ✅  | ✅  |

Warehouse and Sales see demand and depletion (operational). Finance and Bosses see everything.
