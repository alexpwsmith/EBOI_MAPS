##### importing libriaries for analysis and visualisation
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
import numpy as np
import rasterio 
from rasterio.enums import Resampling ##### Importing a resampling pkg as Geotiff is too large to display by itself
import pandas as pd
import geopandas as gpd
import xlrd
from shapely.geometry import Polygon, Point, MultiPolygon


######################################################################## CHANGE THIS IF WANT ALL FIGS
want_all_figs = "no"

######### OPENING AND READING LIBRARIES (GVP ETC) ###########################

##### Opening the NOAA 30 Arc Second ETOPO Landmask
print("Uploading NOAA 30 Arc Second Landmask")

with rasterio.open("/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Data/ETOPO_2022_v1_30s_N90W180_bed.tif") as src:
    elev = src.read(
        1, 
        out_shape=(
            src.height // 20,
            src.width // 20
        ), 
        resampling = Resampling.average
    )
    bounds = src.bounds

print("Successfully imported Landmask")

print("...")

print("Uploading Smithsonian GVP Holocene Volcano Database")

##### Reading the GVP Holocene Volcano list and appending colums from the databse into separate variables  
GVP = pd.read_csv(
    "/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Data/GVP_Volcano_List_Holocene_202611050902.csv",
    header = 1
    )
print("Successfully Imported GVP Volcano Database")
print("...")
print(GVP)

Volc_name = GVP["Volcano Name"]  ##### Defining the Name of a Volcano from GVP database
Volc_lat = GVP["Latitude"] ##### Defining Volcano lattitude from GVP database
Volc_long = GVP["Longitude"] ##### Defining Volcano longitude from database
Volc_LKE = GVP["Last Known Eruption"] ##### Defining the Last Known eruption of volcanoes from GVP database. 

print(Volc_LKE)


#### importing 'bursts' dataset cotining all the burst components for SAR images globally

print("Uploading burst dataset")
print("...")
bursts = gpd.read_file(
    "/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Data/burst-id-geometries-simple-0.18.0.geojson"
)
print("Successfully Imported burst dataset")
print(len(bursts))
print(list(bursts.columns))




##### REWRITING GVP DATABASE TO GET RID OF BCE AND CE FROM LKE COLUMNS ########################################################

original = GVP["Last Known Eruption"].copy()

GVP["Last Known Eruption"] = (
    original
    .str.extract(r"(\d+)")[0]
    .astype(float)
)

GVP.loc[original.str.contains("BCE", na=False),
        "Last Known Eruption"] *= -1

GVP.loc[original == "Unknown",
        "Last Known Eruption"] = np.nan

print("Contents of LKE Column now:", GVP["Last Known Eruption"])



######### CREATING FILE CONTAINING A CUTOFF NUMBER OF VOLCS FOR A PERIOD IN TIME (I.E. 2010)

Oldest_Volc_Erup = 2010

GVP_2010s = GVP[GVP["Last Known Eruption"]>= Oldest_Volc_Erup]

print(GVP_2010s["Last Known Eruption"])

GVP.to_csv("/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Data/GVP_modified.csv", index=False)





#################################################################### DEBUGGING INFORMATION

##### SOME DEBUGGING / INFO 

bursts = gpd.read_file(
    "/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Data/burst-id-geometries-simple-0.18.0.geojson"
    )

print("\nColumns:")
print(bursts.columns)

print("\nOrbit passes:")
print(bursts["orbit_pass"].unique())

print("\nOrbit counts:")
print(bursts["orbit_pass"].value_counts())

print("\nLand flag:")
print(bursts["is_land"].value_counts())

print("\nUnique burst IDs:")
print(bursts["burst_id_jpl"].nunique())

print("\nTotal bursts:")
print(len(bursts))

print(
    bursts["orbit_pass"].value_counts()
)

print(
    bursts["orbit_pass"].unique()
)

ascending = bursts[
    bursts["orbit_pass"] == "ASCENDING"
]

descending = bursts[
    bursts["orbit_pass"] == "DESCENDING"
]

print("No. of Ascending Bursts:", len(ascending))
print("No. of Descending Bursts:", len(descending))

land_bursts = bursts[
    bursts["is_land"] == 1
]

ascending_land = land_bursts[
    land_bursts["orbit_pass"] == "ASCENDING"     ###### calculating for ascending paths 
]

descending_land = land_bursts[
    land_bursts["orbit_pass"] == "DESCENDING"   ###### now for descending paths
]

print("No. of Ascending Land Bursts:", len(ascending_land))
print("No. of Descending Land Bursts:", len(descending_land))





#########################################################################################################

# FUNCTION FOR extending the land bursts 

##########################################################################################################

asc_m = ascending_land.to_crs("EPSG:6933")

