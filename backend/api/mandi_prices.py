"""Price discovery over authenticated-source observations, never seeded examples."""
from datetime import date, timedelta
import math
from typing import Optional
from urllib.parse import quote

from fastapi import APIRouter, Depends, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict
from sqlalchemy import or_, func
from sqlalchemy.orm import Session

from api.auth import require_admin
from db.session import get_db
from db.models import MarketPriceRecord as Price
from services.mandi_prices import (AGMARKNET_URL, trusted_prices, latest_prices, exact_filters,
    previous_observations, identity, iso_timestamp, directory, market_location, india_today, get_category)
from services.marketplace_import.agmarknet_importer import AgmarknetPriceImporter

router = APIRouter()
DISCLAIMER = "Reported wholesale observations, not offers or guaranteed sale prices. Confirm grade, terms and current availability locally."

def serialize(row, prior=None, locations=None, latitude=None, longitude=None):
    change = round((row.modal_price-prior.modal_price)/prior.modal_price*100, 2) if prior and prior.modal_price else None
    age = (india_today()-row.arrival_date).days
    return {"id":row.id, "name":row.commodity, "commodity":row.commodity, "variety":row.variety,
        "price":row.modal_price, "min_price":row.min_price, "max_price":row.max_price, "modal_price":row.modal_price,
        "unit":"per quintal", "price_unit":"INR/quintal", "currency":"INR", "mandi":row.market_center,
        "market":row.market_center, "state":row.state, "district":row.district, "category":get_category(row.commodity),
        "arrival_date":row.arrival_date.isoformat(), "arrival_quantity":row.arrival_quantity, "arrival_unit":row.arrival_unit,
        "arrival_tonnes":row.arrival_quantity if (row.arrival_unit or "").casefold() in ("tonnes", "tonne") else None,
        "change_percent":change, "trend":("up" if change>0 else "down" if change<0 else "stable") if change is not None else None,
        "previous_date":prior.arrival_date.isoformat() if prior else None, "is_stale":age>2,
        "freshness":"today" if age==0 else "historical", "stale_warning":f"Latest report is {age} days old." if age>2 else None,
        "source_name":row.source_name, "source_url":row.source_url, "retrieved_at":iso_timestamp(row.data_retrieval_timestamp),
        "data_label":"Reported AGMARKNET observation", **market_location(row,locations or {},latitude,longitude)}

def base_filters(db, commodity=None, variety=None, state=None, district=None, market=None, search=None, category=None):
    q=exact_filters(latest_prices(db), commodity=commodity, variety=variety, state=state, district=district, market_center=market)
    if search and search.strip():
        # Escape wildcard tokens: search is text, not a SQL LIKE expression.
        value="%"+search.strip().replace("\\","\\\\").replace("%",r"\%").replace("_",r"\_")+"%"
        q=q.filter(or_(*[getattr(Price,k).ilike(value, escape="\\") for k in ("commodity","variety","market_center","state","district")]))
    if category and category.casefold()!="all":
        names=[v[0] for v in trusted_prices(db).with_entities(Price.commodity).distinct().all() if get_category(v[0]).casefold()==category.casefold()]
        q=q.filter(Price.commodity.in_(names))
    return q

def facets_for(db,state=None,district=None,commodity=None):
    allq=latest_prices(db)
    scoped=exact_filters(allq,state=state,district=district,commodity=commodity)
    def vals(q,col):return [x[0] for x in q.with_entities(col).filter(col.isnot(None),col!="").distinct().order_by(col).all()]
    crops=vals(allq,Price.commodity)
    return {"commodities":crops,"states":vals(allq,Price.state),
        "districts":vals(exact_filters(allq,state=state),Price.district),
        "markets":vals(scoped,Price.market_center),"varieties":vals(exact_filters(allq,commodity=commodity),Price.variety),
        "categories":sorted(set(get_category(c) for c in crops))}


def observation_ranges(query, from_date, to_date, min_price, max_price):
    """Keep discovery and price cards on the same date/price filter semantics."""
    if from_date and to_date and from_date > to_date:
        raise HTTPException(422, "Start date must precede end date")
    if min_price is not None and max_price is not None and min_price > max_price:
        raise HTTPException(422, "Minimum price exceeds maximum")
    if from_date: query = query.filter(Price.arrival_date >= from_date)
    if to_date: query = query.filter(Price.arrival_date <= to_date)
    if min_price is not None: query = query.filter(Price.modal_price >= min_price)
    if max_price is not None: query = query.filter(Price.modal_price <= max_price)
    return query

@router.get("/facets")
def facets(state:Optional[str]=None,district:Optional[str]=None,commodity:Optional[str]=None,db:Session=Depends(get_db)):
    return facets_for(db,state,district,commodity)

