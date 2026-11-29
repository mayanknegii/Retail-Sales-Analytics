import unittest
import pandas as pd
from analytics import COLUMNS,clean_data,sqlite_filter,summarize,monthly,breakdown

class TestAnalytics(unittest.TestCase):
    def setUp(self):
        self.raw=pd.DataFrame([['A','2025-01-01','Pen','Office','North',2,100,60],['B','2025-02-01','Lamp','Home','South',1,500,300],['C','bad','Pen','Office','North',1,100,60],['D','2025-02-02','Pen','Office','North',-1,100,60]],columns=COLUMNS)
        self.df=clean_data(self.raw)
    def test_clean(self):
        self.assertEqual(len(self.df),2)
        self.assertEqual(summarize(self.df),{'revenue':700.,'profit':280.,'orders':2,'units':3,'margin':40.})
    def test_filters(self):
        result=sqlite_filter(self.df,'2025-01-01','2025-12-31',['North'],['Office'])
        self.assertEqual(summarize(result)['revenue'],200)
        self.assertTrue(sqlite_filter(self.df,'2025-01-01','2025-12-31',[],['Office']).empty)
    def test_groups(self):
        self.assertEqual(monthly(self.df).month.tolist(),['2025-01','2025-02'])
        self.assertEqual(breakdown(self.df,'product')['product'].tolist(),['Lamp','Pen'])
    def test_missing(self):
        with self.assertRaises(ValueError): clean_data(pd.DataFrame())
if __name__=='__main__': unittest.main()
