from pathlib import Path
import numpy as np
import pandas as pd
import pytest
import duckdb

pytestmark=pytest.mark.skipif(not Path('data/processed/zippto.duckdb').exists(),reason='local official data only')

@pytest.fixture(scope='module')
def db():
    with duckdb.connect('data/processed/zippto.duckdb',read_only=True) as conn:
        yield conn

def test_delivery_population(db):
    assert db.execute("""select count(*),count(distinct order_id),count(distinct city),
    count(*) filter(where is_test or status!='DELIVERED' or cm is null),
    count(*) filter(where refunds>0) from fact""").fetchone()==(316981,316981,4,0,10005)

def test_costs(db):
    assert db.execute("""select count(*) from
    (select service_date,store_id from fact where night group by all
    having abs(sum(fixed_cost)-2300)<0.001)""").fetchone()[0]==896
    assert db.execute('select sum(cm) from fact where night').fetchone()[0]==pytest.approx(-714893.0512,abs=.01)

def test_assignment(db):
    assert db.execute('select count(*),count(distinct customer_id),count(*) filter(where orders=0) from users').fetchone()==(42000,42000,33032)
    e=pd.read_csv('reports/experiment_results.csv').set_index('metric')
    diff=4542/21098-4426/20902
    assert e.loc['conversion','difference']==pytest.approx(diff)
    assert e.loc['conversion','low']<0<e.loc['conversion','high']
    assert e.loc['incremental','high']<0
    assert db.execute("select count(*) from fact where night and delivery_fee != if(experiment_group='control',25,0)").fetchone()[0]==0

def test_forecast_totals():
    d=pd.read_csv('reports/demand_forecast.csv')
    np.testing.assert_allclose(d[d.city!='Overall'].groupby('date').forecast.sum(),d[d.city=='Overall'].forecast)
    assert d.date.min()=='2026-11-23' and d.date.max()=='2026-12-20'
    assert d.low.le(d.high).all()