@router.get("/crops")
def crops(commodity:Optional[str]=None,variety:Optional[str]=None,state:Optional[str]=None,district:Optional[str]=None,
          market:Optional[str]=None,search:Optional[str]=Query(None,max_length=150),category:Optional[str]=None,
          from_date:Optional[date]=None,to_date:Optional[date]=None,min_price:Optional[float]=Query(None,ge=0,allow_inf_nan=False),
          max_price:Optional[float]=Query(None,ge=0,allow_inf_nan=False),
          sort_by:str=Query("date",pattern="^(date|price|modal_price|max_price|name|arrival|nearest)$"),
          sort_order:str=Query("desc",pattern="^(asc|desc)$"),page:int=Query(1,ge=1),limit:int=Query(24,ge=1,le=200),
          latitude:Optional[float]=Query(None,ge=-90,le=90,allow_inf_nan=False),longitude:Optional[float]=Query(None,ge=-180,le=180,allow_inf_nan=False),
          max_distance:Optional[float]=Query(None,gt=0,le=5000,allow_inf_nan=False),db:Session=Depends(get_db)):
    if (sort_by=="nearest" or max_distance is not None) and (latitude is None or longitude is None):raise HTTPException(422,"Location coordinates are required for distance filtering")
    q=base_filters(db,commodity,variety,state,district,market,search,category)
    q=observation_ranges(q,from_date,to_date,min_price,max_price)
    sort_col={"date":Price.arrival_date,"price":Price.modal_price,"modal_price":Price.modal_price,"max_price":Price.max_price,"name":Price.commodity,"arrival":Price.arrival_quantity}.get(sort_by,Price.arrival_date)
    q=q.order_by(sort_col.asc() if sort_order=="asc" else sort_col.desc(),Price.id.desc())
    latest=q.order_by(None).with_entities(func.max(Price.arrival_date),func.max(Price.data_retrieval_timestamp)).first()
    locations=directory()
    if sort_by=="nearest" or max_distance is not None:
        rows=q.all()
        distances={r.id:market_location(r,locations,latitude,longitude)["distance_km"] for r in rows}
        if max_distance is not None:rows=[r for r in rows if distances[r.id] is not None and distances[r.id]<=max_distance]
        if sort_by=="nearest":rows.sort(key=lambda r:distances[r.id] if distances[r.id] is not None else float('inf'))
        latest=(max((r.arrival_date for r in rows),default=None),max((r.data_retrieval_timestamp for r in rows if r.data_retrieval_timestamp),default=None))
        total=len(rows);rows=rows[(page-1)*limit:page*limit]
    else:
        total=q.count();rows=q.offset((page-1)*limit).limit(limit).all()
    priors=previous_observations(db,rows)
    return {"crops":[serialize(r,priors.get(identity(r)),locations,latitude,longitude) for r in rows],"total":total,"page":page,"limit":limit,
        "facets":facets_for(db,state,district,commodity),"source":"AGMARKNET / data.gov.in", "source_license":"Government Open Data License - India",
        "provenance_url":AGMARKNET_URL,"availability":"available" if total else "unavailable",
        "latest_reported_date":latest[0].isoformat() if latest and latest[0] else None,
        "latest_retrieved_at":iso_timestamp(latest[1]) if latest else None,"disclaimer":DISCLAIMER,
        "coordinates_available":bool(locations),"message":None if total else "No eligible official observations match these filters. No example prices are substituted."}

@router.get("/crops/{crop_id}")
def crop(crop_id:int,db:Session=Depends(get_db)):
    r=trusted_prices(db).filter(Price.id==crop_id).first()
    if not r:raise HTTPException(404,"Official observation not found")
    prev=previous_observations(db,[r]).get(identity(r))
    return {"crop":serialize(r,prev,directory()),"source":r.source_name,"disclaimer":DISCLAIMER}