def extend_polygon_axes(poly, long_ext=10000, short_ext=4000):

    if poly.is_empty:
        return poly

    # Handle MultiPolygons
    if poly.geom_type == "MultiPolygon":
        return MultiPolygon([
            extend_polygon_axes(part, long_ext, short_ext)
            for part in poly.geoms
        ])

    coords = np.asarray(poly.exterior.coords)[:-1, :2]

    if len(coords) != 4:
        return poly

    p1, p2, p3, p4 = coords

    # Adjacent edge vectors
    v1 = p2 - p1
    v2 = p4 - p1

    L1 = np.linalg.norm(v1)
    L2 = np.linalg.norm(v2)

    # Determine which edge is long and short
    if L1 >= L2:
        long_vec = v1 / L1
        short_vec = v2 / L2
    else:
        long_vec = v2 / L2
        short_vec = v1 / L1

    # Extend corners
    new_p1 = p1 - long_ext*long_vec - short_ext*short_vec
    new_p2 = p2 + long_ext*long_vec - short_ext*short_vec
    new_p3 = p3 + long_ext*long_vec + short_ext*short_vec
    new_p4 = p4 - long_ext*long_vec + short_ext*short_vec

    return Polygon([
        new_p1,
        new_p2,
        new_p3,
        new_p4
    ])

#################### RUNNING A TEST TO CHECK WORKS ON A SINGLE PARALLELOGRAM #######################################

# test = extend_polygon_axes(
#     asc_m.geometry.iloc[3],
#     long_ext=10000,
#     short_ext=4000
# )

# fig, ax = plt.subplots()

# gpd.GeoSeries([asc_m.geometry.iloc[3]]).plot(
#     ax=ax,
#     facecolor="none",
#     edgecolor="blue"
# )

# gpd.GeoSeries([test]).plot(
#     ax=ax,
#     facecolor="none",
#     edgecolor="red"
# )
# plt.title("Example of Single Extended Burst:")
# plt.show()

###############################################################################################################################

# FOR REST OF THE DATA PLOTTING AND CHECKING NOW  

###############################################################################################################################


########### for the ascending data
asc_m = ascending_land.to_crs("EPSG:6933").copy()

asc_ext = asc_m.copy()

asc_ext["geometry"] = asc_m.geometry.apply(
    lambda g: extend_polygon_axes(
        g,
        long_ext=10000,
        short_ext=4000
    )
)


######### for the descending direction 
desc_m = descending_land.to_crs("EPSG:6933").copy()

desc_ext = desc_m.copy()

desc_ext["geometry"] = desc_m.geometry.apply(
    lambda g: extend_polygon_axes(
        g,
        long_ext=10000,
        short_ext=4000
    )
)

####################### visualising the data
print("Plotting ascending and descending in easting/Northing")
print ("...")

if want_all_figs == "yes":


    fig, (ax1, ax2) = plt.subplots(
    1, 2,
    figsize=(16, 8)
    )

# ASCENDING
    asc_ext.plot(
        ax=ax1,
        facecolor = "none",
        edgecolor = "red",
        linewidth = 1
    )

    asc_m.plot(
        ax=ax1,
        facecolor = "none",
        edgecolor = "blue",
        linewidth = 1
    )

    ax1.set_title("Ascending Bursts (Meters)")
    ax1.set_xlim(-9.1e6, -8.4e6)
    ax1.set_ylim(-4e5, 4e5)

# DESCENDING
    desc_ext.plot(
        ax=ax2,
        facecolor = "none",
        edgecolor = "green",
        linewidth = 1
    )

    desc_m.plot(
        ax=ax2,
        facecolor = "none",
        edgecolor = "pink",
        linewidth = 1
    )

    ax2.set_title("Descending Bursts (Meters)")
    ax2.set_xlim(-9.1e6, -8.4e6)
    ax2.set_ylim(-4e5, 4e5)

    plt.tight_layout()
    plt.show()


########################## CONVERTING BACK INTO EPSG 4326 COORDINATE REFERENCE SYSTEM: 

print("Converting data back into EPSG:4326 Coordinate reference system")
print("...")

from pyproj import Transformer
from shapely.ops import transform

transformer = Transformer.from_crs(
"EPSG:6933",
"EPSG:4326",
always_xy=True
)

####### for ascending geometries
good_a_idx = []
bad_a_idx = []

for idx, geom in enumerate(asc_ext.geometry):

    try:
        transform(transformer.transform, geom)
        good_a_idx.append(idx)

    except Exception:
        bad_a_idx.append(idx)

print("Good ascending geometries:", len(good_a_idx))
print("Bad/discarded ascending geometries:", len(bad_a_idx))


asc_good = asc_ext.iloc[good_a_idx].copy()
asc_bad = asc_ext.iloc[bad_a_idx].copy()

ascending_extended = asc_good.to_crs("EPSG:4326")

####### for descending geometries

good_d_idx = []
bad_d_idx = []

for idx, geom in enumerate(desc_ext.geometry):

    try:
        transform(transformer.transform, geom)
        good_d_idx.append(idx)

    except Exception:
        bad_d_idx.append(idx)

