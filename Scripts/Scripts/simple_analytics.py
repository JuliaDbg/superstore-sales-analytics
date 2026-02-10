#!/usr/bin/env python3
"""
Simplified Superstore Analytics Script for Online Platforms
Works with Google Colab, Replit, Kaggle, etc.
"""

import pandas as pd
import json
from datetime import datetime

print("=" * 80)
print("SUPERSTORE SALES ANALYTICS - SIMPLIFIED VERSION")
print("=" * 80)

# Load data
print("\nLoading data...")
df = pd.read_csv('train.csv')
print(f"Loaded {len(df)} records")

# Convert dates
print("Processing dates...")
df['Order Date'] = pd.to_datetime(df['Order Date'], format='%d/%m/%Y')
df['Ship Date'] = pd.to_datetime(df['Ship Date'], format='%d/%m/%Y')

# Create calculated columns
df['Year'] = df['Order Date'].dt.year
df['Month'] = df['Order Date'].dt.month
df['Month Name'] = df['Order Date'].dt.strftime('%B')
df['Quarter'] = 'Q' + ((df['Month'] - 1) // 3 + 1).astype(str)
df['Shipping Days'] = (df['Ship Date'] - df['Order Date']).dt.days

# Calculate key metrics
print("Calculating metrics...")
total_sales = df['Sales'].sum()
total_orders = df['Order ID'].nunique()
total_customers = df['Customer ID'].nunique()
avg_order_value = total_sales / total_orders
repeat_customers = df.groupby('Customer ID')['Order ID'].nunique()
repeat_rate = (repeat_customers > 1).sum() / total_customers * 100

# Regional analysis
regional = df.groupby('Region').agg({
    'Sales': 'sum',
    'Order ID': 'nunique'
}).rename(columns={'Order ID': 'Orders'})
regional = regional.sort_values('Sales', ascending=False)

# Segment analysis
segment = df.groupby('Segment').agg({
    'Sales': 'sum',
    'Order ID': 'nunique'
}).rename(columns={'Order ID': 'Orders'})
segment = segment.sort_values('Sales', ascending=False)

# Category analysis
category = df.groupby('Category').agg({
    'Sales': 'sum',
    'Order ID': 'nunique'
}).rename(columns={'Order ID': 'Orders'})
category = category.sort_values('Sales', ascending=False)

# Top products
top_products = df.groupby('Product Name')['Sales'].sum().sort_values(ascending=False).head(10)

# Top customers
top_customers = df.groupby('Customer Name').agg({
    'Sales': 'sum',
    'Order ID': 'nunique'
}).rename(columns={'Order ID': 'Orders'}).sort_values('Sales', ascending=False).head(20)

# Generate text report
print("Generating report...")
report = "=" * 80 + "\n"
report += "SUPERSTORE SALES ANALYTICS REPORT\n"
report += "=" * 80 + "\n\n"

report += "EXECUTIVE SUMMARY\n"
report += "-" * 80 + "\n"
report += f"Total Sales:........................... ${total_sales:>15,.2f}\n"
report += f"Total Orders:.......................... {total_orders:>15,}\n"
report += f"Total Customers:....................... {total_customers:>15,}\n"
report += f"Average Order Value:................... ${avg_order_value:>15,.2f}\n"
report += f"Repeat Customer Rate:.................. {repeat_rate:>15.1f}%\n"

report += "\n\nREGIONAL PERFORMANCE\n"
report += "-" * 80 + "\n"
for region, row in regional.iterrows():
    pct = (row['Sales'] / total_sales * 100)
    report += f"{region:.<40} ${row['Sales']:>12,.2f} ({pct:>5.1f}%)\n"

report += "\n\nCUSTOMER SEGMENTS\n"
report += "-" * 80 + "\n"
for seg, row in segment.iterrows():
    pct = (row['Sales'] / total_sales * 100)
    report += f"{seg:.<40} ${row['Sales']:>12,.2f} ({pct:>5.1f}%)\n"

report += "\n\nPRODUCT CATEGORIES\n"
report += "-" * 80 + "\n"
for cat, row in category.iterrows():
    pct = (row['Sales'] / total_sales * 100)
    report += f"{cat:.<40} ${row['Sales']:>12,.2f} ({pct:>5.1f}%)\n"

report += "\n\nTOP 10 PRODUCTS\n"
report += "-" * 80 + "\n"
for i, (product, sales) in enumerate(top_products.items(), 1):
    pct = (sales / total_sales * 100)
    report += f"{i:2d}. {product:.<50} ${sales:>12,.2f} ({pct:>5.1f}%)\n"

report += "\n\nTOP 20 CUSTOMERS\n"
report += "-" * 80 + "\n"
for i, (customer, row) in enumerate(top_customers.iterrows(), 1):
    report += f"{i:2d}. {customer:.<50} ${row['Sales']:>12,.2f} ({row['Orders']:>3} orders)\n"

report += "\n" + "=" * 80 + "\n"
report += f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n"

# Export data
print("Exporting data...")

# Save CSV
df.to_csv('processed_data.csv', index=False)
print("✓ Saved: processed_data.csv")

# Save text report
with open('insights_report.txt', 'w') as f:
    f.write(report)
print("✓ Saved: insights_report.txt")

# Save JSON for web dashboard
data = {
    'summary': {
        'total_sales': float(total_sales),
        'total_orders': int(total_orders),
        'total_customers': int(total_customers),
        'avg_order_value': float(avg_order_value),
        'repeat_customer_rate': float(repeat_rate)
    },
    'regional': {
        region: {
            'sales': float(row['Sales']),
            'orders': int(row['Orders']),
            'pct': float(row['Sales'] / total_sales * 100)
        }
        for region, row in regional.iterrows()
    },
    'segments': {
        seg: {
            'sales': float(row['Sales']),
            'orders': int(row['Orders']),
            'pct': float(row['Sales'] / total_sales * 100)
        }
        for seg, row in segment.iterrows()
    },
    'categories': {
        cat: {
            'sales': float(row['Sales']),
            'orders': int(row['Orders']),
            'pct': float(row['Sales'] / total_sales * 100)
        }
        for cat, row in category.iterrows()
    },
    'top_products': {
        i+1: {'name': name, 'sales': float(sales)}
        for i, (name, sales) in enumerate(top_products.items())
    },
    'top_customers': {
        i+1: {'name': name, 'sales': float(row['Sales']), 'orders': int(row['Orders'])}
        for i, (name, row) in enumerate(top_customers.iterrows())
    }
}

with open('dashboard_data.json', 'w') as f:
    json.dump(data, f, indent=2)
print("✓ Saved: dashboard_data.json")

# Print summary
print("\n" + "=" * 80)
print("ANALYSIS COMPLETE!")
print("=" * 80)
print("\nGenerated files:")
print("  • processed_data.csv - Transformed data")
print("  • insights_report.txt - Text report with insights")
print("  • dashboard_data.json - Data for web dashboard")
print("\nYou can now:")
print("  1. Download these files")
print("  2. Use dashboard.html with dashboard_data.json")
print("  3. Import processed_data.csv into Excel")
print("\n")

# Display summary
print("\nQUICK SUMMARY:")
print(f"Total Sales: ${total_sales:,.2f}")
print(f"Total Orders: {total_orders:,}")
print(f"Total Customers: {total_customers:,}")
print(f"Average Order Value: ${avg_order_value:,.2f}")
print(f"Repeat Customer Rate: {repeat_rate:.1f}%")
