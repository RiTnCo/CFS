import pandas as pd
import glob
from datetime import date
import matplotlib.pyplot as plt
import numpy as np
import fnmatch

path = "/Users/tjonas/Documents/CFS/Results_Cemal/example_county_2030_50_mile_ATO/"
files = glob.glob(path+"*.csv")
try:
    state_r = pd.read_csv("within_state_ld_trip_ratio.csv")
except:
    pass


years = ["2030",
        #  "2035", "2040"
         ]
scenarios = ["ATO", 
            #  "TPM", "Hybrid"
             ]
miles = [
    # "10_mile", 
    "50_mile"]
areas = ["county", "state"]

count_cols_lookup = ["st_lower_station_count","state_lower_station_count","st_lower_port_range", 
              "state_lower_port_range","lower_avg_ports","lower_DCFC_200","lower_DCFC_450","lower_DCFC_above_450","st_upper_station_count",
              "state_upper_station_count","st_upper_port_range","state_upper_port_range","upper_avg_ports","upper_DCFC_200","upper_DCFC_450","upper_DCFC_above_450",
              "length_in_miles","lower_station_per_mile","lower_station_count", "lower_avg_ports",
              "upper_station_per_mile","lower_ports_per_mile","upper_ports_per_mile","charging_events_per_day","avg_charging_events_per_station",
                     "total_in_state","total_outstate","peak_total_load","peak_total_charging_events","avg_peak_load","avg_peak_charging_events","county_lower_station_count",
              "county_lower_port_range","county_lower_avg_ports","county_lower_DCFC_200","county_lower_DCFC_450","county_lower_DCFC_above_450","county_upper_station_count",
              "county_upper_port_range","county_upper_avg_ports","county_upper_DCFC_200","county_upper_DCFC_450","county_upper_DCFC_above_450","county_total_length",
              "county_lower_avg_station_per_mile","county_upper_avg_station_per_mile","county_lower_avg_ports_per_mile","county_upper_avg_ports_per_mile","county_gas_station_prop",
              "county_retail_prop","county_park_prop","county_other_prop","county_charging_events_per_day","county_avg_charging_events_per_station","county_avg_charging_duration",
              "county_total_kwh_per_day","county_avg_kwh_per_event","county_total_in_state",
              "county_total_outstate","county_peak_total_load","county_peak_total_charging_events","county_avg_peak_load","county_avg_peak_charging_events"]

for year in years:
    list_temp = [k for k in files if year in k]
    if year == "2030":
        percentages = [5, 10, 15, 20, 25]
    elif year == "2035":
        percentages = [5, 10, 15, 20, 25, 30, 35, 40, 45]
    else:
        percentages = [15, 20, 25, 30, 35, 40, 45, 50, 55, 60, 65]
    for scenario in scenarios:
        list_temp_2 = [k for k in list_temp if scenario in k]
        for mile in miles:
            list_temp_3 = [k for k in list_temp_2 if mile in k]
            for area in areas:
                if area == "state":
                    drop_cols = ["Route_Name", "State_Code","unique_id", "BEV_share","st_length_in_miles","st_substations","st_substations_per_mile","state_total_length"]
                    normalize_cols_1 = ["state_gas_station_prop","state_retail_prop","state_park_prop","state_other_prop"]
                    normalize_cols_2 = ["st_gas_station_prop","st_retail_prop","st_park_prop","st_other_prop"]
                    normalize_cols_3 = ["state_total_SR","state_total_LR","state_total_SUV","state_total_PUT"]
                    normalize_cols_4 = ["st_total_SR","st_total_LR","st_total_SUV","st_total_PUT"]
                else:
                    normalize_cols_1 = ["gas_station_prop","retail_prop","park_prop","other_prop"]
                    normalize_cols_2 = ["county_gas_station_prop","county_retail_prop","county_park_prop","county_other_prop"]
                    normalize_cols_3 = ["county_total_SR","county_total_LR","county_total_SUV","county_total_PUT"]
                    normalize_cols_4 = ["total_SR","total_LR","total_SUV","total_PUT"]
                    drop_cols = ["COUNTYNS", "NAMELSAD", "Route_Name", "State_Code","unique_id", "BEV_share","length_in_miles","substations","substations_per_mile","county_total_length"]
                normalize_cols_list = [normalize_cols_1,normalize_cols_2,normalize_cols_3,normalize_cols_4]
                list_temp_4 = [k for k in list_temp_3 if area in k]
                print(list_temp_4)
                if len(list_temp_4)>2:
                    df_low = pd.read_csv([k for k in list_temp_4 if "Low" in k][0])
                    df_high = pd.read_csv([k for k in list_temp_4 if "High" in k][0])
                    baseline_df = pd.read_csv([k for k in list_temp_4 if "Baseline" in k][0])
                    drop_cols_2 = []
                    for colu in drop_cols:
                        if colu in baseline_df.columns:
                            drop_cols_2.append(colu)
                        else:
                            pass
                    cols = baseline_df.columns.drop(drop_cols_2)
                    count_cols = []
                    for col in count_cols_lookup:
                        substring = col.replace("st_", "").replace("state_", "")
                        if col in baseline_df.columns:
                            count_cols.extend([col])
                        if substring in baseline_df.columns:
                            count_cols.extend([substring])
                        else:
                            pattern = "*"+substring+"*"
                            matching = fnmatch.filter(baseline_df.columns, pattern)
                            count_cols.extend(matching)
                            pattern = "*"+substring
                            matching = fnmatch.filter(baseline_df.columns, pattern)
                            count_cols.extend(matching)
                            pattern = substring+"*"
                            matching = fnmatch.filter(baseline_df.columns, pattern)
                            count_cols.extend(matching)
                    count_cols = list(set(count_cols))
                    for percentage in percentages:
                        name = area+"_"+year+"_"+mile+"_"+str(percentage)+"%"+"_"+scenario+"_interpolation.csv"
                        print(name)
                        percentage = percentage/100
                        df_final = pd.DataFrame(columns = baseline_df.columns)
                        count = 0
