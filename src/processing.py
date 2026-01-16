import settings
import pandas as pd
import numpy as np
import geopandas as gpd
from scipy.spatial import distance_matrix
from math import sin, cos, sqrt, atan2, radians
from scipy.spatial.distance import pdist, squareform
import random
import sys
import matplotlib.pyplot as plt
sys.path.append('../')
from shapely.geometry import Point
import settings
# import pykrige.kriging_tools as kt
# from pykrige.ok import OrdinaryKriging
import glob


def read_highway_county():
    highway_zip = "zip:///"+settings.SHAPEFILE_PATH+"/county_highways.zip"
    highway_df =  gpd.read_file(highway_zip)
    highway_df = highway_df.to_crs(3857)
    highway_df["Route_Numb"] = ""
    try:
        highway_df["Route_ID"] = highway_df["unique_id"]
    except:
        highway_df["Route_ID"] = highway_df["Route_Name"]
    highway_df = highway_df[["Route_Name", "Route_Numb", 'Route_ID',  'STATEFP', 'COUNTYFP','geometry']]
    return highway_df

def read_highway_state():
    highway_zip = "zip:///"+settings.SHAPEFILE_PATH+"/state_highway.zip"
    highway_df =  gpd.read_file(highway_zip)
    highway_df = highway_df.to_crs(3857)
    highway_df["Route_Numb"] = ""
    highway_df["COUNTYFP"] = ""
    if "State_Code" not in highway_df.columns:
        highway_df["State_Code"] = "02"
    else:
        pass
    highway_df = highway_df.rename(columns = {"State_Code": "STATEFP"})
    try:
        highway_df["Route_ID"] = highway_df["unique_id"]
    except:
        highway_df["Route_ID"] = highway_df["Route_Name"]
    highway_df = highway_df[["Route_Name", "Route_Numb", 'Route_ID',  'STATEFP', 'COUNTYFP','geometry']]
    return highway_df

def merge_highways_county(scenario, path):
    highway_df = read_highway_county()
    if highway_df["STATEFP"][0] == "02":
        crs = 3338
    else:
        crs = 3857
    highway_df = highway_df.to_crs(crs)
    df = pd.read_csv(path +"/"+ scenario +".csv")
    gdf = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.station_lon, df.station_lat), crs=4326)
    gdf = gdf.to_crs(crs)
    df_n = gpd.sjoin_nearest(gdf, highway_df).drop(['index_right'], axis=1)
    df_n = df_n.rename(columns= {"STATEFP": "Route_STATEFP", "COUNTYFP": "Route_COUNTYFP"})
    zipfile_states = "zip:///"+settings.SHAPEFILE_PATH+"/cb_2018_us_state_500k.zip"
    state_df = gpd.read_file(zipfile_states)
    state_df = state_df.to_crs(df_n.crs)
    df = gpd.sjoin(df_n, state_df[["NAME", "geometry"]])
    df = df.to_crs(4326)
    return df

def merge_highways_state(scenario, path):
    highway_df = read_highway_state()
    if highway_df["STATEFP"][0] == "02":
        crs = 3338
    else:
        crs = 3857
    highway_df = highway_df.to_crs(crs)
    df = pd.read_csv(path +"/"+ scenario +".csv")
    gdf = gpd.GeoDataFrame(df, geometry=gpd.points_from_xy(df.station_lon, df.station_lat), crs=4326)
    gdf = gdf.to_crs(crs)
    df_n = gpd.sjoin_nearest(gdf, highway_df).drop(['index_right'], axis=1)
    df_n = df_n.rename(columns= {"STATEFP": "Route_STATEFP", "COUNTYFP": "Route_COUNTYFP"})
    zipfile_states = "zip:///"+settings.SHAPEFILE_PATH+"/cb_2018_us_state_500k.zip"
    state_df = gpd.read_file(zipfile_states)
    state_df = state_df.to_crs(df_n.crs)
    df = gpd.sjoin(df_n, state_df[["NAME", "geometry"]])
    df = df.to_crs(4326)
    return df

def station_to_state(df): #Merge stations to their respective state
    zipfile_states = "zip:///"+settings.SHAPEFILE_PATH+"/cb_2018_us_state_500k.zip"
    state_df = gpd.read_file(zipfile_states)
    state_df = state_df.to_crs(df.crs)
    df_merged = gpd.sjoin(df, state_df[["NAME", "geometry"]])
    return df_merged
    
def load_roadtrip_results(scenario, path):
    if settings.merge_highways:
        print("Merging closest highway to stations...")
        df1 = merge_highways_county(scenario, path)
        name1 = "county_highway"
        df2 = merge_highways_state(scenario, path)
        name2 = "state_highway"
        df_dict = {name1: df1,
                   name2: df2}  
    else:
        try:
            cols = ["cluster_ID",
                    "station_lon",
                    "station_lat",
                    "cluster_npts",
                    "avg_chg_load_kW",
                    "peak_chg_load_kW",
                    "peak_chg_events"]
            scenario_df = pd.read_csv(path +"/"+ scenario +".csv", 
                         usecols  = cols)
            scenario_df["Route_STATEFP"] = ""
            scenario_df["Route_COUNTYFP"] = ""
            zipfile = "zip:///"+settings.SHAPEFILE_PATH+"/"+scenario+".zip"
            route_df = gpd.read_file(zipfile)
            route_df = station_to_state(route_df)
            df = route_df[["cluster_ID","Route_ID", "Route_Name", "Route_Numb", "NAME"]].merge(scenario_df, on = "cluster_ID")
        except: #Alternative for new output from Cemal that already contains Route_ID and highway county in the output file
            try:
                cols = ["cluster_ID",
                        "station_lo",
                        "station_la",
                        "cluster_np",
                        "avg_chg_lo",
                        "peak_chg_l",
                        "peak_chg_e",
                       "STATEFP",
                        "COUNTYFP",
                        "Route_ID",
                        "Route_Name",
                        "Route_Numb"
                       ]
                scenario_df = pd.read_csv(path +"/"+ scenario +".csv",
                                          usecols  = cols)
                scenario_df = scenario_df.rename(columns = {
                    "station_lo": "station_lon", "station_la": "station_lat","cluster_np": "cluster_npts", "avg_chg_lo": "avg_chg_load_kW",
                    "peak_chg_l": "peak_chg_load_kW", "peak_chg_e": "peak_chg_events", "STATEFP": "Route_STATEFP", "COUNTYFP": "Route_COUNTYFP"}) #Rename column to match previous functions defined below
                scenario_df = gpd.GeoDataFrame(scenario_df, geometry = gpd.points_from_xy(scenario_df['station_lon'], scenario_df['station_lat']), crs = 'EPSG:4326') #Convert station df to gpd for spatial join
                df = station_to_state(scenario_df)
    
            except: #Load AFDC data if the dataset is AFDC and does not match the Output from RT
                print("Current DCFC stock as reported by AFDC (https://afdc.energy.gov/fuels/electricity_locations.html#/analyze?fuel=ELEC)")
                zipfile = "zip:///"+settings.SHAPEFILE_PATH+"/"+scenario+".zip"
                scenario_df = gpd.read_file(zipfile)
                scenario_df = scenario_df[['Station Na','City', 'State','ZIP', 'Latitude', 'Longitude', 'Route_Name', 'Route_Numb', 'unique_id', 'geometry']]
                scenario_df = scenario_df.rename(columns = {"unique_id":"Route_ID"})
                scenario_df["cluster_ID"] = scenario_df["Station Na"]
                scenario_df["station_lon"] = scenario_df["Longitude"]
                scenario_df["station_lat"] = scenario_df["Latitude"]
                scenario_df = scenario_df.drop_duplicates(subset = "Station Na", keep = 'last')
                scenario_df["Route_STATEFP"] = ""
                scenario_df["Route_COUNTYFP"] = ""
                scenario_df = kriging(scenario_df)
                scenario_df = gpd.GeoDataFrame(scenario_df, geometry=scenario_df.geometry)
                df = station_to_state(scenario_df)
        df_dict = {scenario: df1}
    for key, dataframe in df_dict.items():
        df_dict[key] = uniform_df(dataframe)
    return df_dict

