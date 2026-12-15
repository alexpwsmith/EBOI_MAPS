# Installing libraries for visualisation
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as mpatches
import geopandas as gpd
# pygmt stuff here
import pygmt
from pygmt.params import Frame, Axis

# importing important EFOI files for visualisation 

print("impporting files for visualisation...")
Asc = gpd.read_file(
    "Outputs/Frame/Ascending_Range_Overlap.gpkg"
)

Desc = gpd.read_file(
    "Outputs/Frame/Descending_Range_Overlap.gpkg"
)

Both = gpd.read_file(
    "Outputs/Frame/Final_Overlap.gpkg"
)

GVP = gpd.read_file(
    "Data/GVP_modified.csv"
)

print("Completed!")

fig = pygmt.Figure()

fig.coast(region=[-92,-89, -1.5 , 0.75],
          shorelines=True,
          land="lightgreen",
          water="lightblue",
          frame = Frame(
             axes = "WSrt",
            xaxis = Axis(label = "Longitude"),
            yaxis = Axis(label = "Lattitude")
          ),
          projection="M10c",
          
          )

fig.plot(data=Asc, fill="red", transparency=50)    ### plotting ascending track
fig.plot(data=Desc, fill="blue", transparency=50)  ### plotting descending track
fig.plot(data=Both, fill = "green", transparency=50) ### plotting combined tracks
fig.plot(x = GVP["Longitude"], y = GVP["Latitude"], style = "x", fill = "darkred")
fig.show()