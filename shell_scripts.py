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

start = time.time()

def main():
    path = settings.INPUT_PATH.split("/")[:-1]
    path = '/'.join(path)+"/shell_scripts/"
    if settings.scenarios == "all":
        scenarios = glob.glob(settings.INPUT_PATH + "/*.csv")
    else:
        scenarios = settings.scenarios
        
    print(f"found {len(scenarios)} EVI-RoadTrip scenarios")
    
    with yaspin(text="analyzing scenarios...", color="cyan") as sp:
        for scenario in scenarios:
            run_name = scenario
            account = "evix"
            email = "tjonas@nrel.gov"
            bash_txt = f"""#!/bin/bash  --login 
        
#SBATCH --job-name={run_name}
#SBATCH --time=1:00:00
#SBATCH --nodes=1
#SBATCH --partition=debug
#SBATCH --tasks-per-node=1
#SBATCH --cpus-per-task=36
#SBATCH --account={account}
#SBATCH --mail-user={email}
#SBATCH --mail-type=FAIL
#SBATCH -o %j_%u_%x.out
##SBATCH --dependency=afterok:
        
module purge
conda /projects/mbap/tjonas/EVI-Equity/corridor_charger_reliability/cofi
cd /projects/mbap/tjonas/github_directories/charger_reliability_analysis
python run.py
"""
                    # write SLURM bash script
            with open(path+run_name+'.sh', 'w') as outfile:
                outfile.write(bash_txt)  
if __name__ == "__main__":
    main()