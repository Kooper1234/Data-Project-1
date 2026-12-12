# Wine pH vs. Quality ETL Pipeline

Purpose: Combine the red and white wine data, drop rows with a missing or invalid pH or quality, and save the average pH and wine count for each wine type and quality score.

![Architecture](assets/architecture.png)

**Data source:** [UCI Wine Quality](https://archive.ics.uci.edu/dataset/186/wine+quality) (Cortez et al., 2009, CC BY 4.0). Both files are included in `data/`.

Configuration: None. Only Docker is required.

## Commands

```bash
# Build
docker build -t wine-ph-etl:1.0.0 .

# Run the pipeline
docker run --rm -v "$PWD/data":/app/data:ro -v "$PWD/output":/app/output wine-ph-etl:1.0.0

# Run the tests
docker run --rm --entrypoint python wine-ph-etl:1.0.0 tests/check_pipeline.py
```

Output: `output/ph_quality_summary.csv` on the host (columns `wine_type, quality, mean_ph, wine_count`). An example of the expected result is in `expected/ph_quality_summary.csv`.

Credits: Data from the UCI Machine Learning Repository. Code is MIT licensed; wine data is CC BY 4.0 from UCI.
