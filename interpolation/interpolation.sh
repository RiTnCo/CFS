#!/bin/bash  --login 
            
#SBATCH --job-name=Interpolation
#SBATCH --time=1:00:00
#SBATCH --nodes=1
#SBATCH --partition=debug
#SBATCH --tasks-per-node=1
#SBATCH --cpus-per-task=36
#SBATCH --account=evirt
#SBATCH --mail-user=tjonas@nrel.gov
#SBATCH --mail-type=END,FAIL
#SBATCH -o %j_%u_%x.out
##SBATCH --dependency=afterok:

module purge
conda activate /projects/mbap/tjonas/EVI-Equity/corridor_charger_reliability/cofi

python interpolation_ev_penetration.py