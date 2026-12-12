#!/usr/bin/env python
"""pipeline:

My question: how does pH relate to quality in red and white wines?

How Ill answer this: Extract the two UCI wine quality CSV files, combine and clean them, and save
the average pH and number of wines for each wine type and quality score.
"""

import logging
import time
import sys
import duckdb
import pandas as pd

RED_FILE = "data/winequality-red.csv"
WHITE_FILE = "data/winequality-white.csv"
OUTPUT_FILE = "output/ph_quality_summary.csv"


#This SQL Query does all the transformation: 
# first it labels the wine type, 
# then it stacks the two tables, 
# then it drops rows with a missing or non-numeric pH or quality, 
# then it averages the pH per wine type and quality score.
TRANSFORM_SQL = """
    SELECT wine_type,
           quality,
           ROUND(AVG(ph), 3) AS mean_ph,
           COUNT(*)          AS wine_count
    FROM (
        SELECT 'red' AS wine_type,
               TRY_CAST(pH AS DOUBLE)       AS ph,
               TRY_CAST(quality AS INTEGER) AS quality
        FROM red
        UNION ALL
        SELECT 'white',
               TRY_CAST(pH AS DOUBLE),
               TRY_CAST(quality AS INTEGER)
        FROM white
    )
    WHERE ph IS NOT NULL AND quality IS NOT NULL
    GROUP BY wine_type, quality
    ORDER BY wine_type, quality
"""


def extract(red_path, white_path):
    """Read the red and white wine files into DataFrames."""
    red = pd.read_csv(red_path, sep=";")
    white = pd.read_csv(white_path, sep=";")
    return red, white


def transform(red, white):
    """Combine both wine tables, drop invalid rows, and summarize pH by quality."""
    con = duckdb.connect()
    try:
        con.register("red", red)
        con.register("white", white)
        return con.execute(TRANSFORM_SQL).fetchdf()
    finally:
        con.close()


def load(summary, output_path):
    """Save the summary table as a CSV file."""
    summary.to_csv(output_path, index=False)


def main():
    """Run extract, transform, and load, and log how many rows were used."""
    logging.basicConfig(level=logging.INFO)
    start = time.perf_counter()
    try:
        red, white = extract(RED_FILE, WHITE_FILE)
        rows_read = len(red) + len(white)
        logging.info("Read %d rows (%d red, %d white)", rows_read, len(red), len(white))

        summary = transform(red, white)
        rows_used = int(summary["wine_count"].sum())
        logging.info("Rejected %d rows with missing or invalid pH/quality", rows_read - rows_used)

        load(summary, OUTPUT_FILE)
        logging.info("Wrote %d summary rows to %s", len(summary), OUTPUT_FILE)
        logging.info("Finished in %.2f seconds", time.perf_counter() - start)
    except (OSError, pd.errors.ParserError, duckdb.Error) as error:
        logging.error("Pipeline failed: %s", error)
        sys.exit(1)


if __name__ == "__main__":
    main()