def uniform_df(df):
    df["Route_ID"] = df["Route_ID"].fillna(df.Route_Name)
    df["Route_ID"] = df["Route_ID"].fillna(df.Route_Numb)
    df = df.drop_duplicates(subset = "cluster_ID", keep = 'last')
    df = df.rename(columns = {"NAME": "state"})
    df["event_percentage_of_state_sum"] = df.apply(lambda x: x["cluster_npts"]/(df[df["state"] == x["state"]]["cluster_npts"].sum()), axis = 1)
    df["event_percentage_of_state_mean"] = df.apply(lambda x: x["cluster_npts"]/(df[df["state"] == x["state"]]["cluster_npts"].mean()), axis = 1)
    df['events_norm'] = df.apply(
    lambda x: 1 if (df[df["state"] == x["state"]]["cluster_npts"].max() - df[df["state"] == x["state"]]["cluster_npts"].min()) == 0
    else (x["cluster_npts"] - df[df["state"] == x["state"]]["cluster_npts"].min()) / (df[df["state"] == x["state"]]["cluster_npts"].max() - df[df["state"] == x["state"]]["cluster_npts"].min()),
    axis=1
    )
    df['events_norm'] = df['events_norm'].fillna(1)
    geometry = gpd.points_from_xy(df.station_lon, df.station_lat)
    df = gpd.GeoDataFrame(df, geometry=geometry)
    return df

def kriging(estimated_data): #Kriging to estimate station demand for AFDC data which does not report actual usage data
    observed_df = load_roadtrip_results("ChargingStationStats_2030_High_TPM")
    for i in ["cluster_npts", "avg_chg_load_kW","peak_chg_load_kW","peak_chg_events"]:
        OK = OrdinaryKriging(observed_df["station_lon"], observed_df["station_lat"], observed_df[i], 
                         variogram_model='exponential', coordinates_type = 'geographic', verbose = True, enable_plotting = True)
        zstar, ss = OK.execute("points", estimated_data["station_lon"], estimated_data["station_lat"])
        #Plot porosity
        cax = plt.scatter(observed_df["station_lon"], observed_df["station_lat"], c = observed_df[i])
        cbar = plt.colorbar(cax, fraction = 0.1)
        plt.title("Measured Porosity")
        plt.savefig(settings.PLOT_PATH +"/"+ "DCFC_closest_highway" +"/"+ "DCFC_closest_highway" +"_"+i+ "_porosity_obs.png")
        plt.close()
        #Plot estimated porosity
        cax = plt.scatter(estimated_data["station_lon"], estimated_data["station_lat"], c = zstar)
        cbar = plt.colorbar(cax, fraction = 0.01)
        plt.scatter(observed_df["station_lon"], observed_df["station_lat"], c = 'k', marker = '.')
        plt.title('Porosity estimate')
        plt.savefig(settings.PLOT_PATH +"/"+ "DCFC_closest_highway" +"/"+ "DCFC_closest_highway" +"_"+i+ "_porosity_est.png")
        plt.close()
        # Plot uncertainty of estimates
        cax = plt.scatter(estimated_data["station_lon"], estimated_data["station_lat"], c =  np.sqrt(ss))
        cbar = plt.colorbar(cax)
        plt.scatter(observed_df["station_lon"], observed_df["station_lat"], c = 'k', marker = '.')
        plt.title('Porosity standard deviation')
        plt.savefig(settings.PLOT_PATH +"/"+ "DCFC_closest_highway" +"/"+ "DCFC_closest_highway" +"_"+i+ "_porosity_sd.png")
        plt.close()

        estimated_data[i] = zstar
    return estimated_data
    

def dist(x, y):
    """Function to compute the distance between two points x, y"""
    lat1 = radians(x[0])
    lon1 = radians(x[1])
    lat2 = radians(y[0])
    lon2 = radians(y[1])
    R = 3958.0
    dlon = lon2 - lon1
    dlat = lat2 - lat1
    a = sin(dlat / 2) ** 2 + cos(lat1) * cos(lat2) * sin(dlon / 2) ** 2
    c = 2 * atan2(sqrt(a), sqrt(1 - a))
    distance = R * c
    return round(distance, 4)


def dist_matrix(df):
    df_dist = df[["cluster_ID","station_lon","station_lat"]].set_index("cluster_ID")
    df_matrix = pd.DataFrame(distance_matrix(df_dist.values, df_dist.values), index=df_dist.index, columns=df_dist.index)
    distances = pdist(df_dist.values, metric=dist)
    df_matrix = pd.DataFrame(squareform(distances), columns=list(df_dist.index), index=df_dist.index)
    
    return df_matrix

def nearest_cluster(scenario, df, df_matrix):
    results = pd.DataFrame(columns = ["Cluster_ID","nearest_Cluster", "dist_miles","n_clusters_within_range", "events_norm","sessions_failed","n_sessions_nearest_station", "demand_increase_alt_station", "peak_sessions_failed", "peak_n_sessions_nearest_station", "peak_demand_increase_alt_station"])
    dist_max = 50
    for col in df_matrix.columns:
        Cluster_ID = col
        nearest_cluster = df_matrix.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
        distance = df_matrix.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
        n_alt_clusters_within_x = len(df_matrix.drop([col])[col][df_matrix.drop([col])[col]<dist_max])
        events_norm = df[df['cluster_ID']==col]["events_norm"].values[0] #NMax-miin normalized number of events by state
        sessions_failed = df[df['cluster_ID']==col]["cluster_npts"].values[0]
        n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["cluster_npts"].values[0]
        demand_increase_alt_station = (((sessions_failed+n_sessions_nearest_station)/n_sessions_nearest_station)-1)*100
        peak_sessions_failed = df[df['cluster_ID']==col]["peak_chg_events"].values[0]
        peak_n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["peak_chg_events"].values[0]
        peak_demand_increase_alt_station = (((peak_sessions_failed+peak_n_sessions_nearest_station)/peak_n_sessions_nearest_station)-1)*100
        
        results.loc[len(results)] = [Cluster_ID, nearest_cluster, distance, n_alt_clusters_within_x, sessions_failed,n_sessions_nearest_station,demand_increase_alt_station, peak_sessions_failed, peak_n_sessions_nearest_station, peak_demand_increase_alt_station]
    results["detour_miles"] = results["dist_miles"]*2
    return results


