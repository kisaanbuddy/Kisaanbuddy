"""Synthetic fixtures are confined to isolated tests, never production seed data."""
import asyncio
from datetime import datetime, timedelta

import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from api.mandi_prices import router
from db.session import Base, get_db
from db.models import MarketPriceRecord as Price
from services.mandi_prices import AGMARKNET_URL, india_today
from services.marketplace_import.agmarknet_importer import AgmarknetPriceImporter, normalize_row

@pytest.fixture
def ctx():
    engine=create_engine("sqlite://",connect_args={"check_same_thread":False},poolclass=StaticPool)
    Base.metadata.create_all(engine)
    db=sessionmaker(bind=engine)()
    app=FastAPI();app.include_router(router,prefix="/api/mandi")
    app.dependency_overrides[get_db]=lambda:db
    with TestClient(app) as client:yield client,db
    db.close();engine.dispose()

def row(db,**changes):
    values=dict(commodity="Wheat",variety="Test variety",state="Test state",district="Test district",market_center="Test mandi",
                arrival_date=india_today(),min_price=100,modal_price=150,max_price=200,
                source_url=AGMARKNET_URL,source_name="AGMARKNET OGD API",data_retrieval_timestamp=datetime.utcnow())
    values.update(changes);r=Price(**values);db.add(r);db.commit();return r

def test_empty_does_not_seed_and_legacy_benchmarks_excluded(ctx):
    c,db=ctx
    assert c.get('/api/mandi/crops').json()['total']==0
    assert db.query(Price).count()==0
    row(db,source_url='https://agmarknet.gov.in',source_name='hand-entered reference')
    assert c.get('/api/mandi/crops').json()['total']==0
    assert AgmarknetPriceImporter(db).import_benchmarks()['status']=='not_imported'

def test_latest_series_varieties_pagination_category_and_true_change(ctx):
    c,db=ctx
    row(db,modal_price=100,arrival_date=india_today()-timedelta(days=2))
    latest=row(db)
    row(db,variety='Second variety',modal_price=180)
    row(db,commodity='Tomato',variety='Local',modal_price=110)
    result=c.get('/api/mandi/crops?category=Cereals&limit=1&sort_by=modal_price&sort_order=asc').json()
    assert result['total']==2 and len(result['crops'])==1
    item=result['crops'][0]
    assert item['id']==latest.id and item['change_percent']==50 and item['trend']=='up'
    result=c.get('/api/mandi/crops?commodity=Wheat&variety=Second%20variety').json()
    assert result['crops'][0]['change_percent'] is None
    assert result['crops'][0]['arrival_tonnes'] is None

def test_history_never_falls_back_or_combines_markets(ctx):
    c,db=ctx
    row(db,arrival_date=india_today()-timedelta(days=1));row(db)
    row(db,market_center='Other mandi',modal_price=190)
    ambiguous=c.get('/api/mandi/history?commodity=Wheat').json()
    assert not ambiguous['available'] and not ambiguous['observations']
    missing=c.get('/api/mandi/history?commodity=Wheat&market=Unknown').json()
    assert not missing['available']
    selected=c.get('/api/mandi/history',params={'commodity':'Wheat','market':'Test mandi','variety':'Test variety','state':'Test state','district':'Test district'}).json()
    assert selected['records_count']==2 and selected['available_intervals']==[7,30,90,365]
    assert len({o['date'] for o in selected['observations']})==2


def test_latest_report_date_describes_filtered_results(ctx):
    c, db = ctx
    old_date = india_today()-timedelta(days=30)
    row(db, commodity='Wheat', arrival_date=old_date)
    row(db, commodity='Tomato')
    assert c.get('/api/mandi/crops?commodity=Wheat').json()['latest_reported_date'] == old_date.isoformat()
    assert c.get('/api/mandi/crops?commodity=Absent').json()['latest_reported_date'] is None

def test_invalid_range_and_missing_location(ctx):
    c,_=ctx
    assert c.get('/api/mandi/crops?min_price=200&max_price=100').status_code==422
    assert c.get('/api/mandi/crops?sort_by=nearest').status_code==422
    assert c.get('/api/mandi/crops?from_date=2026-02-01&to_date=2026-01-01').status_code==422


def test_discovery_applies_all_visible_filters(ctx):
    c, db = ctx
    target = row(db, market_center='Selected mandi')
    row(db, market_center='Other mandi', modal_price=190)
    row(db, commodity='Tomato', market_center='Vegetable mandi')
    params = dict(search='Selected', commodity='Wheat', variety='Test variety',
                  state='Test state', district='Test district', market='Selected mandi',
                  category='Cereals', min_price=140, max_price=160,
                  from_date=india_today().isoformat(), to_date=india_today().isoformat())
    result = c.get('/api/mandi/markets', params=params).json()
    assert result['total'] == 1
    assert [r['id'] for r in result['markets'][0]['observations']] == [target.id]
    for key, value in dict(search='absent', variety='absent', market='absent',
                           category='Fruits', min_price=155, max_price=145,
                           from_date=(india_today()+timedelta(days=1)).isoformat()).items():
        changed = {**params, key: value}
        if key == 'from_date': changed.pop('to_date')
        assert c.get('/api/mandi/markets', params=changed).json()['total'] == 0


