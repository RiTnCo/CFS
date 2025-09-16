from pathlib import Path
import glob

# Paths
INPUT_PATH = [
    "C:/Users/fyang/OneDrive - NREL/EVI-RT_AK/Kestrel_AK_STEP03/2040_Baseline_AK_STEP03-50mile_test"
]
OUTPUT_PATH = "C:/Users/fyang/Desktop/EVI-RoadTrip/CFS/Alaska_Results"
PLOT_PATH = "C:/Users/fyang/Desktop/EVI-RoadTrip/CFS/Alaska_Results"

# Requires three input files in shapefile path: State highway file, county highway file, and state file
SHAPEFILE_PATH = "C:/Users/fyang/Desktop/EVI-RoadTrip/CFS/shapefile"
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