def closests_cluster_along_route(scenario, df, df_matrix):
    results_2_1 = pd.DataFrame(columns = ["Cluster_ID","nearest_Cluster", "dist_miles","n_clusters_within_range","sessions_failed","n_sessions_nearest_station", "demand_increase_alt_station","peak_sessions_failed", "peak_n_sessions_nearest_station", "peak_demand_increase_alt_station", "Route_ID", "same_route"])
    dist_max = 50
    
    for col in df_matrix.columns:
        Cluster_ID = col
        Route_ID = df.loc[df.cluster_ID == col, "Route_ID"].values[0]
        #Pull list of clusters along the same Route
        #Add flag for same route (True or False)
        cluster_list = df[df.Route_ID==Route_ID]["cluster_ID"]
        if len(cluster_list) > 1:
            df_temp = df_matrix.loc[cluster_list,cluster_list]
            same_route_flag = True
        else:
            df_temp = df_matrix
            same_route_flag = False
        nearest_cluster = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
        distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
        n_alt_clusters_within_x = len(df_temp.drop([col])[col][df_temp.drop([col])[col]<dist_max])
        sessions_failed = df[df['cluster_ID']==col]["cluster_npts"].values[0]
        n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["cluster_npts"].values[0]
        demand_increase_alt_station = (((sessions_failed+n_sessions_nearest_station)/n_sessions_nearest_station)-1)*100
        peak_sessions_failed = df[df['cluster_ID']==col]["peak_chg_events"].values[0]
        peak_n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["peak_chg_events"].values[0]
        peak_demand_increase_alt_station = (((peak_sessions_failed+peak_n_sessions_nearest_station)/peak_n_sessions_nearest_station)-1)*100
        results_2_1.loc[len(results_2_1)] = [Cluster_ID, nearest_cluster, distance,n_alt_clusters_within_x,sessions_failed,n_sessions_nearest_station,demand_increase_alt_station,peak_sessions_failed, peak_n_sessions_nearest_station, peak_demand_increase_alt_station, Route_ID, same_route_flag]
    return results_2_1


def closests_cluster_along_route_constraint(scenario, df, df_matrix, max_dist):
    max_distance = max_dist
    dist_max = 50
    results_2_2 = pd.DataFrame(columns = ["Cluster_ID", "station_lon", "station_lat", "state", "nearest_Cluster", "dist_miles","n_clusters_within_range","sessions_failed","n_sessions_nearest_station", "demand_increase_alt_station","peak_sessions_failed", "peak_n_sessions_nearest_station", "peak_demand_increase_alt_station", "Route_ID", "same_route", "Route_STATEFP", "Route_COUNTYFP", "events_norm"])
    for col in df_matrix.columns:
        Cluster_ID = col
        Route_ID = df.loc[df.cluster_ID == col, "Route_ID"].values[0]
        #Pull list of clusters along the same Route
        #Add flag for same route (True or False)
        cluster_list = df[df.Route_ID==Route_ID]["cluster_ID"]
        if len(cluster_list) > 1:
            df_temp = df_matrix.loc[cluster_list,cluster_list]
            same_route_flag = True
        else:
            df_temp = df_matrix
            same_route_flag = False
        nearest_cluster = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
        distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
        # distance_corridor = df_temp[col].sum()
        sessions_failed = df[df['cluster_ID']==col]["cluster_npts"].values[0]
        state_fips = df[df['cluster_ID']==col]["Route_STATEFP"].values[0] #Based on highway section
        county_fips = df[df['cluster_ID']==col]["Route_COUNTYFP"].values[0] #Based on highway section
        state = df[df['cluster_ID']==col]["state"].values[0]
        station_lon = df[df['cluster_ID']==col]["station_lon"].values[0]
        station_lat = df[df['cluster_ID']==col]["station_lat"].values[0]
        # x_state_sum = df[df['cluster_ID']==col]["event_percentage_of_state_sum"].values[0]
        # x_state_mean = df[df['cluster_ID']==col]["event_percentage_of_state_mean"].values[0]
        events_norm = df[df['cluster_ID']==col]["events_norm"].values[0] #NMax-miin normalized number of events by state
        # session_failed_corridor = df[df["Route_ID"]==df[df['cluster_ID']==col]["Route_ID"].values[0]]["cluster_npts"].sum()
        
        n_alt_clusters_within_x = len(df_temp.drop([col])[col][df_temp.drop([col])[col]<dist_max])
        n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["cluster_npts"].values[0]
        demand_increase_alt_station = (((sessions_failed+n_sessions_nearest_station)/n_sessions_nearest_station)-1)*100
        peak_sessions_failed = df[df['cluster_ID']==col]["peak_chg_events"].values[0]
        peak_n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["peak_chg_events"].values[0]
        peak_demand_increase_alt_station = (((peak_sessions_failed+peak_n_sessions_nearest_station)/peak_n_sessions_nearest_station)-1)*100
        
        #Added constraint in case nearest cluster along route is too far away
        if same_route_flag == True and distance > max_distance:
            df_temp = df_matrix
            new_distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
            if new_distance < distance:
                distance = new_distance
                same_route_flag = False
                nearest_cluster = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
                new_distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
                n_alt_clusters_within_x_2 = len(df_temp.drop([col])[col][df_temp.drop([col])[col]<dist_max])
                n_alt_clusters_within_x = n_alt_clusters_within_x + n_alt_clusters_within_x_2
                sessions_failed = df[df['cluster_ID']==col]["cluster_npts"].values[0]
                n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["cluster_npts"].values[0]
                demand_increase_alt_station = (((sessions_failed+n_sessions_nearest_station)/n_sessions_nearest_station)-1)*100
                peak_sessions_failed = df[df['cluster_ID']==col]["peak_chg_events"].values[0]
                peak_n_sessions_nearest_station = df[df['cluster_ID']==nearest_cluster]["peak_chg_events"].values[0]
                peak_demand_increase_alt_station = (((peak_sessions_failed+peak_n_sessions_nearest_station)/peak_n_sessions_nearest_station)-1)*100
            else:
                pass
        else:
            pass
        
        results_2_2.loc[len(results_2_2)] = [Cluster_ID, station_lon, station_lat, state, nearest_cluster, distance,n_alt_clusters_within_x,sessions_failed,n_sessions_nearest_station,demand_increase_alt_station,peak_sessions_failed, peak_n_sessions_nearest_station, peak_demand_increase_alt_station, Route_ID, same_route_flag,state_fips,county_fips, x_state_sum, x_state_mean]
    #Calculate the different summands for the CI computation. Alt. 1 is based on state sum, Alt. 2 is based on state mean to avoid small network bias.
    results_2_2["y_state_sum"] =  results_2_2.apply(lambda x: x["dist_miles"]/(results_2_2[results_2_2["state"] == x["state"]]["dist_miles"].sum()), axis = 1)
    results_2_2["y_state_mean"] =  results_2_2.apply(lambda x: x["dist_miles"]/(results_2_2[results_2_2["state"] == x["state"]]["dist_miles"].mean()), axis = 1)
    results_2_2["z_state_sum"] =  results_2_2.apply(lambda x: x["demand_increase_alt_station"]/(results_2_2[results_2_2["state"] == x["state"]]["demand_increase_alt_station"].sum()), axis = 1)
    results_2_2["z_state_mean"] =  results_2_2.apply(lambda x: x["demand_increase_alt_station"]/(results_2_2[results_2_2["state"] == x["state"]]["demand_increase_alt_station"].mean()), axis = 1)
    results_2_2["CI_state_sum"] = settings.w_1*results_2_2["x_state_sum"]+settings.w_2*results_2_2["y_state_sum"]+settings.w_3*results_2_2["z_state_sum"]
    results_2_2["CI_state_mean"] = settings.w_1*results_2_2["x_state_mean"]+settings.w_2*results_2_2["y_state_mean"]+settings.w_3*results_2_2["z_state_mean"]
    return results_2_2

