# Installing libraries for visualisation
import matplotlib.pyplot as plt
import numpy as np
import matplotlib.patches as mpatches
import geopandas as gpd
# pygmt stuff here
import pygmt
from pygmt.params import Frame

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

print("Completed!")

fig = pygmt.Figure()

fig.coast(region=[-92,-89, -1.5 , 0.75],
          shorelines=True,
          land="lightgreen",
          water="lightblue",
          frame = True
        #   projection="M10c"
          )

fig.show()



# fig, ax = plt.subplots(figsize = (12, 6))

# Asc.plot(
#     ax = ax,
#     facecolor = "red",
#     edgecolor = "none"
# )

# Desc.plot(
#     ax = ax, 
#     facecolor = "blue",
#     edgecolor = "none"
# )

# Both.plot(
#     ax=ax,
#     facecolor = "green",
#     edgecolor = "none"
# )

# plt.xlabel("Longitude")
# plt.ylabel("Lattitude")
# ###### defining region to zoom on e.g. galapagos xlim is -94 - -87 y lim is -4 - 3

# plt.xlim(-94, -87)
# plt.ylim(-4, 3)

# legend_handles = [
#     mpatches.Patch(color = "red", label = "Ascending"),
#     mpatches.Patch(color = "blue", label = "Descending"),
#     mpatches.Patch(color = "green", label = "Combined")
# ]

# plt.legend(handles = legend_handles)

# plt.show()