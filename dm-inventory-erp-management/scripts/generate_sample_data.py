#!/usr/bin/env python3
"""
Generate realistic sample data for an alcohol distribution business.
Produces two CSV files:
  - inventory.csv: Current product inventory with pricing and thresholds
  - sales_history.csv: 12 months of daily sales by channel
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import random
import sys
import os

def generate_inventory(num_products=100):
    """Generate a realistic product inventory."""

    random.seed(42)
    np.random.seed(42)

    categories = {
        'Wine': {
            'weight': 0.30,
            'subcategories': ['Cabernet Sauvignon', 'Chardonnay', 'Pinot Noir', 'Merlot',
                              'Sauvignon Blanc', 'Rosé', 'Sparkling', 'Pinot Grigio',
                              'Riesling', 'Malbec', 'Zinfandel', 'Champagne'],
            'brands': ['Silver Oak', 'Opus One', 'Kendall-Jackson', 'Josh Cellars',
                       'La Crema', 'Meiomi', 'Caymus', 'Decoy', 'Bread & Butter',
                       'Kim Crawford', '19 Crimes', 'Apothic'],
            'price_range': (8, 85),
            'cost_ratio': (0.55, 0.70),
        },
        'Beer': {
            'weight': 0.25,
            'subcategories': ['IPA', 'Lager', 'Pilsner', 'Stout', 'Wheat Beer',
                              'Pale Ale', 'Sour', 'Porter', 'Amber Ale', 'Hefeweizen'],
            'brands': ['Sierra Nevada', 'Lagunitas', 'Stone', 'Deschutes',
                       'Bell\'s', 'Dogfish Head', 'New Belgium', 'Samuel Adams',
                       'Blue Moon', 'Goose Island', 'Elysian', 'Ballast Point'],
            'price_range': (7, 22),
            'cost_ratio': (0.50, 0.65),
        },
        'Spirits': {
            'weight': 0.25,
            'subcategories': ['Vodka', 'Gin', 'Rum', 'Tequila', 'Brandy', 'Cognac',
                              'Mezcal', 'Absinthe', 'Liqueur', 'Aperitif'],
            'brands': ['Grey Goose', 'Tito\'s', 'Hendrick\'s', 'Bacardi',
                       'Patrón', 'Don Julio', 'Absolut', 'Bombay Sapphire',
                       'Captain Morgan', 'Tanqueray', 'Casamigos', 'Espolón'],
            'price_range': (15, 65),
            'cost_ratio': (0.50, 0.65),
        },
        'Whisky': {
            'weight': 0.20,
            'subcategories': ['Bourbon', 'Scotch', 'Irish Whiskey', 'Rye',
                              'Japanese Whisky', 'Canadian Whisky', 'Single Malt',
                              'Tennessee Whiskey', 'Blended'],
            'brands': ['Maker\'s Mark', 'Jameson', 'Jack Daniel\'s', 'Buffalo Trace',
                       'Bulleit', 'Woodford Reserve', 'Glenfiddich', 'Macallan',
                       'Crown Royal', 'Suntory', 'Wild Turkey', 'Knob Creek'],
            'price_range': (18, 95),
            'cost_ratio': (0.50, 0.65),
        }
    }

    products = []
    sku_counter = 1000

    for cat_name, cat_info in categories.items():
        n = int(num_products * cat_info['weight'])
        for _ in range(n):
            sku_counter += 1
            brand = random.choice(cat_info['brands'])
            subcat = random.choice(cat_info['subcategories'])
            price = round(random.uniform(*cat_info['price_range']), 2)
            cost_ratio = random.uniform(*cat_info['cost_ratio'])
            cost = round(price * cost_ratio, 2)

            # Some products deliberately low stock
            if random.random() < 0.15:
                stock = random.randint(5, 40)  # Below default 50 threshold
            elif random.random() < 0.15:
                stock = random.randint(41, 75)  # Warning zone
            else:
                stock = random.randint(80, 500)

            min_threshold = random.choice([30, 40, 50, 50, 50, 60, 75])
            supplier = random.choice([
                'Pacific Coast Distributors', 'Heritage Imports LLC',
                'Summit Beverage Co', 'Atlas Wine & Spirits',
                'Golden State Wholesale', 'Northern Tier Distributors'
            ])

            # Expiration / shelf life — varies by category
            today = datetime.now()
            if cat_name == 'Beer':
                shelf_days = random.randint(60, 270)
            elif cat_name == 'Wine':
                shelf_days = random.randint(180, 730)
            else:  # Spirits and Whisky — very long shelf life
                shelf_days = random.randint(1095, 3650)

            # Some products are close to expiration or already expired
            if random.random() < 0.08:
                exp_date = today - timedelta(days=random.randint(1, 30))  # Expired
            elif random.random() < 0.12:
                exp_date = today + timedelta(days=random.randint(5, 30))  # Critical
            elif random.random() < 0.15:
                exp_date = today + timedelta(days=random.randint(31, 90))  # Approaching
            else:
                exp_date = today + timedelta(days=shelf_days)

            batch_date = exp_date - timedelta(days=shelf_days)
            lot_number = f'LOT-{random.randint(10000, 99999)}'

            products.append({
                'sku': f'ALC-{sku_counter}',
                'product_name': f'{brand} {subcat}',
                'category': cat_name,
                'subcategory': subcat,
                'cases_on_hand': stock,
                'min_threshold': min_threshold,
                'wholesale_price': cost,
                'retail_price': price,
                'supplier': supplier,
                'pack_size': random.choice([6, 12, 12, 12, 24]),
                'expiration_date': exp_date.strftime('%Y-%m-%d'),
                'production_date': batch_date.strftime('%Y-%m-%d'),
                'lot_number': lot_number,
            })

    return pd.DataFrame(products)


def generate_sales(inventory_df, months=12):
    """Generate daily sales data across all channels for the given inventory."""

    np.random.seed(42)
    random.seed(42)

    channels = {
        'Retail': 0.35,
        'Bars & Restaurants': 0.25,
        'Grocery': 0.25,
        'Online': 0.15,
    }

    end_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    start_date = end_date - timedelta(days=30 * months)
    dates = pd.date_range(start=start_date, end=end_date, freq='D')

    # Seasonal multipliers by month (1 = baseline)
    seasonal = {
        1: 0.80,   # January - post-holiday dip
        2: 0.85,   # February - slow
        3: 0.90,   # March - picking up, St Patrick's
        4: 0.95,   # April
        5: 1.05,   # May - summer start
        6: 1.15,   # June - summer
        7: 1.20,   # July - peak summer
        8: 1.10,   # August
        9: 0.95,   # September
        10: 1.00,  # October
        11: 1.15,  # November - Thanksgiving
        12: 1.35,  # December - holidays
    }

    # Category-specific seasonal adjustments
    cat_seasonal_boost = {
        'Wine': {12: 0.15, 11: 0.10, 2: 0.05},      # Holiday gifting, Valentine's
        'Beer': {5: 0.15, 6: 0.20, 7: 0.25, 8: 0.15}, # Summer
        'Spirits': {12: 0.20, 11: 0.10, 3: 0.10},     # Holiday + St Pat's
        'Whisky': {12: 0.25, 11: 0.15, 1: 0.05},      # Holiday gifting, winter warmth
    }

    # Day of week multipliers
    dow_mult = {
        0: 0.85,  # Monday
        1: 0.85,  # Tuesday
        2: 0.90,  # Wednesday
        3: 1.00,  # Thursday
        4: 1.25,  # Friday
        5: 1.30,  # Saturday
        6: 0.85,  # Sunday
    }

    sales_records = []
    customers = {
        'Retail': [f'Store #{i}' for i in range(1, 26)],
        'Bars & Restaurants': [f'{name}' for name in [
            'The Oak Barrel', 'Murphy\'s Pub', 'Skyline Lounge', 'Draft House',
            'Vine & Dine', 'The Copper Still', 'Blue Note Bar', 'Bistro 88',
            'Corner Tap', 'The Speakeasy', 'Hops & Barley', 'Cheers Tavern',
            'Red Lion', 'The Whisky Den', 'Patio Grill'
        ]],
        'Grocery': [f'{name}' for name in [
            'FreshMart', 'Valley Foods', 'Metro Grocery', 'Green Basket',
            'Sunrise Market', 'Harvest Foods', 'Daily Essentials', 'PrimeGrocer',
            'Central Market', 'TopShelf Foods'
        ]],
        'Online': [f'Online-{i:04d}' for i in range(1, 201)],
    }

    for _, product in inventory_df.iterrows():
        # Base daily sales rate varies by product "popularity"
        base_rate = np.random.exponential(3) + 0.5

        for date in dates:
            month = date.month
            dow = date.dayofweek

            # Calculate multiplier
            mult = seasonal[month] * dow_mult[dow]

            # Add category seasonal boost
            cat = product['category']
            if month in cat_seasonal_boost.get(cat, {}):
                mult += cat_seasonal_boost[cat][month]

            # Not every product sells every day
            if random.random() > 0.6 * mult:
                continue

            for channel, ch_weight in channels.items():
                if random.random() > ch_weight * 1.8:
                    continue

                qty = max(1, int(np.random.poisson(base_rate * mult * ch_weight * 3)))
                revenue = round(qty * product['retail_price'] * random.uniform(0.90, 1.0), 2)
                customer = random.choice(customers[channel])

                sales_records.append({
                    'date': date.strftime('%Y-%m-%d'),
                    'sku': product['sku'],
                    'product_name': product['product_name'],
                    'category': product['category'],
                    'qty_sold': qty,
                    'revenue': revenue,
                    'channel': channel,
                    'customer': customer,
                })

    return pd.DataFrame(sales_records)


def generate_customer_accounts(sales_df):
    """Generate customer account data with credit info from sales data."""

    random.seed(42)
    np.random.seed(42)

    # Get unique customers by channel
    customer_channel = sales_df.groupby('customer').agg({
        'channel': 'first',
        'revenue': 'sum',
        'date': ['min', 'max', 'count'],
    })
    customer_channel.columns = ['channel', 'total_revenue', 'first_order', 'last_order', 'order_count']
    customer_channel = customer_channel.reset_index()

    accounts = []
    for _, row in customer_channel.iterrows():
        # Credit limit based on revenue tier
        if row['total_revenue'] > 50000:
            credit_limit = random.choice([75000, 100000, 150000])
        elif row['total_revenue'] > 20000:
            credit_limit = random.choice([30000, 50000, 75000])
        elif row['total_revenue'] > 5000:
            credit_limit = random.choice([10000, 15000, 25000])
        else:
            credit_limit = random.choice([5000, 7500, 10000])

        # Outstanding balance — most current, some overdue
        balance_ratio = random.random()
        if balance_ratio < 0.60:
            balance = round(credit_limit * random.uniform(0.05, 0.40), 2)  # Healthy
            days_outstanding = random.randint(0, 15)
            status = 'Active'
        elif balance_ratio < 0.80:
            balance = round(credit_limit * random.uniform(0.40, 0.75), 2)  # Watch
            days_outstanding = random.randint(10, 35)
            status = 'Active'
        elif balance_ratio < 0.92:
            balance = round(credit_limit * random.uniform(0.70, 0.95), 2)  # At Risk
            days_outstanding = random.randint(30, 65)
            status = 'Active'
        else:
            balance = round(credit_limit * random.uniform(0.90, 1.15), 2)  # Suspended
            days_outstanding = random.randint(55, 120)
            status = 'Suspended'

        payment_terms = random.choice(['Net 15', 'Net 30', 'Net 30', 'Net 30', 'Net 45', 'Net 60'])
        last_payment = (datetime.now() - timedelta(days=random.randint(1, days_outstanding + 15))).strftime('%Y-%m-%d')

        contact_first = random.choice(['James', 'Sarah', 'Mike', 'Lisa', 'David', 'Emma',
                                        'Carlos', 'Wei', 'Priya', 'Tom', 'Rachel', 'Alex'])
        contact_last = random.choice(['Johnson', 'Chen', 'Garcia', 'Smith', 'Kim', 'Patel',
                                       'Williams', 'Brown', 'Lee', 'Martinez', 'Taylor', 'Wilson'])

        accounts.append({
            'customer': row['customer'],
            'channel': row['channel'],
            'contact_name': f'{contact_first} {contact_last}',
            'contact_email': f'{contact_first.lower()}.{contact_last.lower()}@{row["customer"].lower().replace(" ", "").replace("#", "").replace("&", "and").replace("\'", "")}.com',
            'credit_limit': credit_limit,
            'balance_due': balance,
            'payment_terms': payment_terms,
            'days_outstanding': days_outstanding,
            'last_payment_date': last_payment,
            'account_status': status,
            'first_order_date': row['first_order'],
            'total_lifetime_revenue': round(row['total_revenue'], 2),
            'total_orders': int(row['order_count']),
        })

    return pd.DataFrame(accounts)


def main():
    output_dir = sys.argv[1] if len(sys.argv) > 1 else '/home/claude'

    print("Generating inventory data...")
    inventory = generate_inventory(100)

    print("Generating 12 months of sales history...")
    sales = generate_sales(inventory, months=12)

    print("Generating customer accounts with credit data...")
    accounts = generate_customer_accounts(sales)

    inv_path = os.path.join(output_dir, 'sample_inventory.csv')
    sales_path = os.path.join(output_dir, 'sample_sales_history.csv')
    acct_path = os.path.join(output_dir, 'sample_customer_accounts.csv')

    inventory.to_csv(inv_path, index=False)
    sales.to_csv(sales_path, index=False)
    accounts.to_csv(acct_path, index=False)

    print(f"\nGenerated:")
    print(f"  Inventory: {inv_path} ({len(inventory)} products)")
    print(f"  Sales:     {sales_path} ({len(sales):,} records)")
    print(f"  Accounts:  {acct_path} ({len(accounts)} customers)")
    print(f"\nCategories: {inventory['category'].value_counts().to_dict()}")
    print(f"Date range: {sales['date'].min()} to {sales['date'].max()}")
    print(f"Channels:   {sales['channel'].value_counts().to_dict()}")
    print(f"Low stock (<50 cases): {len(inventory[inventory['cases_on_hand'] < 50])} products")
    print(f"Expiring within 30 days: {len(inventory[pd.to_datetime(inventory['expiration_date']) <= (datetime.now() + timedelta(days=30))])} products")
    print(f"Suspended accounts: {len(accounts[accounts['account_status'] == 'Suspended'])}")


if __name__ == '__main__':
    main()