@router.get("/history")
@router.get("/historical-prices")
def history(commodity:str,variety:Optional[str]=None,state:Optional[str]=None,district:Optional[str]=None,
            market:Optional[str]=None,from_date:Optional[date]=None,to_date:Optional[date]=None,
            days:int=Query(30,ge=1,le=365),db:Session=Depends(get_db)):
    q=exact_filters(trusted_prices(db),commodity=commodity,variety=variety,state=state,district=district,market_center=market)
    allrows=q.order_by(Price.arrival_date.asc(),Price.data_retrieval_timestamp.asc(),Price.id.asc()).all()
    groups={identity(r) for r in allrows}
    base={"commodity":commodity,"variety":variety,"market":market,"state":state,"district":district,
          "source":"AGMARKNET / data.gov.in","source_url":AGMARKNET_URL,"price_unit":"INR/quintal","disclaimer":DISCLAIMER}
    if len(groups)>1:
        return {**base,"available":False,"records_count":0,"observations":[],"summary":None,"available_intervals":[],
                "message":"Select one exact variety, mandi, district and state to view a comparable historical series."}
    unique={r.arrival_date:r for r in allrows}
    latest=max(unique) if unique else india_today()
    intervals=[d for d in (7,30,90,365) if sum(x>=latest-timedelta(days=d-1) for x in unique)>=2]
    start=from_date or latest-timedelta(days=days-1);end=to_date or latest
    if start>end:raise HTTPException(422,"Start date must precede end date")
    rows=[r for d,r in sorted(unique.items()) if start<=d<=end]
    obs=[{"date":r.arrival_date.isoformat(),"min_price":r.min_price,"max_price":r.max_price,"modal_price":r.modal_price,
          "arrival_quantity":r.arrival_quantity,"arrival_unit":r.arrival_unit,"arrival_tonnes":r.arrival_quantity if r.arrival_unit=="Tonnes" else None,
          "retrieved_at":iso_timestamp(r.data_retrieval_timestamp),"source_url":r.source_url} for r in rows]
    summary=None
    if obs:
        vals=[x["modal_price"] for x in obs];change=round((vals[-1]-vals[0])/vals[0]*100,2) if len(vals)>1 else None
        summary={"highest_modal":max(vals),"lowest_modal":min(vals),"average_modal":round(sum(vals)/len(vals),2),
                 "latest_modal":vals[-1],"first_modal":vals[0],"change_percent":change,
                 "change_direction":("up" if change>0 else "down" if change<0 else "stable") if change is not None else None,
                 "from_date":obs[0]["date"],"to_date":obs[-1]["date"],"data_points":len(obs)}
    return {**base,"available":bool(obs),"observations":obs,"records_count":len(obs),"summary":summary,
            "available_intervals":intervals,"period_anchor":latest.isoformat() if unique else None,
            "message":None if obs else "No observations for this exact market and variety in the selected period."}

@router.get("/markets")
def markets(commodity:Optional[str]=None,variety:Optional[str]=None,state:Optional[str]=None,district:Optional[str]=None,
            market:Optional[str]=None,search:Optional[str]=Query(None,max_length=150),category:Optional[str]=None,
            from_date:Optional[date]=None,to_date:Optional[date]=None,
            min_price:Optional[float]=Query(None,ge=0,allow_inf_nan=False),max_price:Optional[float]=Query(None,ge=0,allow_inf_nan=False),
            latitude:Optional[float]=Query(None,ge=-90,le=90,allow_inf_nan=False),longitude:Optional[float]=Query(None,ge=-180,le=180,allow_inf_nan=False),
            max_distance:Optional[float]=Query(None,gt=0,le=5000,allow_inf_nan=False),db:Session=Depends(get_db)):
    if max_distance is not None and (latitude is None or longitude is None):
        raise HTTPException(422,"Select location for distance filtering")
    locations=directory();groups={}
    q=observation_ranges(base_filters(db,commodity,variety,state,district,market,search,category),from_date,to_date,min_price,max_price)
    for r in q.order_by(Price.arrival_date.desc()).all():
        key=(r.state,r.district,r.market_center)
        if key not in groups:
            loc=market_location(r,locations,latitude,longitude)
            groups[key]={"market":r.market_center,"mandi":r.market_center,"state":r.state,"district":r.district,
                         "latest_reported_date":r.arrival_date.isoformat(),"commodities":[],"observations":[],**loc}
        groups[key]["commodities"].append(r.commodity)
        groups[key]["observations"].append(serialize(r,locations=locations,latitude=latitude,longitude=longitude))
    items=list(groups.values())
    for item in items:item["commodities"]=sorted(set(item["commodities"]))
    if max_distance is not None:
        if latitude is None or longitude is None:raise HTTPException(422,"Select location for distance filtering")
        items=[m for m in items if m["distance_km"] is not None and m["distance_km"]<=max_distance]
    items.sort(key=lambda m:(m["distance_km"] is None,m["distance_km"] or 0,m["market"]))
    return {"markets":items,"total":len(items),"coordinates_available":any(m["latitude"] is not None for m in items),
            "message":"Distances are straight-line estimates, not road routes. Markets without verified coordinates remain unlocated."}

