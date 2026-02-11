# -*- coding: utf-8 -*-
"""
Created on Thu Jan 29 09:41:21 2026

@author: johan
"""

import geopandas as gpd
import folium
import mapclassify
from matplotlib import pyplot as plt
import pandas as pd

file = gpd.read_file('comarea\ComArea_ACS14_f.shp')

file.head()

m = file.explore('Property_C')

from IPython.display import display
display(m)

m.save("map.html")


crime_gdf = file[['VlntCrRt','ComAreaID', 'geometry']].copy()

crime_gdfmap=crime_gdf.explore()

crime_gdfmap.save("1_variable_map.html")

one_region = crime_gdf[crime_gdf['ComAreaID'] == 1].copy()
m2 = one_region.explore()
m2.save("oneregion.html")

poly = one_region.geometry
poly2 = one_region.geometry.iloc[0]

from shapely.geometry import Polygon

# Coordinates roughly around Berlin (lon, lat)
berlin_poly = Polygon([
    (13.35, 52.50),
    (13.45, 52.50),
    (13.45, 52.55),
    (13.35, 52.55),
    (13.35, 52.50)  # last point = first point (closed)
])

new_row = gpd.GeoDataFrame([{
    'VlntCrRt': 0.22,
    'ComAreaID': 51,
    'geometry': berlin_poly
}], crs=file.crs)  # match the CRS of your original GeoDataFrame

two_region = gpd.GeoDataFrame(
    pd.concat([one_region, new_row], ignore_index=True),
    crs=file.crs
)
m3 = two_region.explore()
m3.save("tworegion.html")

from shapely.geometry import Point

# Shapely Point: (longitude, latitude)
berlin_point = Point(13.40, 52.52)

points_gdf = gpd.GeoDataFrame([{
    'Name': 'Berlin Center',
    'geometry': berlin_point,
    'Value': 100
}], crs='EPSG:4326')  # use same CRS as your map

points_gdf.explore(
    m=m3,  # pass existing map
    marker_type='circle',
    color='blue',
    tooltip=['Name','Value'],  # shows Value when hovering
)

m3.save("tworegion.html")



























