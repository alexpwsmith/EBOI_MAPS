# Installing libraries for visualisation
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as mpatches
import geopandas as gpd
import pandas as pd
# pygmt stuff here
import pygmt
from pygmt.params import Axis, Frame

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

GVP = pd.read_csv(
    "Data/GVP_modified.csv"
)

print("Completed!")
#############################################################################################################
GALAPAGOS = [-92,-89,-1.5, 0.75]

N_ANDES = [-79, -78, -1.75, 1]

S_ANDES = []

CAMPI_FLEGREI = []

JAPAN = []

NZ = []














############################################################################################################
fig = pygmt.Figure()

fig.coast(region= N_ANDES,
          shorelines=True,
          land="lightgreen",
          water="lightblue",
          frame=False,
          projection="M10c",
          )

fig.plot(
    data=Asc,
    fill="red",
    transparency=50
)    ### plotting ascending track

fig.plot(
    data=Desc,
    fill="blue",
    transparency=50
)  ### plotting descending track

fig.plot(
    data=Both,
    fill = "green",
    transparency=50
) ### plotting combined tracks

fig.plot(
    x=GVP["Longitude"],
    y=GVP["Latitude"],
    style="t0.1c",
    fill = "darkred"
)  # plotting of GVP volcanoes

fig.text(
    x=GVP["Longitude"],
    y=GVP["Latitude"],
    text=GVP["Volcano Name"],
    font="4p,Helvetica,black",
    justify="LM",
    offset="0.15c/0c",
)

fig.basemap(
    region= N_ANDES,
    projection="M10c",
    frame=Frame(
        axes="WSrt",
        xaxis=Axis(annot=1, tick=0.5, label="Longitude"),
        yaxis=Axis(annot=0.5, tick=0.25, label="Latitude"),
    ),
)

fig.show()