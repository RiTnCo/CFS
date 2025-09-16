import settings
import glob
import sys
from yaspin import yaspin
import time
import random
import os
import pandas as pd
sys.path.append('./src')
import plotting
import processing

scenario = "DCFC_closest_highway"

df = processing.load_afdc("DCFC_closest_highway")

df_dist = processing.dist_matrix_afdc(scenario)

nearest_cluster_df = processing.nearest_cluster_afdc(scenario, df, df_dist)
closests_cluster_along_route_df = processing.closests_cluster_along_route_afdc(scenario, df, df_dist)
closests_cluster_along_route_constraint_df = processing.closests_cluster_along_route_constraint_afdc(scenario, df, df_dist, 50)

approach_dict = {"nearest_station": nearest_cluster_df, "closest_station_along_route": closests_cluster_along_route_df, "closest_station_along_route_constraint":closests_cluster_along_route_constraint_df}

scenario_summary = processing.summarize_approaches_afdc(approach_dict, scenario)
summary_list = []
summary_list.append(scenario_summary)

try:
    os.mkdir(settings.OUTPUT_PATH+"/"+scenario)
    os.mkdir(settings.PLOT_PATH+"/"+scenario)
except:
    pass
#Save files if intended
if settings.file:
    df.to_csv(settings.OUTPUT_PATH+"/"+scenario+"/"+scenario+"_processed.csv")

# Plot outputs if intended
if settings.plot:
    plotting.map(scenario, df, show = True, outfile = True)
    plotting.approach_comparison_boxplot(scenario, approach_dict, show = True, outfile = True)
    
    for key, value in approach_dict.items():
        df = value
        name = scenario+"/"+key
        try:
            os.mkdir(settings.OUTPUT_PATH+"/"+name)
            os.mkdir(settings.PLOT_PATH+"/"+name)
        except:
            pass
        plotting.hist_dist(name, df, show = True, outfile = True)
        plotting.boxplot_dist(name, df, show = True, outfile = True)
        if "route" in name:
            plotting.count_route(name, df, show = True, outfile = True)
        else:
            pass
if settings.file:
    summary_df = pd.concat(summary_list)
    summary_df.to_csv(settings.OUTPUT_PATH+"/summary.csv", index = False)
#     sp.write(f"> scenario {scenario} complete [{round(time.time()-t0,2)} seconds]")
#     sp.ok("✔")