def cluster_metrics(scenario, df, df_matrix, max_dist = 50):
    dist_max = max_dist
    results_2_3 = pd.DataFrame(columns = [
        "Cluster_ID", "station_lon", "station_lat", "state",
        "n_clusters_within_range","sessions_failed", "Route_ID", "Route_STATEFP",
        "Route_COUNTYFP", "events_norm", "avg_distance_within_x", "n_alt_clusters_within_x"])
    for col in df_matrix.columns:
        Cluster_ID = col
        Route_ID = df.loc[df.cluster_ID == col, "Route_ID"].values[0]
        # distance_corridor = df_temp[col].sum()
        sessions_failed = df[df['cluster_ID']==col]["cluster_npts"].values[0]
        state_fips = df[df['cluster_ID']==col]["Route_STATEFP"].values[0] #Based on highway section
        county_fips = df[df['cluster_ID']==col]["Route_COUNTYFP"].values[0] #Based on highway section
        state = df[df['cluster_ID']==col]["state"].values[0]
        station_lon = df[df['cluster_ID']==col]["station_lon"].values[0]
        station_lat = df[df['cluster_ID']==col]["station_lat"].values[0]
        events_norm = df[df['cluster_ID']==col]["events_norm"].values[0] #NMax-miin normalized number of events by state
        avg_distance_within_x = df_matrix.drop([col])[col][df_matrix.drop([col])[col]<dist_max].mean()
        n_alt_clusters_within_x = len(df_matrix.drop([col])[col][df_matrix.drop([col])[col]<dist_max])        
        results_2_3.loc[len(results_2_3)] = [
            Cluster_ID, station_lon, station_lat, state,
            n_alt_clusters_within_x,sessions_failed, Route_ID,state_fips,
            county_fips, events_norm, avg_distance_within_x, n_alt_clusters_within_x]
    #Calculate the different summands for the CI computation. Alt. 1 is based on state sum, Alt. 2 is based on state mean to avoid small network bias.
    results_2_3["avg_distance_within_x_norm"] = results_2_3.apply(
    lambda x: 1 if (results_2_3[results_2_3["state"] == x["state"]]["avg_distance_within_x"].max() - results_2_3[results_2_3["state"] == x["state"]]["avg_distance_within_x"].min()) == 0
    else (x["avg_distance_within_x"] - results_2_3[results_2_3["state"] == x["state"]]["avg_distance_within_x"].min()) / (results_2_3[results_2_3["state"] == x["state"]]["avg_distance_within_x"].max() - results_2_3[results_2_3["state"] == x["state"]]["avg_distance_within_x"].min()),
    axis=1
    )
    results_2_3["avg_distance_within_x_norm"] = results_2_3["avg_distance_within_x_norm"].fillna(1)
    results_2_3['n_alt_clusters_within_x_norm'] = results_2_3.apply(
    lambda x: 1 if (results_2_3[results_2_3["state"] == x["state"]]["n_alt_clusters_within_x"].max() - results_2_3[results_2_3["state"] == x["state"]]["n_alt_clusters_within_x"].min()) == 0
    else 1 - ((x["n_alt_clusters_within_x"] - results_2_3[results_2_3["state"] == x["state"]]["n_alt_clusters_within_x"].min()) / (results_2_3[results_2_3["state"] == x["state"]]["n_alt_clusters_within_x"].max() - results_2_3[results_2_3["state"] == x["state"]]["n_alt_clusters_within_x"].min())),
    axis=1)
    
    results_2_3["CFS"] = settings.w_1*results_2_3["events_norm"]+settings.w_2*results_2_3["avg_distance_within_x_norm"]+settings.w_3*results_2_3["n_alt_clusters_within_x_norm"]
    results_2_3["CFS_norm"] = results_2_3.apply(
    lambda x: 1 if (results_2_3[results_2_3["state"] == x["state"]]["CFS"].max() - results_2_3[results_2_3["state"] == x["state"]]["CFS"].min()) == 0
    else (x["CFS"] - results_2_3[results_2_3["state"] == x["state"]]["CFS"].min()) / (results_2_3[results_2_3["state"] == x["state"]]["CFS"].max() - results_2_3[results_2_3["state"] == x["state"]]["CFS"].min()),
    axis=1
    )
    return results_2_3

def compute_county_highway_cfs(scenario_name, df): #Calculate the COFi for each route (route_id) on a county level
    highway_df = read_highway_county()
    highway_df = highway_df.to_crs(4326)
    highway_df_2 = highway_df.copy()
    highway_df_2 = gpd.GeoDataFrame(highway_df_2, crs="EPSG:4326")
    highway_df = df.groupby(["Route_ID"]).agg(route_cfs_max=('CFS', 'max')).reset_index().merge(highway_df, on='Route_ID')
    highway_df = gpd.GeoDataFrame(highway_df, crs="EPSG:4326")
    # print(highway_df)
    # print(df)
    # print(scenario_name)
    highway_df = get_highway_metrics(scenario_name, df,  highway_df)
    highway_df = highway_df.merge(highway_df_2, on = ["Route_ID","Route_Name", "Route_Numb", 'Route_ID',  'STATEFP', 'COUNTYFP','geometry'], how = "right")
    return highway_df

