import settings
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
# import seaborn as sns
import folium
import matplotlib.pyplot as plt
import geopandas as gpd
import sys
import seaborn as sns
from random import randint
sys.path.append('../')
import settings
import processing

def map(plot_path, scenario, df, show = True, outfile = False):
    """ Produces map of charging stations color-coded by route they are closest to"""
        
    colors = []
    for i in range(df["Route_ID"].nunique()):
        colors.append('#%06X' % randint(0, 0xFFFFFF))
    color_map = pd.DataFrame({"Route_ID": df["Route_ID"].unique(), "color":colors})
    color_map = color_map.set_index("Route_ID")
    color_map = color_map.rename_axis(None, axis=1)

    map = folium.Map(location=[df.station_lat.median(), df.station_lon.median()], zoom_start=5, control_scale=True)
    for index, row in df.iterrows():
        iframe = folium.IFrame(f'Peak Charge Event: {str(row["Route_ID"])}')
        popup = folium.Popup(iframe, min_width=150, max_width=150)
        folium.CircleMarker([row["station_lat"], row["station_lon"]],radius=1, color = color_map.loc[row["Route_ID"], 'color'], popup=popup).add_to(map)
    if show:
        map
    if outfile:
        map.save(plot_path +"/"+ scenario + "_map.html")
    plt.close()
                               
                                   
def hist_dist(plot_path, name, df, show = True, outfile = False):
    key = name.split("/")[1]
    x_max = 100
    plt.hist(df.dist_miles, bins = 50, 
             # range=(0, x_max)
            )
    plt.xlabel("miles")
    plt.ylabel("number of stations")
    # plt.xlim(0,x_max)
    if outfile:
       plt.savefig(plot_path + "/"+key+"_dist_histogram.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def boxplot_dist(plot_path, name, df, show = True, outfile = False):
    key = name.split("/")[1]
    ax = plt.boxplot(df.dist_miles)
    # plt.ylim([0,35])
    plt.tick_params(
                    labelbottom = False, bottom = False)
    plt.ylabel("miles")
    
    if outfile:
       plt.savefig(plot_path + "/"+key+"_dist_boxplot.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()
    
def hist_failed(plot_path, scenario, df, show = True, outfile = False):
    plt.hist(df.sessions_failed, bins = 50)
    plt.xlabel("number of sessions")
    plt.ylabel("number of stations")
    # plt.xlim([0,35])
    if outfile:
       plt.savefig(plot_path +"/"+ scenario + "_sessions_histogram.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def hist_demand(plot_path, name, df, show = True, outfile = False):
    key = name.split("/")[1]
    plt.hist(df.demand_increase_alt_station, bins = 50, 
             range=(0, 3000)
            )
    plt.xlabel("demand increase [%]")
    plt.ylabel("number of stations")
    plt.xlim(0,3000)
    if outfile:
       plt.savefig(plot_path+"/"+key+"_demand_hist.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def hist_peak_demand(plot_path, name, df, show = True, outfile = False):
    key = name.split("/")[1]
    plt.hist(df.peak_demand_increase_alt_station, bins = 50)
    plt.xlim(0,1500)
    plt.xlabel("peak demand increase [%]")
    plt.ylabel("number of stations")
    if outfile:
       plt.savefig(plot_path+"/"+key+"_peak_demand_hist.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def count_route(plot_path, name, df, show = True, outfile = False):
    key = name.split("/")[1]
    counts = df.groupby("same_route").Cluster_ID.count().reset_index()
    plt.bar(list(counts.same_route), list(counts.Cluster_ID))
    plt.xticks(counts.same_route, counts.same_route)
    plt.xlabel("Nearest station on same route (True/False)")
    if outfile:
       plt.savefig(plot_path + "/"+key+"_route_counts.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def approach_comparison(plot_path, scenario, scenario_summary, show = True, outfile = False):
    x = scenario_summary.Approach
    y = scenario_summary["Mean distance to alternative"]
    y1 = scenario_summary["Mean demand increase"]
    
    
    fig, ax1 = plt.subplots()
    
    ax2 = ax1.twinx()
    ax1.bar(x, y)
    ax2.plot(x, y1, 'o-', color="red" )
    
    # ax1.set_xlabel("Approach")
    ax1.set_xticklabels(x,rotation = 60)
    ax1.set_ylabel('Distance to closest station (miles)', color='g')
    ax2.set_ylabel('Relative Demand Increase (%)', color='b')
    # ax2.set_ylim(300,500)
    if outfile:
       plt.savefig(plot_path +"/"+ scenario + "_scenario_comparison.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()
        
def approach_comparison_error(plot_path, scenario, scenario_summary, show = True, outfile = False):
    x = scenario_summary.Approach
    y = scenario_summary["Mean distance to alternative"]
    y1 = scenario_summary["Mean demand increase"]
    error = scenario_summary["Std Error distance to alternative"]
    
    fig, ax1 = plt.subplots()
    
    ax2 = ax1.twinx()
    ax1.bar(x, y)
    ax1.errorbar(x, y, yerr=error, fmt=".", color="black")                
    ax2.plot(x, y1, 'o-', color="red" )
    
    # ax1.set_xlabel("Approach")
    ax1.set_xticklabels(x,rotation = 60)
    ax1.set_ylabel('Distance to closest station (miles)', color='b')
    ax2.set_ylabel('Relative Demand Increase (%)', color='r')
    # ax2.set_ylim(300,500)
    if outfile:
       plt.savefig(plot_path +"/"+ scenario + "_scenario_comparison_error.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def approach_comparison_boxplot(plot_path, scenario, approach_dict, show = True, outfile = False):
    df_list = []
    for key,value in approach_dict.items():
        df_temp = value
        df_temp["approach"] = key
        df_list.append(df_temp)
    df = pd.concat(df_list)
    # error = [aluminum_std, copper_std, steel_std]
    sns.boxplot(x="approach", y="dist_miles", data=df, showfliers = False)
    plt.xticks(rotation=70)
    plt.xlabel("")
    if outfile:
       plt.savefig(plot_path +"/"+ scenario + "_scenario_comparison_boxplot.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()

def demand_increase_comparison(plot_path, scenario, scenario_summary, show = True, outfile = False):
    width = 0.4
    X_axis = np.arange(len(scenario_summary))
    plt.bar(X_axis - 0.2, scenario_summary["Mean demand increase"], label = "Avg. demand increase", width = width)
    plt.bar(X_axis + 0.2, scenario_summary["Mean peak demand increase"], label = "Avg. peak demand increase", width = width)
    plt.legend()
    plt.xticks(X_axis, scenario_summary.Approach, rotation = 60)
    if outfile:
       plt.savefig(plot_path +"/"+ scenario + "_approach_comparison_demand.png", dpi=300, bbox_inches='tight')
    if show:
        plt.show()
    plt.close()
                           
