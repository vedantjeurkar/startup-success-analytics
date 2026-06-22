
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import mysql.connector

#Connect to MySQL
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="yourpassword",   
    database="startup_analytics"
)
print("✓ Connected!")

# Loading data from MySQL into Python
df = pd.read_sql("""
    SELECT name, category_code, status, country_code, 
           funding_total_usd, founded_at
    FROM objects
    WHERE entity_type = 'Company'
    AND status IN ('operating','acquired','ipo','closed')
    AND category_code IS NOT NULL
""", conn)

conn.close()
print(f"✓ Loaded {len(df):,} companies into Python!")
print(df.head())
print(df.shape)
print(df.dtypes)


import os
os.makedirs('outputs', exist_ok=True)

# Cleaning the data

df['founded_at'] = pd.to_datetime(df['founded_at'], errors='coerce')
df['founded_year'] = df['founded_at'].dt.year


df['funding_total_usd'] = df['funding_total_usd'].replace(0, None)

# Adding extra success column — 1 if acquired or ipo, else 0
df['is_success'] = df['status'].apply(lambda x: 1 if x in ['acquired','ipo'] else 0)
df['is_failed']  = df['status'].apply(lambda x: 1 if x == 'closed' else 0)

print(f"Status breakdown:\n{df['status'].value_counts()}")
print(f"\nSuccess rate overall: {df['is_success'].mean()*100:.1f}%")

# CHART 1: Success rate by industry

industry = df.groupby('category_code').agg(
    total=('is_success','count'),
    success_rate=('is_success', lambda x: round(x.mean()*100, 1))
).reset_index()
industry = industry[industry['total'] >= 100].sort_values('success_rate', ascending=False).head(15)

plt.figure(figsize=(12,6))
bars = plt.barh(industry['category_code'], industry['success_rate'], color='#4C6EF5')
plt.xlabel('Success Rate (%)')
plt.title('Success Rate by Industry (Top 15)', fontsize=14, fontweight='bold')
plt.gca().invert_yaxis()
for bar, val in zip(bars, industry['success_rate']):
    plt.text(val + 0.2, bar.get_y() + bar.get_height()/2, f'{val}%', va='center')
plt.tight_layout()
plt.savefig('outputs/01_success_by_industry.png', dpi=150)
plt.close()
print("✓ Chart 1 saved!")

# CHART 2: Funding bracket vs success

def bracket(x):
    if pd.isna(x):   return None
    if x < 1e6:      return '1. Under $1M'
    if x < 5e6:      return '2. $1M-$5M'
    if x < 10e6:     return '3. $5M-$10M'
    if x < 50e6:     return '4. $10M-$50M'
    if x < 100e6:    return '5. $50M-$100M'
    return               '6. Over $100M'

df['bracket'] = df['funding_total_usd'].apply(bracket)
bdata = df[df['bracket'].notna()].groupby('bracket').agg(
    success_rate=('is_success', lambda x: round(x.mean()*100,1)),
    failure_rate=('is_failed',  lambda x: round(x.mean()*100,1))
).reset_index()

x = range(len(bdata))
width = 0.35
plt.figure(figsize=(12,6))
plt.bar([i - width/2 for i in x], bdata['success_rate'], width, label='Success Rate', color='#37B24D')
plt.bar([i + width/2 for i in x], bdata['failure_rate'], width, label='Failure Rate', color='#F03E3E')
plt.xticks(x, bdata['bracket'], rotation=15)
plt.ylabel('Rate (%)')
plt.title('Funding Amount vs Success & Failure Rate', fontsize=14, fontweight='bold')
plt.legend()
plt.tight_layout()
plt.savefig('outputs/02_funding_vs_success.png', dpi=150)
plt.close()
print("✓ Chart 2 saved!")

#CHART 3: Startups founded per year
yearly = df[(df['founded_year'] >= 1990) & (df['founded_year'] <= 2014)].groupby('founded_year').size().reset_index(name='count')

plt.figure(figsize=(12,5))
plt.fill_between(yearly['founded_year'], yearly['count'], alpha=0.3, color='#4C6EF5')
plt.plot(yearly['founded_year'], yearly['count'], color='#4C6EF5', linewidth=2)
plt.xlabel('Year')
plt.ylabel('Number of Startups Founded')
plt.title('Startup Launches Over Time (1990–2014)', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('outputs/03_startups_over_time.png', dpi=150)
plt.close()
print("✓ Chart 3 saved!")

# CHART 4: Top 10 countries by startup count
countries = df[df['country_code'].notna()].groupby('country_code').agg(
    total=('is_success','count'),
    success_rate=('is_success', lambda x: round(x.mean()*100,1))
).reset_index().sort_values('total', ascending=False).head(10)

plt.figure(figsize=(10,5))
plt.bar(countries['country_code'], countries['total'], color='#7950F2')
plt.xlabel('Country')
plt.ylabel('Number of Startups')
plt.title('Top 10 Countries by Startup Count', fontsize=14, fontweight='bold')
plt.tight_layout()
plt.savefig('outputs/04_top_countries.png', dpi=150)
plt.close()
print("✓ Chart 4 saved!")

# EXPORT to Excel for Power BI
df.to_csv('outputs/startups_clean.csv', index=False)

industry.to_excel('outputs/industry_summary.xlsx', index=False)
bdata.to_excel('outputs/funding_bracket.xlsx', index=False)
countries.to_excel('outputs/country_summary.xlsx', index=False)
yearly.to_excel('outputs/yearly_trend.xlsx', index=False)

print("\n✓ All Excel files exported to outputs/ folder!")
print("Next step: Open Power BI and import these Excel files!")