print("Good descending geometries:", len(good_d_idx))
print("Bad/discarded edscending geometries:", len(bad_d_idx))


desc_good = desc_ext.iloc[good_d_idx].copy()
desc_bad = desc_ext.iloc[bad_d_idx].copy()

descending_extended = desc_good.to_crs("EPSG:4326")

print("...")
print("Coordinate reference system transforms complete")

###################### NOW PLOTTING THESE

print("Plotting ascending and descending in decimal degrees")
print ("...")

fig, (ax1, ax2) = plt.subplots(
    1, 2,
    figsize=(16, 8)
)

ascending_extended.plot(
    ax=ax1,
    facecolor = "none",
    edgecolor = "red",
    linewidth = 1
)

ascending_land.plot(
    ax = ax1,
    facecolor = "none",
    edgecolor = "blue",
    linewidth = 1
)

ax1.set_title("Ascending Bursts (Degrees)")
ax1.set_xlim(-94, -87)
ax1.set_ylim(-4, 3)


########### DESCENFDING TO PLOT
descending_extended.plot(
    ax=ax2,
    facecolor = "none",
    edgecolor = "green",
    linewidth = 1
)

descending_land.plot(
    ax = ax2,
    facecolor = "none",
    edgecolor = "pink",
    linewidth = 1
)

ax2.set_title("Descending Bursts (Degrees)")
ax2.set_xlim(-94, -87)
ax2.set_ylim(-4, 3)
plt.show()

########################################################################################################################################

# CALCULATING OVERLAPPING REGIONS 

########################################################################################################################################

print("Calculating overlapping regions")
print("...")

asc_bursts = ascending_extended.copy()

print(f"Number of bursts: {len(asc_bursts):,}")

# --------------------------------------------------
# Find candidate overlaps using spatial index
# --------------------------------------------------

left, right = asc_bursts.sindex.query(
    asc_bursts.geometry,
    predicate="intersects"
)

pairs = pd.DataFrame({
    "left": left,
    "right": right
})

# Remove self-pairs
pairs = pairs[
    pairs["left"] != pairs["right"]
]

# Remove duplicates (A-B vs B-A)
pairs = pairs[
    pairs["left"] < pairs["right"]
]

print(f"Candidate pairs: {len(pairs):,}")

# --------------------------------------------------
# Calculate actual overlap polygons
# --------------------------------------------------

asc_overlaps = []
failed = 0

for n, row in pairs.iterrows():

    if n % 10000 == 0:
        print(
            f"{n:,} / {len(pairs):,}"
        )

    geom1 = asc_bursts.geometry.iloc[
        row["left"]
    ]

    geom2 = asc_bursts.geometry.iloc[
        row["right"]
    ]

    try:

        inter = geom1.intersection(geom2)

        if (
            not inter.is_empty
            and inter.geom_type in (
                "Polygon",
                "MultiPolygon"
            )
            and inter.area > 0
        ):

            asc_overlaps.append(inter)

    except Exception:

        failed += 1
        continue

print(
    f"Overlap polygons: {len(asc_overlaps):,}"
)

print(
    f"Failed intersections: {failed:,}"
)

# --------------------------------------------------
# Create GeoDataFrame
# --------------------------------------------------

asc_overlap_gdf = gpd.GeoDataFrame(
    geometry=asc_overlaps,
    crs=asc_bursts.crs
)

print(
    f"Final overlap geometries: {len(asc_overlap_gdf):,}"
)


############# PLOTTING 
plt.imshow(
        land,
        cmap   = cmap,
        extent = [bounds.left, bounds.right, bounds.bottom, bounds.top],
        origin = "upper"
        )

plt.scatter(
            GVP_2010s["Longitude"],
            GVP_2010s["Latitude"],
            color="red",
            marker="^",
            s=1
            )
            
plt.xlabel("Longitude")
plt.ylabel("Latitude")

plt.title(
    "Ascending Geometric Burst Overlap Regions"
)
plt.xlim(-94,-87)
plt.ylim(-4,3)
plt.xlabel("Longitude")
plt.ylabel("Lattitude")
plt.show()

#########################################################################################################################################

# ExPORTING THESE FILE TO OUTPUTS FOLDER 

#########################################################################################################################################
print("Beginning to export files:")
print("...")
###### ascending
print("Exporting ascending bursts")
print("..")
ascending_land.to_file(
    "/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Outputs/Ascending_Bursts.gpkg",
    driver = "GPKG"
)
print("...")
print("Successfully exported Ascending Land!")

####### descending
print("Exporting descending bursts")
print("..")
descending_land.to_file(
    "/mnt/c/Users/wgws0511/Documents/Scripts/EBOI_MAPS/Outputs/Descending_Bursts.gpkg",
    driver = "GPKG"
)
print("...")
print("Successfully exported Descending Land!")