#                         df_final = df_final.set_index('unique_id')
                        for state in df_low.State_Code.unique():
                            try:
                                factor = state_r[state_r["state_fid"]==state]["within_state_r"].values[0]
                            except:
                                factor = 1
                            #Pull BEV values for interpolation (x values)
                            df_low_state = df_low[df_low["State_Code"] == state]
                            baseline_df_state = baseline_df[baseline_df["State_Code"] == state]
                            df_high_state = df_high[df_high["State_Code"] == state]
                            bev_low = df_low[df_low["State_Code"] == state]["BEV_share"].values[0]/100
                            bev_baseline = baseline_df[baseline_df["State_Code"] == state]["BEV_share"].values[0]/100
                            bev_high = df_high[df_high["State_Code"] == state]["BEV_share"].values[0]/100
                            dic = {"low":bev_low, "baseline": bev_baseline}
                            # print(min(dic.values()), percentage)
                            if percentage < min(dic.values()):
                                print("Option 1")
                                if min(dic, key=dic.get) == "low":
                                    df_temp_2 = df_low_state
                                else:
                                    df_temp_2 = baseline_df_state
                            else:
                                count = count+1
                                if (percentage < bev_baseline)&(percentage > bev_low)&(bev_baseline < bev_high):
                                    print("Option 2.1")
                                    df_1 = df_low_state
                                    x_1 = bev_low
                                    df_2 = baseline_df_state
                                    x_2 = bev_baseline
                                elif (percentage > bev_baseline)&(percentage < bev_low):
                                    print("------------------------------ Option 2.2 ------------------------------")
                                    df_2 = df_low_state
                                    x_2 = bev_low
                                    df_1 = baseline_df_state
                                    x_1 = bev_baseline
                                elif (percentage > bev_baseline)&(percentage < bev_high):
                                    print("Option 2.3")
                                    df_1 = baseline_df_state
                                    x_1 = bev_baseline
                                    df_2 = df_high_state
                                    x_2 = bev_high
                                else:
                                    print("------------------------------ Option 2.4 ------------------------------")
                                    df_2 = baseline_df_state
                                    x_2 = bev_baseline
                                    df_1 = df_high_state
                                    x_1 = bev_high
                                df_temp_2 = baseline_df_state.copy()
                                df_temp_2 = df_temp_2.set_index('unique_id')
                                for col in cols:
                                    df_temp = pd.merge(df_1[["unique_id", col]], df_2[["unique_id", col]], on="unique_id")
                                    df_temp = df_temp.fillna(0)
                                    df_temp[col] = df_temp[col+"_y"] + (percentage - x_2)*((df_temp[col+"_y"] - df_temp[col+"_x"])/(x_2-x_1))*factor
                                    df_temp[col] = df_temp[col].mask((df_temp[col+"_y"] - df_temp[col+"_x"])<0, df_temp[col+"_x"])
                                    df_temp = df_temp.set_index('unique_id')
                                    df_temp_2.update(df_temp)
#                                     if df_temp_2[col].sum() == 0:
#                                         df_temp.to_csv("/lustre/eaglefs/projects/evirt/EVI-Roadtrip-National/interpolation_results/updated/test.csv")
                                          
#                                   replacement_map = df_temp.set_index('unique_id')[col].to_dict()
#                                     df_temp = df_temp.set_index('unique_id')
#                                     df_final.update(df_temp)
                            df_final = pd.concat([df_final, df_temp_2], ignore_index=True)
                            df_final["BEV_share"] = percentage*100
                            
                        for normalize_cols in normalize_cols_list:
                            normalize_sum = df_final[normalize_cols].sum(axis = 1)
                            normalize_sum = normalize_sum.replace(0, 1)
                            if len(normalize_cols)!=4:
                                print("ERROR!!!!")
                            else:
                                for col in normalize_cols:
                                    df_final[col] = df_final[col]/normalize_sum*100
                        for col in count_cols:
                            df_final[col] = np.ceil(df_final[col])
                        if count > 0:
                            print("saving....")
#                             df_final.reset_index(inplace = True)
                            df_final.to_csv("/Users/tjonas/Documents/CFS/results_interpolation_AK/"+name, index = False)
                        else:
                            pass
                    
                else:
                    pass