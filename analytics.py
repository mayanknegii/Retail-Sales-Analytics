"""Retail data validation, SQLite persistence and summary calculations."""
import sqlite3
import pandas as pd

COLUMNS = ['order_id','date','product','category','region','quantity','unit_price','unit_cost']

def clean_data(raw):
    missing = set(COLUMNS) - set(raw.columns)
    if missing:
        raise ValueError('Missing columns: ' + ', '.join(sorted(missing)))
    df = raw[COLUMNS].copy()
    df['date'] = pd.to_datetime(df['date'], errors='coerce')
    for c in ['order_id','product','category','region']:
        df[c] = df[c].astype('string').str.strip().replace('', pd.NA)
    for c in ['quantity','unit_price','unit_cost']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df = df.dropna().drop_duplicates()
    df = df[(df.quantity > 0) & (df.quantity % 1 == 0) & (df.unit_price >= 0) & (df.unit_cost >= 0) & (df.unit_price < float('inf')) & (df.unit_cost < float('inf'))].copy()
    df['quantity'] = df.quantity.astype(int)
    df['revenue'] = (df.quantity * df.unit_price).round(2)
    df['profit'] = (df.quantity * (df.unit_price - df.unit_cost)).round(2)
    return df.reset_index(drop=True)

def sqlite_filter(df, start, end, regions, categories):
    if not regions or not categories:
        return df.iloc[0:0].copy()
    records = df.copy()
    records['date'] = records.date.dt.strftime('%Y-%m-%d')
    region_marks = ','.join('?' for _ in regions)
    category_marks = ','.join('?' for _ in categories)
    query = f'SELECT * FROM sales WHERE date BETWEEN ? AND ? AND region IN ({region_marks}) AND category IN ({category_marks}) ORDER BY date'
    with sqlite3.connect(':memory:') as conn:
        records.to_sql('sales', conn, index=False, if_exists='replace')
        result = pd.read_sql_query(query, conn, params=[str(start),str(end),*regions,*categories])
    result['date'] = pd.to_datetime(result.date)
    return result

def summarize(df):
    revenue = float(df.revenue.sum())
    profit = float(df.profit.sum())
    return {'revenue':revenue,'profit':profit,'orders':int(df.order_id.nunique()),'units':int(df.quantity.sum()),'margin':100*profit/revenue if revenue else 0.0}

def breakdown(df, field):
    return df.groupby(field,as_index=False)[['revenue','profit','quantity']].sum().sort_values('revenue',ascending=False)

def monthly(df):
    return df.assign(month=df.date.dt.to_period('M').astype(str)).groupby('month',as_index=False)[['revenue','profit']].sum().sort_values('month')
