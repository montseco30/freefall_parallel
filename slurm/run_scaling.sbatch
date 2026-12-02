#!/bin/bash
#SBATCH --job-name=freefall_scaling
#SBATCH --account=compfor203f26s001_class
#SBATCH --partition=standard
#SBATCH --nodes=1
#SBATCH --ntasks=1
#SBATCH --cpus-per-task=32
#SBATCH --mem=4G
#SBATCH --time=00:35:00
#SBATCH --output=logs/freefall_%j.out

module purge
module load python/3.11

mkdir -p logs results
rm -f results/timings.csv

TMP_CSV="/tmp/free_fall_${SLURM_JOB_ID}.csv"

for CORES in 1 2 4 8 16 32; do
    for TRIAL in 1 2 3; do
        python3 src/free_fall_parallel.py \
            --num-masses 25000 \
            --cores $CORES \
            --trial $TRIAL \
            --output-csv "$TMP_CSV" \
            --timing-log "results/timings.csv"
    done
done

cp "$TMP_CSV" results/free_fall_results.csv
rm -f "$TMP_CSV"

echo "Done! Job ID: $SLURM_JOB_ID"