def compute_state_highway_cfs(scenario_name, df): #Calculate the COFi for each route (route_id) on a county level
    highway_df = read_highway_state()
    highway_df = highway_df.to_crs(4326)
    highway_df_2 = highway_df.copy()
    highway_df_2 = gpd.GeoDataFrame(highway_df_2, crs="EPSG:4326")
    highway_df = df.groupby(["Route_ID"]).agg(route_cfs_max=('CFS', 'max')).reset_index().merge(highway_df, on='Route_ID')
    highway_df = gpd.GeoDataFrame(highway_df, crs="EPSG:4326")
    highway_df = get_highway_metrics(scenario_name, df,  highway_df)
    highway_df = highway_df.merge(highway_df_2, how = "right", on = ["Route_ID","Route_Name", "Route_Numb", 'Route_ID',  'STATEFP', 'COUNTYFP','geometry'])
    return highway_df

def compute_county_highway_cofi(scenario_name, df): #Calculate the COFi for each route (route_id) on a county level
    highway_df = read_highway_county()
    highway_df = highway_df.to_crs(4326)
    highway_df_2 = highway_df.copy()
    highway_df_2 = gpd.GeoDataFrame(highway_df_2, crs="EPSG:4326")
    highway_df = df.groupby(["Route_ID"]).agg(route_cofi_max=('CI_state_mean', 'max')).reset_index().merge(highway_df, on='Route_ID')
    highway_df = gpd.GeoDataFrame(highway_df, crs="EPSG:4326")
    highway_df = get_highway_metrics(scenario_name, df,  highway_df)
    highway_df = highway_df.merge(highway_df_2, on = ["Route_ID","Route_Name", "Route_Numb", 'Route_ID',  'STATEFP', 'COUNTYFP','geometry'], how = "right").drop(['geometry'], axis=1)
    return highway_df

def compute_state_highway_cofi(scenario_name, df): #Calculate the COFi for each route (route_id) on a county level
    highway_df = read_highway_state()
    highway_df = highway_df.to_crs(4326)
    highway_df_2 = highway_df.copy()
    highway_df_2 = gpd.GeoDataFrame(highway_df_2, crs="EPSG:4326")
    highway_df = df.groupby(["Route_ID"]).agg(route_cofi_max=('CI_state_mean', 'max')).reset_index().merge(highway_df, on='Route_ID')
    highway_df = gpd.GeoDataFrame(highway_df, crs="EPSG:4326")
    highway_df = get_highway_metrics(scenario_name, df,  highway_df)
    highway_df = highway_df.merge(highway_df_2, how = "right", on = ["Route_ID","Route_Name", "Route_Numb", 'Route_ID',  'STATEFP', 'COUNTYFP','geometry']).drop(['geometry'], axis=1)
    return highway_df

def get_scenario_list(scenario_name):
    scenario = scenario_name.replace("ChargingStationStats_", "")
    try:
        directory = settings.INPUT_PATH.replace(settings.INPUT_PATH.split("/")[-1],"")
    except:
        directory = settings.INPUT_PATH[0].replace(settings.INPUT_PATH[0].split("/")[-1],"")
    file_list = glob.glob(directory+"*STEP03*")
    file_list = [k for k in file_list if 'test' not in k]
    file_list = [k for k in file_list if '_L2_' not in k]
    files = []
    for file in file_list:      
        files.extend(glob.glob(file+"/ChargingStationLoadProfiles/"+scenario+"_*.csv"))
    return files

def get_highway_metrics(scenario_name, df, highway_df):
    file_list = get_scenario_list(scenario_name)
    highway_df = highway_df
    for id in highway_df["Route_ID"].unique():
        station_list = df[df["Route_ID"] == id]["Cluster_ID"].unique()
        event_list, load_list, total_load_list  = [], [], []
        # print(station_list)
        for station in station_list:
            station = str(station).replace(".0","")
            load_list.extend([k for k in file_list if any(item in k for item in ['_chg_load_1440_' +station+'.csv', '_chg_load_1440_' +station+'.0.csv'])])
        load_df = pd.concat([pd.read_csv(f) for f in load_list], axis = 1)
        highway_df.loc[highway_df['Route_ID'] == id, 'average_duration_min'] = (load_df > 0).sum().sum() / len(load_df.columns)
        highway_df.loc[highway_df['Route_ID'] == id, 'load_total_kwh'] = (load_df.values.sum()*(1/60))
        highway_df.loc[highway_df['Route_ID'] == id, 'load_mean_kwh'] = (load_df.values.sum()*(1/60)) / len(load_df.columns)
        highway_df.loc[highway_df['Route_ID'] == id, 'events_total'] = len(load_df.columns)
    return highway_df

def highway_profiles(scenario_name, df, path):
    path = path+"/ChargingStationLoadProfiles/"
    events_highway = pd.DataFrame(columns = ["index",*range(0,1440,1)])
    total_load_highway = pd.DataFrame(columns = ["index",*range(0,1440,1)])
    for route_name in df["Route_ID"].unique().tolist():
        station_list = df[df["Route_ID"] == route_name]["Cluster_ID"].unique().tolist()
        event_list = []
        total_load_list = []
        for station in station_list:
            station_name = str(int(station))
            try:
                event_list.append((pd.read_csv(path+scenario_name+"_chg_event_1440_"+station_name+".csv").transpose()))
            except:
                event_list.append((pd.read_csv(path+scenario_name+"_chg_event_1440_"+station_name+".0.csv").transpose()))
            try:
                total_load_list.append((pd.read_csv(path+scenario_name+"_chg_load_1440_total_"+station_name+".csv").transpose()))
            except:
                try:
                    total_load_list.append((pd.read_csv(path+scenario_name+
                                                    "_chg_load_1440_total_"+station_name+".0.csv").transpose()))
                except:
                    df_temp = pd.DataFrame({"total_chg_load_kW":pd.read_csv(path+scenario_name+"_chg_load_1440_"+station_name+".csv").sum(axis = 1)})
                    total_load_list.append((df_temp.transpose()))
                      
        route_events = pd.DataFrame(pd.concat(event_list).sum(axis = 0), columns = [route_name]).transpose().reset_index()
        total_load = pd.DataFrame(pd.concat(total_load_list).sum(axis = 0), columns = [route_name]).transpose().reset_index()
        
        events_highway = pd.concat([events_highway, route_events],ignore_index=True)
        total_load_highway  = pd.concat([total_load_highway, total_load],ignore_index=True)
    return events_highway, total_load_highway

