from src.inspect_data import inspect
from src.preprocessing import clean
from src.forecast import forecast
import numpy as np
import pandas as pd

def verify():
    t=inspect()
    o=clean(t)
    r=o[o.status=='REFUNDED']
    d=o[o.status=='DELIVERED'].copy()
    d['service_date']=d.ist.dt.normalize()
    d['hr']=d.ist.dt.hour
    d['experiment_group']=d.customer_id.map(t['experiment_assignment'].set_index('customer_id').experiment_group)
    d['week_no']=((d.service_date-pd.Timestamp('2026-09-28')).dt.days//7)+1
    d['refunds']=-d.order_id.map(r.set_index(r.order_id.str[:-2]).gmv).fillna(0)
    d['revenue']=(d.gmv-d.discount-d.refunds)*.22+d.delivery_fee
    d['variable_cm']=d.revenue-7-d.hr.map(t['cost_rider_by_hour'].set_index('hour').rider_cost_per_order)
    n=d[d.hr<4].copy()
    n['cm']=n.variable_cm-2300/n.groupby(['store_id','service_date']).gmv.transform('size')
    print(n.groupby(['city']).agg({'cm':['sum','mean','size'],'variable_cm':'sum','store_id':'nunique'}))
    print(n.groupby('hr').cm.agg(['sum','mean','size']))
    print(n.groupby('experiment_group').delivery_fee.describe())
    print(n.groupby(['store_id','service_date']).ngroups, n.service_date.nunique(),n.cm.sum(),n.variable_cm.sum(),n.revenue.sum(),n.gmv.sum(),n.refunds.sum(),n.discount.sum(),n.delivery_fee.sum())
    print(n.groupby('week_no').cm.sum())
    forecast(n)
    print(pd.read_csv('reports/forecast_weekly.csv').tail())
    return n

if __name__=='__main__':
    n=verify()
    from pathlib import Path
    if Path('reports/city_profitability.csv').exists():
        np.testing.assert_allclose(n.groupby('city').cm.sum(),pd.read_csv('reports/city_profitability.csv').cm)
        print('City reconciliation passed')
