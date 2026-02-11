# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 14:43:30 2026

@author: johan
"""

#Screen datapoints from 


#https://www.finn.no/map/podium-resource/content/api/search/realestate/SEARCH_ID_REALESTATE_HOMES?include_filters=false&bbox=10.7137248584%2C59.9170253345%2C10.7140781812%2C59.9172069958
#https://www.finn.no/map/podium-resource/content/api/search/realestate/SEARCH_ID_REALESTATE_LETTINGS?include_filters=false&bbox=10.7583568164%2C59.9156520435%2C10.7587101392%2C59.9158337048

import requests
import pandas as pd
import numpy as np
# The same URL you shared, with unencoded commas
url_buy = "https://www.finn.no/map/podium-resource/content/api/search/realestate/SEARCH_ID_REALESTATE_HOMES"
url_rent="https://www.finn.no/map/podium-resource/content/api/search/realestate/SEARCH_ID_REALESTATE_LETTINGS"
params = {
    "include_filters": "false",
    "bbox": "10.7137248584,59.9170253345,10.7140781812,59.9172069958"
}

headers = {
    "User-Agent": "Mozilla/5.0",
    "Accept": "application/json"
}

# 1) Fetch
response = requests.get(url_buy, params=params, headers=headers)
response.raise_for_status()  # errors raise exception

data = response.json()

# 2) Parse listings
results = []

for item in data.get("docs", []):
    coords = item.get("coordinates", {})
    price = item.get("price_total", {})
    area = item.get("area_range", {})

    results.append({
        "id": item.get("id"),
        "address": item.get("location"),
        "latitude": coords.get("lat"),
        "longitude": coords.get("lon"),
        "price": price.get("amount"),
        "currency": price.get("currency_code"),
        "sqm": area.get("size_from") or area.get("size_to")
    })

# 3) Put into DataFrame
df = pd.DataFrame(results)
print(df)

#Defining geographical boundary box
minlat=59.89000
maxlat=59.96000
minlon=10.50000
maxlon=10.85000

deltalat=maxlat-minlat
deltalon=maxlon-minlon

steps=20
lon_stepsize=deltalon/steps
lat_stepsize=deltalat/steps

ResList=[]
for latstep in range(0,steps):
    for lonstep in range(0,steps):
        print(latstep,lonstep)
        a1=minlon+lonstep*lon_stepsize
        a2=minlat+latstep*lat_stepsize
        a3=minlon+(lonstep+1)*lon_stepsize
        a4=minlat+(latstep+1)*lat_stepsize
        
        bbox = ",".join(f"{v:.10f}" for v in (a1, a2, a3, a4))
        
        params = {
            "include_filters": "false",
            "bbox": bbox
        }
        # 1) Fetch
        response = requests.get(url_buy, params=params, headers=headers)
        response.raise_for_status()  # errors raise exception
        data = response.json()
        # 2) Parse listings
        results = []
        for item in data.get("docs", []):
            coords = item.get("coordinates", {})
            price = item.get("price_total", {})
            area = item.get("area_range", {})
        
            results.append({
                "id": item.get("id"),
                "address": item.get("location"),
                "latitude": coords.get("lat"),
                "longitude": coords.get("lon"),
                "price": price.get("amount"),
                "currency": price.get("currency_code"),
                "sqm": area.get("size_from") or area.get("size_to")
            })
        # 3) Put into DataFrame
        df = pd.DataFrame(results)
        ResList.append(df)

big_df = pd.concat(ResList, ignore_index=True)

from shapely.geometry import Point
import geopandas as gpd
import folium

df_clean = big_df.dropna()

print(len(big_df)-len(df_clean)," out of ",len(big_df)," rows removed due to containing nan values")

df_2 = df_clean.loc[df_clean["sqm"] >= 20].copy()

print(len(df_clean)-len(df_2)," out of ",len(df_clean)," rows removed due to sqm below 20")

df_2["price_per_sqm"]=df_2["price"] / df_clean["sqm"]

gdf_buy = gpd.GeoDataFrame(
    df_2,
    geometry=gpd.points_from_xy(df_2["longitude"], df_2["latitude"]),
    crs="EPSG:4326"  # WGS84 (lat/lon)
)

m = gdf_buy.explore(
    column="price",          # color by price
    cmap="viridis",
    tooltip=["address", "price", "sqm"],
    legend=True
)

m.save("Oslo.html")

big_df.to_excel(
    "big_df.xlsx",
    index=False,
    float_format="%.10f"
)

#Getting renting

RentList=[]
for latstep in range(0,steps):
    for lonstep in range(0,steps):
        print(latstep,lonstep)
        a1=minlon+lonstep*lon_stepsize
        a2=minlat+latstep*lat_stepsize
        a3=minlon+(lonstep+1)*lon_stepsize
        a4=minlat+(latstep+1)*lat_stepsize
        
        bbox = ",".join(f"{v:.10f}" for v in (a1, a2, a3, a4))
        
        params = {
            "include_filters": "false",
            "bbox": bbox
        }
        # 1) Fetch
        response = requests.get(url_rent, params=params, headers=headers)
        response.raise_for_status()  # errors raise exception
        data = response.json()
        # 2) Parse listings
        results = []
        for item in data.get("docs", []):
            coords = item.get("coordinates", {})
            price = item.get("price_total", {})
            area = item.get("area_range", {})
            description = item.get("property_type_description")
        
            results.append({
                "id": item.get("id"),
                "address": item.get("location"),
                "latitude": coords.get("lat"),
                "longitude": coords.get("lon"),
                "price": price.get("amount"),
                "currency": price.get("currency_code"),
                "sqm": area.get("size_from") or area.get("size_to"),
                "description": description
                
            })
        # 3) Put into DataFrame
        df = pd.DataFrame(results)
        RentList.append(df)

big_df_rent = pd.concat(RentList, ignore_index=True)
big_df_rent.to_excel(
    "big_df_rent.xlsx",
    index=False,
    float_format="%.10f"
)

df_rent_clean=big_df_rent.dropna()
print(len(big_df_rent)-len(df_rent_clean)," out of ",len(big_df_rent)," rows removed due to containing nan values")

df_rent_2 = df_rent_clean.loc[df_rent_clean["sqm"] >= 20].copy()
print(len(df_rent_clean)-len(df_rent_2)," out of ",len(df_rent_clean)," rows removed due to sqm below 20")

df_rent_2["price_per_sqm"]=df_rent_2["price"] / df_rent_2["sqm"]

df_rent_2["description"].value_counts()
print("removing Rom i bofellesskap and Garasje/Parkering")

df_rent_2 = df_rent_2.loc[
    ~df_rent_2["description"].isin([
        "Rom i bofellesskap",
        "Rom i bofelleskap",
        "Garasje/Parkering"
    ])
].copy()

df_rent_2["description"].value_counts()

gdf_rent = gpd.GeoDataFrame(
    df_rent_2,
    geometry=gpd.points_from_xy(df_rent_2["longitude"], df_rent_2["latitude"]),
    crs="EPSG:4326"  # WGS84 (lat/lon)
)

m2 = gdf_rent.explore(
    column="price",          # color by price
    cmap="viridis",
    tooltip=["address", "price", "sqm","price_per_sqm"],
    legend=True
)

m2.save("Oslo_rent.html")

from folium.plugins import HeatMap

m3 = folium.Map(
    location=[gdf_rent.geometry.y.mean(), gdf_rent.geometry.x.mean()],
    zoom_start=12,
    tiles="cartodbpositron"
)

heat_data = [
    [row.latitude, row.longitude, row.price_per_sqm]
    for _, row in gdf_rent.iterrows()
]

HeatMap(
    heat_data,
    radius=35,      # larger = smoother
    blur=30,
    max_zoom=13,
    min_opacity=0.1   # lower = more transparent
).add_to(m3)

m3.save("Oslo_rent_heatmap.html")

######################
from shapely.geometry import box
gdf_m_rent = gdf_rent.to_crs(epsg=25833)

cell_size = 1200  # meters
xmin, ymin, xmax, ymax = gdf_m_rent.total_bounds
xs = np.arange(xmin, xmax, cell_size)
ys = np.arange(ymin, ymax, cell_size)
grid_cells = [
    box(x, y, x + cell_size, y + cell_size)
    for x in xs
    for y in ys
]
grid = gpd.GeoDataFrame(geometry=grid_cells, crs=gdf_m_rent.crs)

joined = gpd.sjoin(
    gdf_m_rent,
    grid,
    how="left",
    predicate="within"
)

grid["price_per_sqm"] = (
    joined
    .groupby("index_right")["price_per_sqm"]
    .median()   # median > mean for housing
)

grid_wgs84 = grid.to_crs(epsg=4326)

m = grid_wgs84.explore(
    column="price_per_sqm",
    cmap="viridis",
    legend=True,
    tooltip=False,
    style_kwds={
        "fillOpacity": 0.6,
        "weight": 0.2
    }
)

m.fit_bounds([[minlat, minlon], [maxlat, maxlon]])
m.save("Oslo_rent_grid_1200m.html")

#Buy
gdf_m_buy = gdf_buy.to_crs(epsg=25833)

cell_size = 1200  # meters
xmin, ymin, xmax, ymax = gdf_m_buy.total_bounds
xs = np.arange(xmin, xmax, cell_size)
ys = np.arange(ymin, ymax, cell_size)
grid_cells = [
    box(x, y, x + cell_size, y + cell_size)
    for x in xs
    for y in ys
]
grid = gpd.GeoDataFrame(geometry=grid_cells, crs=gdf_m_buy.crs)

joined = gpd.sjoin(
    gdf_m_buy,
    grid,
    how="left",
    predicate="within"
)

grid["price_per_sqm"] = (
    joined
    .groupby("index_right")["price_per_sqm"]
    .median()   # median > mean for housing
)

grid_wgs84 = grid.to_crs(epsg=4326)

m = grid_wgs84.explore(
    column="price_per_sqm",
    cmap="viridis",
    legend=True,
    tooltip=False,
    style_kwds={
        "fillOpacity": 0.6,
        "weight": 0.2
    }
)

m.fit_bounds([[minlat, minlon], [maxlat, maxlon]])
m.save("Oslo_buy_grid_1200m.html")

#histograms

#make my own territories, nonsquare polygon