def state_profiles(scenario_name, df, path):
    path = path+"/ChargingStationLoadProfiles/"
    events_state = pd.DataFrame(columns = ["index",*range(0,1440,1)])
    total_load_state = pd.DataFrame(columns = ["index",*range(0,1440,1)])
    for state in df["state"].unique().tolist():
        station_list = df[df["state"] == state]["Cluster_ID"].unique().tolist()
        event_list = []
        total_load_list = []
        for station in station_list:
            station_name = str(int(station))
            try:
                event_list.append((pd.read_csv(path+scenario_name+"_chg_event_1440_"+station_name+".csv").transpose()))
            except:
                event_list.append((pd.read_csv(path+scenario_name+"_chg_event_1440_"+station_name+".0.csv").transpose()))
            try:
                total_load_list.append((pd.read_csv(path+scenario_name+"_chg_load_1440_total_"+station_name+".csv").transpose()))
            except:
                try:
                    total_load_list.append((pd.read_csv(path+scenario_name+
                                                    "_chg_load_1440_total_"+station_name+".0.csv").transpose()))
                except:
                    df_temp = pd.DataFrame({"total_chg_load_kW":pd.read_csv(path+scenario_name+"_chg_load_1440_"+station_name+".csv").sum(axis = 1)})

        route_events = pd.DataFrame(pd.concat(event_list).sum(axis = 0), columns = [state]).transpose().reset_index()
        total_load = pd.DataFrame(pd.concat(total_load_list).sum(axis = 0), columns = [state]).transpose().reset_index()
        
        events_state = pd.concat([events_state, route_events],ignore_index=True)
        total_load_state  = pd.concat([total_load_state, total_load],ignore_index=True)
    return events_state, total_load_state

def summary(df,scenario, approach):
    df_temp = pd.DataFrame({"Scenario": [scenario], "Approach": [approach],"Mean distance to alternative":[df.dist_miles.mean()]
                            ,"StdDev. distance to alternative": [df.dist_miles.std()]
                            ,"Std Error distance to alternative": [np.std(df["dist_miles"])/(np.sqrt(len(df)))]
                            , "Mean number of sessions failed": [df.sessions_failed.mean()]
                            ,"Mean demand increase": [df.demand_increase_alt_station.mean()]
                            ,"Mean peak demand increase": [df.peak_demand_increase_alt_station.mean()]
                            ,"Stations within range": [df.n_clusters_within_range.mean()]})
    return df_temp
    
def summarize_approaches(approach_dict, scenario):
    combined_results = []
    for key, value in approach_dict.items():
        df = value
        combined_results.append(summary(df,scenario, key))
    combined_results = pd.concat(combined_results)
    return combined_results


############# AFDC DATA #################################

def load_afdc(file):
    zipfile = "zip:///"+settings.SHAPEFILE_PATH+"/"+file+".zip"
    
    df = gpd.read_file(zipfile)
    df["Route_ID"] = df["Route_ID"].fillna(df.Route_Name)
    df["Route_ID"] = df["Route_ID"].fillna(df.Route_Numb)
    df["cluster_ID"] = df["Station Na"]
    df["station_lon"] = df["Longitude"]
    df["station_lat"] = df["Latitude"]
    df = df.drop_duplicates(subset = "Station Na", keep = 'last')
    df = gpd.GeoDataFrame(df, geometry=df.geometry)
    for col in df.columns:
        print(col)
    return df

def dist_matrix_afdc(scenario):
    df = load_afdc(scenario)
    df_dist = df[["cluster_ID",
    "station_lat",
    "station_lon"]].set_index("cluster_ID")

    df_matrix = pd.DataFrame(distance_matrix(df_dist.values, df_dist.values), index=df_dist.index, columns=df_dist.index)
    distances = pdist(df_dist.values, metric=dist)
    df_matrix = pd.DataFrame(squareform(distances), columns=list(df_dist.index), index=df_dist.index)
    
    return df_matrix

def nearest_cluster_afdc(scenario, df, df_matrix):
    results = pd.DataFrame(columns = ["Cluster_ID","nearest_Cluster", "dist_miles","n_clusters_within_range"])
    dist_max = 50
    df_matrix = dist_matrix_afdc(scenario)
    
    for col in df_matrix.columns:
        Cluster_ID = col
        nearest_cluster = df_matrix.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
        distance = df_matrix.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
        n_alt_clusters_within_x = len(df_matrix.drop([col])[col][df_matrix.drop([col])[col]<dist_max])
        results.loc[len(results)] = [Cluster_ID, nearest_cluster, distance, n_alt_clusters_within_x]
    results["detour_miles"] = results["dist_miles"]*2
    return results


def closests_cluster_along_route_afdc(scenario, df, df_matrix):
    results_2_1 = pd.DataFrame(columns = ["Cluster_ID","nearest_Cluster", "dist_miles","n_clusters_within_range", "Route_ID", "same_route"])
    dist_max = 50
    df_matrix = dist_matrix_afdc(scenario)
    
    for col in df_matrix.columns:
        Cluster_ID = col
        Route_ID = df.loc[df.cluster_ID == col, "unique_id"].values[0]
        #Pull list of clusters along the same Route
        #Add flag for same route (True or False)
        cluster_list = df[df.Route_ID==Route_ID]["cluster_ID"]
        if len(cluster_list) > 1:
            df_temp = df_matrix.loc[cluster_list,cluster_list]
            same_route_flag = True
        else:
            df_temp = df_matrix
            same_route_flag = False
        nearest_cluster = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
        distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
        n_alt_clusters_within_x = len(df_temp.drop([col])[col][df_temp.drop([col])[col]<dist_max])
        results_2_1.loc[len(results_2_1)] = [Cluster_ID, nearest_cluster, distance,n_alt_clusters_within_x, Route_ID, same_route_flag]
    return results_2_1


def closests_cluster_along_route_constraint_afdc(scenario,df, df_matrix, max_dist):
    max_distance = max_dist
    dist_max = 50
    results_2_2 = pd.DataFrame(columns = ["Cluster_ID","nearest_Cluster", "dist_miles","n_clusters_within_range","Route_ID", "same_route"])
    df_matrix = dist_matrix_afdc(scenario)
    
    for col in df_matrix.columns:
        Cluster_ID = col
        Route_ID = df.loc[df.cluster_ID == col, "unique_id"].values[0]
        #Pull list of clusters along the same Route
        #Add flag for same route (True or False)
        cluster_list = df[df.Route_ID==Route_ID]["cluster_ID"]
        if len(cluster_list) > 1:
            df_temp = df_matrix.loc[cluster_list,cluster_list]
            same_route_flag = True
        else:
            df_temp = df_matrix
            same_route_flag = False
        nearest_cluster = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
        distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
        n_alt_clusters_within_x = len(df_temp.drop([col])[col][df_temp.drop([col])[col]<dist_max])
        
        #Added constraint in case nearest cluster along route is too far away
        if same_route_flag == True and distance > max_distance:
            df_temp = df_matrix
            new_distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
            if new_distance < distance:
                distance = new_distance
                same_route_flag = False
                nearest_cluster = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()["cluster_ID"][0]
                new_distance = df_temp.drop([col]).sort_values(by = [col])[col].reset_index()[col][0]
                n_alt_clusters_within_x_2 = len(df_temp.drop([col])[col][df_temp.drop([col])[col]<dist_max])
                n_alt_clusters_within_x = n_alt_clusters_within_x + n_alt_clusters_within_x_2
            else:
                pass
        else:
            pass
        
    
        results_2_2.loc[len(results_2_2)] = [Cluster_ID, nearest_cluster, distance,n_alt_clusters_within_x,Route_ID, same_route_flag]
        
    return results_2_2
    
