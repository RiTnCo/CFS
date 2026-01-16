from pathlib import Path
import glob

# Paths
INPUT_PATH = [
    "/Users/timjonas/Library/CloudStorage/OneDrive-RevelTransit/CFS/data"
]
OUTPUT_PATH = "/Users/timjonas/Library/CloudStorage/OneDrive-RevelTransit/CFS/Results"
PLOT_PATH = "/Users/timjonas/Library/CloudStorage/OneDrive-RevelTransit/CFS/Plot"

# Requires three input files in shapefile path: State highway file, county highway file, and state file
SHAPEFILE_PATH = "C:/Users/fyang/Desktop/EVI-RoadTrip/CFS/shapefile"
MSA_SHAPEFILE = "/Users/timjonas/Library/CloudStorage/OneDrive-RevelTransit/shapefiles/MSA/tl_2020_us_cbsa.zip"
# define scenarios to run
## Can provide list of scenario names in (filenames w/o .csv) 
# -OR- 
## "all" simulates all scenario files 
## If not "all" requires entire path to the scenario regardless of the set input path
scenarios = ["C:/Users/fyang/OneDrive - NREL/EVI-RT_AK/Kestrel_AK_STEP03/2040_Baseline_AK_STEP03-50mile_test/ChargingStationStats_2040_Baseline_ATO.csv"]

# pre-processing step necessary to get stations' closest highway?
merge_highways = True

# produce plots?scan
plot = False

# produce tables?
file = True

#criticality factors. Have to equal. Weights for each factors.
w_1, w_2, w_3 = 1/3,1/3,1/3

# Distance Threshold Nearest Site in Miles
d_max = 3

