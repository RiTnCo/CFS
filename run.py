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
import shutil

def main():
    start = time.time()
    for input_path in  settings.INPUT_PATH:
        if settings.scenarios == "all":
            scenarios = glob.glob(input_path + "/ChargingStationStats_*.csv")
            print(scenarios)
        else:
            scenarios = settings.scenarios
    #         scenarios = [input_path +"/ChargingStationStats_"+ s for s in mylist]
            
        scenarios = [ x for x in scenarios if "N_Vehicle" not in x ]
        print(scenarios)
        
        if "mile" in input_path.split("-")[-1]:
            density = input_path.split("-")[-1]
            print(f"Density {density}")
        else:
            density = ''
        
        print(f"found {len(scenarios)} EVI-RoadTrip scenarios")
        
        with yaspin(text="analyzing scenarios...", color="cyan") as sp:
            for scenario in scenarios:
                t0 = time.time()
                scenario = 'ChargingStationStats_'+scenario.replace('.csv', '').split("/")[-1].split(".")[0].replace('ChargingStationStats_', '')
                scenario_name = scenario.replace('ChargingStationStats_', '')
                print(scenario)
                #Create scenario subfolders if they don't exist yet
                output_path = settings.OUTPUT_PATH+"/"+scenario_name
                plot_path = settings.PLOT_PATH+"/"+scenario_name
                output_shapefile_path = output_path+"/shapefile"
                for path in [output_path, output_shapefile_path, plot_path]:
                    try:
                        os.mkdir(path)
                    except:
                        pass
                
                print(scenario, input_path)
                df_dict = processing.load_roadtrip_results(scenario, input_path) # load dictionary with dataframe
                
                for key, df in df_dict.items():
                    if len(df_dict) > 1:
                        scenario = scenario_name
                        output_path = settings.OUTPUT_PATH+"/"+scenario_name+"/"+key
                        plot_path = settings.PLOT_PATH+"/"+scenario_name+"/"+key
                        scenario = scenario_name+"_"+key
                        weights =  "_"+str(round(settings.w_1,2)) + "events_" + str(round(settings.w_2,2)) +"dist_alt_"+ str(round(settings.w_3,2))+"num_alt"
                        scenario = scenario + weights
                        for path in [output_path, plot_path]:
                            try:
                                os.mkdir(path)
                            except:
                                pass
                    else:
                        pass
                    df_dist = processing.dist_matrix(df)
                    
    #                 nearest_cluster_df = processing.nearest_cluster(scenario, df, df_dist)
    #                 closests_cluster_along_route_df = processing.closests_cluster_along_route(scenario, df, df_dist)
                    cluster_metrics_df = processing.cluster_metrics(scenario, df, df_dist, 50)
                    if settings.file:
                        cluster_metrics_df.to_csv(output_path+"/"+scenario+"_"+density+"_cluster_cfs.csv", index = False)
                        events, total_load = processing.highway_profiles(scenario_name, cluster_metrics_df, input_path)
                        events.to_csv(output_path+"/"+scenario+"_"+density+"_highway_events.csv", index = False)
                        total_load.to_csv(output_path+"/"+scenario+"_"+density+"_highway_load.csv", index = False)
                        
                        # events_state, total_load_state = processing.state_profiles(scenario_name, cluster_metrics_df)
                        # events_state.to_csv(output_path+"/"+scenario+"_"+density+"_state_events.csv", index = False)
                        # total_load_state.to_csv(output_path+"/"+scenario+"_"+density+"_state_load.csv", index = False)
                        
                        # Export the GeoPandas DataFrame to a shapefile
                        if "county" in scenario:
                            shapefile_path = output_shapefile_path+"/cfs_county_"+scenario_name+weights+"_"+density
                            processing.compute_county_highway_cfs(scenario_name, cluster_metrics_df).to_csv(
                        shapefile_path+".csv", index= False) 
                        else:
                            shapefile_path = output_shapefile_path+"/cfs_state_"+scenario_name+weights+"_"+density
                            processing.compute_state_highway_cfs(scenario_name, cluster_metrics_df).to_csv(
                        shapefile_path+".csv", index= False)

    #                 # Create dictionary with all the different cofi approach results
    #                 approach_dict = {"nearest_station": nearest_cluster_df, "closest_station_along_route": closests_cluster_along_route_df, "closest_station_along_route_constraint":cluster_metrics_df} 
        
    #                 scenario_summary = processing.summarize_approaches(approach_dict, scenario)
    #                 summary_list = []
    #                 summary_list.append(scenario_summary)
    #                 #Save files if intended
    #                 if settings.file:
    #                     df.to_csv(output_path+"_processed.csv")
        
    #                 # Plot outputs if intended
    #                 if settings.plot:
    #                     plotting.hist_failed(plot_path, scenario, nearest_cluster_df, show = True, outfile = True)
    #                     plotting.map(plot_path, scenario, df, show = True, outfile = True)
    #                     plotting.approach_comparison(plot_path, scenario, scenario_summary, show = True, outfile = True)
    #                     plotting.approach_comparison_error(plot_path, scenario, scenario_summary, show = True, outfile = True)
    #                     plotting.approach_comparison_boxplot(plot_path, scenario, approach_dict, show = True, outfile = True)
    #                     plotting.demand_increase_comparison(plot_path, scenario, scenario_summary, show = True, outfile = True)
    #                     for k, value in approach_dict.items():
    #                         df = value
    #                         name = scenario+"/"+k
    #                         try:
    #                             os.mkdir(output_path+"/"+name)
    #                             os.mkdir(plot_path+"/"+name)
    #                         except:
    #                             pass
    #                         plotting.hist_dist(plot_path, name, df, show = True, outfile = True)
    #                         plotting.boxplot_dist(plot_path, name, df, show = True, outfile = True)
    #                         plotting.hist_demand(plot_path, name, df, show = True, outfile = True)
    #                         plotting.hist_peak_demand(plot_path, name, df, show = True, outfile = True)
    #                         if "route" in name:
    #                             plotting.count_route(plot_path, name, df, show = True, outfile = True)
    #                         else:
    #                             pass
    #                 if settings.file:
    #                     summary_df = pd.concat(summary_list)
    #                     summary_df.to_csv(output_path+"/"+scenario+"_summary.csv", index = False)
                    sp.write(f"> scenario {scenario} complete [{round(time.time()-t0,2)} seconds]")
                    sp.ok("✔")
    print(f"> Computation complete [{round(time.time()-start,2)} seconds]")
if __name__ == "__main__":
    main()