def summary_afdc(df,scenario, approach):
    
    df_temp = pd.DataFrame({"Scenario": [scenario], "Approach": [approach]
                            ,"Mean distance to alternative":[df.dist_miles.mean()]
                            ,"StdDev. distance to alternative": [df.dist_miles.std()]
                            ,"Stations within range": [df.n_clusters_within_range.mean()]})
    return df_temp
    
def summarize_approaches_afdc(approach_dict, scenario):
    combined_results = []
    for key, value in approach_dict.items():
        df = value
        combined_results.append(summary_afdc(df,scenario, key))
    combined_results = pd.concat(combined_results)
    return combined_results


#### PAREN Imprementation

def read_paren(paren_path = settings.INPUT_PATH[0]):
    meta_list = []
    util_list = []
    for file in glob.glob(paren_path+'/*'):
        if 'site_meta' in file:
            meta_df_paren = pd.read_csv(file)
            meta_df_paren.columns = meta_df_paren.columns.str.lower()
            meta_list.append(meta_df_paren)
        if 'revel_meta' in file:
            print(file)
            meta_df_revel = pd.read_csv(file)
            meta_df_revel.columns = meta_df_revel.columns.str.lower()   
            meta_list.append(meta_df_revel)
        if 'paren_weekly' in file:
            weekly_df_paren = pd.read_csv(file) 
            weekly_df_paren.columns = weekly_df_paren.columns.str.lower()
            util_list.append(weekly_df_paren)
        if 'revel_weekly' in file:
            print(file)
            weekly_df_revel = pd.read_csv(file)
            weekly_df_revel.columns = weekly_df_revel.columns.str.lower()   
            util_list.append(weekly_df_revel)
    meta_df = pd.concat(meta_list)
    weekly_df = pd.concat(util_list)
    return meta_df, weekly_df


def read_msa(msa_file_path = settings.MSA_SHAPEFILE):
    zipfile = "zip://"+msa_file_path
    msa_gdf = gpd.read_file(zipfile)
    msa_gdf.columns = msa_gdf.columns.str.lower()
    return msa_gdf


def process_paren(meta_df, weekly_df, area_shape_file, n_weeks = 4):
    meta_df_active = meta_df[meta_df["status"] == "ACTIVE"]
    #Combine Dataframes
    combined_df = meta_df_active.merge(weekly_df, on = ['station_id', 'network'], how = 'left')
    combined_df["date"] = pd.to_datetime(combined_df["date"])
    combined_df = combined_df.sort_values(by = "date", ascending = False).dropna(subset=['date'])
    weekly_df_dates = weekly_df.copy()
    weekly_df_dates["date"] = pd.to_datetime(weekly_df_dates["date"])
    non_revel = weekly_df_dates[weekly_df_dates["network"] != "revel"]
    common_dates = (
        non_revel
        .groupby("date")["network"]
        .nunique()
    )
    n_non_revel_networks = non_revel["network"].nunique()
    valid_dates = common_dates[common_dates == n_non_revel_networks].index

    # Filter Revel rows to valid dates only
    combined_df = combined_df[
        (combined_df["network"] != "revel") |
        (combined_df["date"].isin(valid_dates))
    ]
    # idx = combined_df.groupby(["station_id", "network"])["date"].idxmax()
    # combined_df_latest = combined_df.loc[idx]
    # combined_df_latest = combined_df_latest[combined_df_latest["date"] >= '2025-10-01']
    max_date = combined_df['date'].max()
    min_date = combined_df['date'].max() - pd.DateOffset(weeks = (n_weeks-1))
    combined_df_latest = combined_df[combined_df["date"]>= min_date]
    #Merge to MSA
    # Assuming combined_df_latest has columns 'lon' and 'lat'
    combined_df_latest["geometry"] = combined_df_latest.apply(
    lambda row: Point(row["lon"], row["lat"]),
    axis=1)
    combined_gdf = gpd.GeoDataFrame(
    combined_df_latest,
    geometry="geometry",
    crs="EPSG:4326")

    # Merge to shapefile and assign Areas
    combined_gdf = combined_gdf.to_crs("EPSG:4326")
    area_shape_file = area_shape_file.to_crs("EPSG:4326")
    combined_gdf_area = gpd.sjoin(combined_gdf, area_shape_file,how = 'left', predicate = 'within').drop(columns=["index_left", "index_right"], errors="ignore")
    combined_gdf_area.rename(columns = {"name": "region"})
    combined_gdf_area = combined_gdf_area[combined_gdf_area["region"] != '0']
    return combined_gdf_area


def find_nearest(processed_gdf, meta_df):
    meta_df_active = meta_df[meta_df['status'] == "ACTIVE"]
    meta_df_active["geometry"] = meta_df_active.apply(
    lambda row: Point(row["lon"], row["lat"]),
    axis=1)

    meta_gdf = gpd.GeoDataFrame(
    meta_df_active,
    geometry="geometry",
    crs="EPSG:4326")


def count_sites_and_stalls(processed_gdf, meta_df):
    # ---- Filter to active sites
    meta_active = meta_df[meta_df["status"] == "ACTIVE"].copy()
    meta_active["geometry"] = meta_active.apply(
        lambda row: Point(row["lon"], row["lat"]), axis=1
    )
    meta_gdf = gpd.GeoDataFrame(meta_active, geometry="geometry", crs="EPSG:4326")

    # ---- Ensure processed_gdf has geometry
    if processed_gdf.geometry.name != "geometry":
        processed_gdf["geometry"] = processed_gdf.apply(
            lambda row: Point(row["lon"], row["lat"]), axis=1
        )
    if processed_gdf.crs is None:
        processed_gdf = processed_gdf.set_crs("EPSG:4326")

    # ---- Reproject to metric CRS
    processed_proj = processed_gdf.to_crs("EPSG:3857")
    meta_proj = meta_gdf.to_crs("EPSG:3857")

    # ---- Convert d_max miles → meters
    d_max_m = settings.d_max * 1609.34

    # ---- Spatial index for fast search
    sindex = meta_proj.sindex

    nearby_counts = []
    nearby_stalls = []
    nearby_ids = []

    for geom in processed_proj.geometry:
        # Bounding box candidates
        candidate_idx = list(sindex.intersection(geom.buffer(d_max_m).bounds))
        candidates = meta_proj.iloc[candidate_idx]

        # True distance filter
        within = candidates[(candidates.distance(geom) <= d_max_m)&(candidates["geometry"]!= geom)]

        # Count sites
        nearby_counts.append(len(within))

        nearby_ids.append(within.station_id.unique())

        # Sum stalls
        if len(within) > 0:
            nearby_stalls.append(within["num_stalls"].sum())
        else:
            nearby_stalls.append(0)

    processed_gdf["nearby_active_sites"] = nearby_counts

    processed_gdf["nearby_stalls"] = nearby_stalls

    processed_gdf["nearby_site_ids"] = nearby_ids


    

    return processed_gdf



