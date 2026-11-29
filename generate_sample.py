"""Generate deterministic fictional retail transactions for demonstrations."""
import csv, random
from datetime import date, timedelta
from pathlib import Path
rng=random.Random(42)
products=[('Notebook','Stationery',120,65),('Pen Set','Stationery',180,90),('Desk Lamp','Home',850,510),('Water Bottle','Home',450,250),('USB Cable','Electronics',299,150),('Mouse','Electronics',750,420),('Headphones','Electronics',1200,800),('Planner','Stationery',350,190)]
with Path(__file__).with_name('sample_sales.csv').open('w',newline='') as f:
    writer=csv.writer(f);writer.writerow(['order_id','date','product','category','region','quantity','unit_price','unit_cost'])
    for i in range(1,301):
        product,category,price,cost=rng.choice(products)
        day=date(2025,1,1)+timedelta(days=rng.randrange(365))
        writer.writerow([f'DEMO-{i:04d}',day.isoformat(),product,category,rng.choice(['North','South','East','West']),rng.randint(1,8),price,cost])