@pytest.mark.parametrize('query', ['min_price=200&max_price=100', 'max_distance=10',
                                  'latitude=nan', 'max_distance=5001',
                                  'from_date=2026-02-01&to_date=2026-01-01'])
def test_discovery_rejects_invalid_filters(ctx, query):
    assert ctx[0].get('/api/mandi/markets?' + query).status_code == 422


def test_comparison_rejects_overflow_and_reports_mixed_dates(ctx):
    c, db = ctx
    a = row(db)
    b = row(db, market_center='Older mandi', arrival_date=india_today()-timedelta(days=1))
    costs = lambda r: dict(observation_id=r.id, transport_cost=0, loading_cost=0, market_charges=0, other_expenses=0)
    payload = dict(quantity_quintals=20, markets=[costs(a), costs(b)])
    assert c.post('/api/mandi/compare', json=payload).json()['mixed_reporting_dates'] is True
    payload['markets'][0]['expected_price'] = 1e308
    assert c.post('/api/mandi/compare', json=payload).status_code == 422

def test_comparison_requires_equivalent_variety_and_explicit_costs(ctx):
    c,db=ctx
    a=row(db);b=row(db,market_center='Other mandi',modal_price=180)
    costs=lambda id,transport:{'observation_id':id,'transport_cost':transport,'loading_cost':10,'market_charges':20,'other_expenses':0}
    p={'quantity_quintals':20,'markets':[costs(a.id,100),costs(b.id,1000)]}
    result=c.post('/api/mandi/compare',json=p).json()
    assert result['best_observation_id']==a.id
    assert result['comparisons'][0]['net_earnings']==2870
    assert result['comparisons'][0]['distance_km'] is None
    b.variety='Different';db.commit()
    assert c.post('/api/mandi/compare',json=p).status_code==422
    p['markets'][0].pop('transport_cost')
    assert c.post('/api/mandi/compare',json=p).status_code==422

def test_assistant_limits_to_same_date_variety_and_never_forecasts(ctx):
    c,db=ctx
    row(db);row(db,market_center='Old high value',modal_price=190,arrival_date=india_today()-timedelta(days=30))
    result=c.get('/api/mandi/assistant',params={'commodity':'Wheat','variety':'Test variety'}).json()
    assert result['mode']=='data_summary' and result['forecast'] is None
    assert result['best_observation']['mandi']=='Test mandi'
    assert not c.get('/api/mandi/assistant?commodity=Wheat').json()['has_data']
    assert not c.get('/api/mandi/assistant?commodity=Wheat&state=Unknown&variety=Test%20variety').json()['has_data']

@pytest.mark.parametrize('changes',[{'arrival_date':'bad'},{'arrival_date':(india_today()+timedelta(days=1)).isoformat()},
                                  {'modal_price':'nan'},{'min_price':'200','modal_price':'150'},{'district':''}])
def test_import_rejects_invalid_observations(changes):
    raw={'commodity':'Wheat','variety':'Test','state':'Test','district':'Test','market':'Test',
         'arrival_date':india_today().strftime('%d/%m/%Y'),'min_price':'100','modal_price':'150','max_price':'200'}
    raw.update(changes)
    with pytest.raises(ValueError):normalize_row(raw)

def test_refresh_requires_admin(ctx):
    assert ctx[0].post('/api/mandi/refresh').status_code==401

def test_no_key_never_imports_and_does_not_invent_today(ctx,monkeypatch):
    from core.config import settings
    c,db=ctx
    monkeypatch.setattr(settings,'DATA_GOV_API_KEY','');monkeypatch.delenv('DATA_GOV_API_KEY',raising=False)
    result=asyncio.run(AgmarknetPriceImporter(db).fetch_live_api())
    assert result['status']=='not_configured' and db.query(Price).count()==0

def test_ingest_preserves_two_varieties_and_history_and_deduplicates(ctx):
    _,db=ctx;importer=AgmarknetPriceImporter(db);job=importer.create_job()
    raw={'commodity':'Soyabean','variety':'Test A','state':'Test state','district':'Test district','market':'Test mandi',
         'arrival_date':india_today().strftime('%d/%m/%Y'),'min_price':'100','modal_price':'150','max_price':'200'}
    a=normalize_row(raw);importer._store(a,job);importer._store(a,job)
    importer._store(normalize_row({**raw,'variety':'Test B'}),job)
    importer._store(normalize_row({**raw,'arrival_date':(india_today()-timedelta(days=2)).isoformat()}),job)
    db.commit()
    assert db.query(Price).count()==3
    assert {r.commodity for r in db.query(Price).all()}=={'Soybean'}