def haversine_miles(lat1, lon1, lat2, lon2):
    R = 3958.8  # Earth radius in miles
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    return 2 * R * np.arcsin(np.sqrt(a))


def group_to_sites(df):    
    df_grouped = df.groupby(['station_id', 'network', 'subnetwork', 'street', 'city', 'state', 'zip',
       'region', 'country', 'lat', 'lon', 'timezone', 'num_chargers',
       'charger_power', 'num_stalls', 'status', 'open_date', 'last_updated',
       'program', 'combo_plugs', 'nacs_plugs','chademo_plugs', 'nearby_active_sites', 'nearby_stalls']).agg(
           {
               "utilization": "mean",
               "health_score": "mean",
               "inferred_avg_dt_charger": "mean",
               "ssd": "mean",
               "sessions_total":"mean",
               "charge_total":'mean',
               "date":"nunique",
               'nearby_site_ids':'first',
           }
       ).reset_index()
    

    for i, r in df_grouped.iterrows():
        station_id = r["station_id"]
        ids_nearby = r["nearby_site_ids"]
        stalls_nearby =  r["nearby_stalls"]
        origin = (r["lat"], r["lon"])

        df_temp = df_grouped[df_grouped["station_id"].isin(ids_nearby)]
        if len(df_temp)> 0 :
            utilization_avg = df_temp["utilization"].mean()
            ssd_avg = df_temp["ssd"].mean()
            session_avg = df_temp["sessions_total"].mean()

            free_stall_days =  ((1-df_temp["utilization"])*df_temp["num_stalls"])/ stalls_nearby
            weighted_utilization = df_temp["utilization"]*df_temp["num_stalls"]

            df_grouped.loc[df_grouped['station_id'] == station_id, 'neaby_avg_utilization'] = utilization_avg
            df_grouped.loc[df_grouped['station_id'] == station_id, 'neaby_avg_ssd'] = ssd_avg
            df_grouped.loc[df_grouped['station_id'] == station_id, 'neaby_avg_sessions'] = session_avg


            distances = haversine_miles(
            r["lat"], r["lon"],
            df_temp["lat"].values,
            df_temp["lon"].values)

            weights = df_temp["num_stalls"].values

            


            df_grouped.loc[i, "avg_distance_to_nearby_mi"] = distances.mean()
            df_grouped.loc[i, "nearest_distance_mi"] = distances.min()

            df_grouped.loc[i, "avg_distance_to_nearby_mi_weighted"] = np.average(
            distances,
            weights=weights)

            df_grouped.loc[i, "free_stall_days_weighted"] = np.average(
            free_stall_days,
            weights=distances)


            ##### Add average distance!!

    df_grouped['utilization_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["utilization"].max() - df_grouped[df_grouped["region"] == x["region"]]["utilization"].min()) == 0
    else (x["utilization"] - df_grouped[df_grouped["region"] == x["region"]]["utilization"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["utilization"].max() - df_grouped[df_grouped["region"] == x["region"]]["utilization"].min()),
    axis=1
    ).fillna(1)

    df_grouped['sessions_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["sessions_total"].max() - df_grouped[df_grouped["region"] == x["region"]]["sessions_total"].min()) == 0
    else (x["sessions_total"] - df_grouped[df_grouped["region"] == x["region"]]["sessions_total"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["sessions_total"].max() - df_grouped[df_grouped["region"] == x["region"]]["sessions_total"].min()),
    axis=1
    ).fillna(1)

    df_grouped['neaby_avg_utilization_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_utilization"].max() - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_utilization"].min()) == 0
    else (x["neaby_avg_utilization"] - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_utilization"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_utilization"].max() - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_utilization"].min()),
    axis=1
    ).fillna(1)


    df_grouped['neaby_avg_ssd_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_ssd"].max() - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_ssd"].min()) == 0
    else (x["neaby_avg_ssd"] - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_ssd"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_ssd"].max() - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_ssd"].min()),
    axis=1
    ).fillna(1)


    df_grouped['neaby_avg_sessions_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_sessions"].max() - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_sessions"].min()) == 0
    else (x["neaby_avg_sessions"] - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_sessions"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_sessions"].max() - df_grouped[df_grouped["region"] == x["region"]]["neaby_avg_sessions"].min()),
    axis=1
    ).fillna(1)

    df_grouped['nearby_stalls_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["nearby_stalls"].max() - df_grouped[df_grouped["region"] == x["region"]]["nearby_stalls"].min()) == 0
    else (x["nearby_stalls"] - df_grouped[df_grouped["region"] == x["region"]]["nearby_stalls"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["nearby_stalls"].max() - df_grouped[df_grouped["region"] == x["region"]]["nearby_stalls"].min()),
    axis=1
    ).fillna(1)

    df_grouped['free_stall_days_weighted_norm'] = df_grouped.apply(
    lambda x: 1 if (df_grouped[df_grouped["region"] == x["region"]]["free_stall_days_weighted"].max() - df_grouped[df_grouped["region"] == x["region"]]["free_stall_days_weighted"].min()) == 0
    else (x["free_stall_days_weighted"] - df_grouped[df_grouped["region"] == x["region"]]["free_stall_days_weighted"].min()) / (df_grouped[df_grouped["region"] == x["region"]]["free_stall_days_weighted"].max() - df_grouped[df_grouped["region"] == x["region"]]["free_stall_days_weighted"].min()),
    axis=1
    ).fillna(1)



    for col in [
    "avg_distance_to_nearby_mi",
    "avg_distance_to_nearby_mi_weighted",
    "nearest_distance_mi",]:
        df_grouped[f"{col}_norm"] = (
            df_grouped[col]
            .clip(upper=settings.d_max)
            / settings.d_max
        ).fillna(1)


    # Calculate CFS
    df_grouped['CFS'] = settings.w_1*df_grouped["sessions_norm"] + settings.w_2*(1-df_grouped["nearby_stalls_norm"]) + settings.w_3 * df_grouped["avg_distance_to_nearby_mi_weighted_norm"]

    df_grouped['CFS_w_remaining_capacity'] = settings.w_1*df_grouped["sessions_norm"] + settings.w_2*(1-df_grouped["nearby_stalls_norm"]) + settings.w_3 * df_grouped["avg_distance_to_nearby_mi_weighted_norm"]
    


    return df_grouped