@router.get("/assistant")
@router.get("/ai-advisory")
def assistant(commodity:str,variety:Optional[str]=None,state:Optional[str]=None,district:Optional[str]=None,
              language:str="en",db:Session=Depends(get_db)):
    rows=base_filters(db,commodity,variety,state,district).order_by(Price.modal_price.desc()).all()
    variants={r.variety for r in rows}
    if not rows or len(variants)>1 or not variety:
        message="Select a crop variety and location with available official observations; different varieties cannot be ranked together."
        if language=="hi":message="आधिकारिक भाव उपलब्ध हों तो फसल की किस्म और स्थान चुनें। अलग-अलग किस्मों की तुलना एक साथ नहीं की जा सकती।"
        return {"has_data":False,"mode":"data_summary","message":message,"observations":[],"forecast":None}
    latest=max(r.arrival_date for r in rows)
    same_day=[r for r in rows if r.arrival_date==latest]
    best=max(same_day,key=lambda r:r.modal_price)
    message=f"For {commodity} ({variety}), the highest reported modal price in the selected records dated {latest.isoformat()} is INR {best.modal_price:g}/quintal at {best.market_center}, {best.district}, {best.state}. Enter your transport and other costs to compare estimated net earnings. This is not a future-price prediction or a purchase offer."
    if language=="hi":message=f"{commodity} ({variety}) के {latest.isoformat()} के चुने गए रिकॉर्ड में सबसे अधिक मॉडल भाव {best.market_center}, {best.district}, {best.state} में ₹{best.modal_price:g}/क्विंटल है। अनुमानित शुद्ध आय की तुलना के लिए अपना परिवहन और अन्य खर्च भरें। यह भविष्यवाणी या खरीद प्रस्ताव नहीं है।"
    return {"has_data":True,"mode":"data_summary","commodity":commodity,"variety":variety,"message":message,
            "summary_hindi_or_local":message,"best_observation":serialize(best),"observations":[serialize(r) for r in same_day[:10]],
            "comparison_date":latest.isoformat(),"forecast":None,"is_stale":(india_today()-latest).days>2,"source":AGMARKNET_URL}

@router.post("/refresh",dependencies=[Depends(require_admin)])
async def refresh(limit:int=Query(200,ge=1,le=1000),db:Session=Depends(get_db)):
    result=await AgmarknetPriceImporter(db).fetch_live_api(limit)
    return {"status":result["status"],"result":result}

@router.get("/health")
def health(db:Session=Depends(get_db)):
    from core.config import settings
    latest=trusted_prices(db).order_by(Price.arrival_date.desc()).first()
    return {"status":"ok" if latest else "unavailable","api_key_configured":bool(settings.DATA_GOV_API_KEY),
            "total_benchmark_records":trusted_prices(db).count(),"latest_arrival_date":latest.arrival_date.isoformat() if latest else None,
            "data_source":AGMARKNET_URL}

class ComparisonCosts(BaseModel):
    model_config=ConfigDict(allow_inf_nan=False)
    observation_id:int=Field(gt=0)
    expected_price:Optional[float]=Field(None,gt=0)
    transport_cost:float=Field(...,ge=0)
    loading_cost:float=Field(...,ge=0)
    market_charges:float=Field(...,ge=0)
    other_expenses:float=Field(...,ge=0)

class ComparisonRequest(BaseModel):
    model_config=ConfigDict(allow_inf_nan=False)
    quantity_quintals:float=Field(...,gt=0,le=1000000)
    markets:list[ComparisonCosts]=Field(...,min_length=1,max_length=8)

@router.post("/compare")
def compare(payload:ComparisonRequest,db:Session=Depends(get_db)):
    ids=[m.observation_id for m in payload.markets]
    if len(ids)!=len(set(ids)):raise HTTPException(422,"Choose each observation only once")
    rows={r.id:r for r in trusted_prices(db).filter(Price.id.in_(ids)).all()}
    if len(rows)!=len(ids):raise HTTPException(422,"One or more official observations are unavailable")
    if len({(r.commodity.casefold(),(r.variety or '').casefold()) for r in rows.values()})!=1:raise HTTPException(422,"Compare only the same crop and variety in compatible units")
    if any(not r.variety for r in rows.values()):raise HTTPException(422,"Unknown varieties cannot be compared as equivalent")
    results=[]
    for costs in payload.markets:
        row=rows[costs.observation_id];price=costs.expected_price if costs.expected_price is not None else row.modal_price
        gross=round(price*payload.quantity_quintals,2)
        expenses=round(costs.transport_cost+costs.loading_cost+costs.market_charges+costs.other_expenses,2)
        if not all(math.isfinite(v) for v in (gross, expenses, gross-expenses)):
            raise HTTPException(422,"Amounts are too large to calculate safely")
        results.append({**serialize(row),"expected_price":price,"gross_revenue":gross,"total_expenses":expenses,
                        "net_earnings":round(gross-expenses,2),"costs":costs.model_dump(),"is_estimate":True})
    results.sort(key=lambda x:x['net_earnings'],reverse=True)
    return {"comparisons":results,"best_observation_id":results[0]["id"],"quantity_quintals":payload.quantity_quintals,
            "mixed_reporting_dates":len({r.arrival_date for r in rows.values()})>1,"disclaimer":"All earnings are estimates using farmer-entered costs and expected prices. Report dates may differ; no guaranteed buyer or sale."}
