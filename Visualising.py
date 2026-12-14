# Installing libraries for visualisation
import matplotlib.pyplot as plt
import numpy as np
# import pygmt
import geopandas as gpd

# importing important EFOI files for visualisation 

print("impporting files for visualisation...")
Asc = gpd.read_file(
    "C:/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Outputs/Frame/Ascending_Range_Overlap.gpkg"
)

Desc = gpd.read_file(
    "C:/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Outputs/Frame/Descending_Range_Overlap.gpkg"
)

Both = gpd.read_file(
    "C:/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Outputs/Frame/Final_Overlap.gpkg"
)

print("Completed!")


