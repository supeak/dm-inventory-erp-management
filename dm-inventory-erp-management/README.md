# 🥃 DM Inventory ERP Management

> A comprehensive inventory and ERP management skill for alcohol distribution businesses, built for [Claude AI](https://claude.ai).

**Author:** Daniel Ma (msdanima@gmail.com)  
**Version:** 3.0  
**License:** MIT

---

## 🎯 What is this?

DM Inventory ERP Management is a **Claude AI skill** that transforms uploaded sales data (CSV/Excel) into interactive, role-based business intelligence dashboards for alcohol distributors. It supports whisky, wine, beer, spirits — any beverage distribution business.

Upload your data → pick your role → get instant dashboards, analytics, and AI-powered recommendations in Chinese (中文) or English.

![Dashboard Preview](docs/screenshot.png)

## ✨ Features (19 Capabilities)

### 📊 Core Analytics
| # | Capability | Description |
|---|-----------|-------------|
| 1 | **Inventory Browser** | Searchable product table with price range filters |
| 2 | **Low Stock Alerts** | Threshold-based risk detection (Critical/Warning/Healthy) |
| 3 | **Demand & Trends** | Top sellers, trending products, seasonal patterns |
| 4 | **Reorder Recommendations** | Smart order quantities with cost estimates |
| 5 | **Seasonal Planning** | Holiday/event-based stocking recommendations |
| 6 | **Channel Analytics** | Revenue breakdown by Retail/Bars/Grocery/Online |
| 7 | **Periodic Reports** | Daily/Weekly/Monthly/Yearly dashboards |

### 💰 Financial & Margin
| # | Capability | Description |
|---|-----------|-------------|
| 8 | **Profit Margin Analysis** | Per-product, category, and channel margin with quadrant chart |
| 9 | **Supplier Performance** | Scorecard, concentration risk, cost comparison |
| 10 | **Expiration Monitoring** | Shelf life tracking with FIFO compliance |
| 11 | **Customer & Credit** | Account health scoring, AR aging, credit exposure |

### 🔮 Advanced Analytics
| # | Capability | Description |
|---|-----------|-------------|
| 12 | **Forecasting** | Demand, revenue, depletion, seasonal (Simple + Statistical modes) |
| 13 | **Customer Deep-Dive** | LTV tiers, repeat buyer analysis, churn risk detection |
| 14 | **Product Lifecycle** | New → Growing → Mature → Declining → Dead Stock stages |
| 15 | **Competitor Pricing** | Internal cost benchmarking, price change tracking |
| 16 | **Inventory Turnover** | Turnover ratios, dead stock detection, sales velocity |

### 🛠️ Operational
| # | Capability | Description |
|---|-----------|-------------|
| 17 | **Sales Tasks & Recommendations** | Task assignment, AI product suggestions for upsell |
| 18 | **KPI Tracking** | Goal-setting with progress gauges and leaderboards |
| 19 | **Automated Reports** | Email/WeChat-ready daily/weekly/monthly summaries |

## 👥 6 User Roles

| Role | Chinese | Access Level |
|------|---------|-------------|
| 🏭 Warehouse | 仓库 | Inbound/outbound, orders, expiration |
| 💼 Sales | 销售 | Inventory, costs, tasks, customer view |
| 📊 Finance & Ops | 财务与运营 | Full analytics, all reports, AI insights |
| 👔 Boss | 老板 | Executive dashboard, KPIs, AI recommendations |
| 🛒 Procurement | 采购 | Price comparison, PO management, logistics tracking |
| 🎧 Customer Service | 客服 | Tickets, customer lookup, returns/exchanges |

## 🌐 Bilingual (中文 / English)

All dashboard labels, buttons, and AI recommendations are available in both Chinese and English. Users select their language at login and can switch anytime.

## 🎨 UI Features

- 🌓 Dark / Light theme toggle
- 📱 Mobile responsive design
- 🖨️ Print-friendly mode
- 🔍 Searchable & sortable tables
- 📊 Chart.js interactive visualizations

---

## 🚀 Quick Start

### Option 1: Install as Claude Skill

1. Download the `.skill` file from [Releases](../../releases)
2. In Claude.ai, go to **Settings → Skills**
3. Upload `dm-inventory-erp-management.skill`
4. Start chatting! Try: *"I uploaded my sales data, generate a dashboard for my alcohol distribution business"*

### Option 2: Use the Dashboard Directly

1. Open `docs/demo_dashboard.html` in any browser
2. Pick a role and language
3. Explore all tabs and charts

### Option 3: Generate Dashboard from Your Data

```bash
# Install dependencies
pip install pandas numpy openpyxl

# Generate sample data
python scripts/generate_sample_data.py ./output

# Build dashboard from your data
python scripts/build_dashboard.py ./your_data_folder ./output/dashboard.html
```

---

## 📁 Repository Structure

```
dm-inventory-erp-management/
├── SKILL.md                          # Main skill definition (Claude reads this)
├── dm-inventory-erp-management.skill # Packaged skill file for installation
├── README.md                         # This file
├── LICENSE                           # MIT License
│
├── references/                       # Detailed capability specs (loaded on demand)
│   ├── roles-and-permissions.md      # Original 4 roles: Warehouse, Sales, Finance, Boss
│   ├── new-roles-procurement-cs.md   # New roles: Procurement & Customer Service
│   ├── advanced-analytics.md         # Customer LTV, Product Lifecycle, Competitor, Turnover
│   ├── forecasting.md                # Demand, Revenue, Depletion, Seasonal algorithms
│   ├── sales-ops-kpi-ux.md           # Task assignment, KPI, Automation, UX specs
│   └── i18n-translations.md          # Full Chinese/English translation dictionary
│
├── scripts/
│   ├── generate_sample_data.py       # Generate realistic sample data (3 CSV files)
│   └── build_dashboard.py            # Build HTML dashboard from data
│
├── evals/
│   └── evals.json                    # Test cases for skill evaluation
│
└── docs/
    └── demo_dashboard.html           # Pre-built demo dashboard (open in browser)
```

---

## 📊 Data Format

The skill accepts CSV or Excel files. It's flexible with column names, but here are the expected data points:

### Sales Data (required)
| Column | Examples | Description |
|--------|---------|-------------|
| Date | 制单时间, date, order_date | Order timestamp |
| Product | 商品代码, SKU, product_name | Product identifier |
| Quantity | 数量, qty_sold | Units sold |
| Revenue | 实际金额, revenue | Actual sales amount |
| Cost | 成本总价, cost | Cost of goods |
| Channel/Store | 店铺名称, channel | Sales channel |
| Customer | 会员名称, customer | Buyer name |

### Optional (unlocks more features)
| Column | Unlocks |
|--------|---------|
| 让利金额 (discount) | Discount analysis |
| 物流公司 (carrier) | Logistics analysis |
| 地区信息 (region) | Geographic analysis |
| 仓库名称 (warehouse/salesperson) | Salesperson tracking |
| expiration_date | Shelf life monitoring |
| credit_limit, balance_due | Credit tracking |

---

## 🤖 AI Recommendations

The skill generates intelligent, bilingual business recommendations including:

- 🔴 Loss-making product alerts
- 📈 Year-over-year growth analysis
- ⚠️ Discount strategy optimization
- 💀 Dead stock cleanup recommendations
- 👥 Customer retention strategies
- 🎄 Seasonal preparation checklists
- 🗺️ Geographic expansion suggestions
- 👤 Salesperson performance insights

---

## 🛠️ Tech Stack

- **Python** (pandas, numpy) for data processing
- **Chart.js** for interactive visualizations
- **Single-file HTML** — no build step, no dependencies, works offline
- **Claude AI Skill** format for seamless integration

---

## 📝 Contributing

Contributions welcome! Areas for improvement:

- [ ] Add more product brand mappings
- [ ] Support for more data formats (Google Sheets API, SQL)
- [ ] Real-time inventory sync
- [ ] Mobile app version
- [ ] Multi-language beyond Chinese/English

---

## 📄 License

MIT License — see [LICENSE](LICENSE) for details.

---

## 🙏 Acknowledgments

Built with ❤️ by **Daniel Ma** using [Claude AI](https://claude.ai) by Anthropic.

*Designed for the whisky and alcohol distribution industry in China and beyond.*
