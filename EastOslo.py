# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 17:27:31 2026

@author: johan
"""

#Overwriting
minlat=59.90000
maxlat=59.95000
minlon=10.75000
maxlon=10.80000


minlon=min(p1[1],p2[1],p3[1],p4[1])
maxlon=max(p1[1],p2[1],p3[1],p4[1])



deltalat=maxlat-minlat
deltalon=maxlon-minlon

steps=10
lon_stepsize=deltalat/steps
lat_stepsize=deltalon/steps

ResList2=[]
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
        response = requests.get(url, params=params, headers=headers)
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
        ResList2.append(df)
        
big_df2 = pd.concat(ResList2, ignore_index=True)

gdf2 = gpd.GeoDataFrame(
    big_df2,
    geometry=gpd.points_from_xy(big_df["longitude"], big_df["latitude"]),
    crs="EPSG:4326"  # WGS84 (lat/lon)
)


m = gdf2.explore(
    column="price",          # color by price
    cmap="viridis",
    tooltip=["address", "price", "sqm"],
    legend=True
)

m.save("Oslo2.html")