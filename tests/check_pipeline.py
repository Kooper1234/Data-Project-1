#!/usr/bin/env python
"""This is five checks for the wine pH ETL pipeline, using small fixed inputs."""

import os
import sys
import tempfile

import pandas as pd

from pipeline import extract, transform, load

#  fixed inputs, in the same format as the orginal files (used only the columns we use).
RED_CSV = "fixed acidity;pH;quality\n7.4;3.5;5\n7.8;3.2;5\n11.2;3.1;6\n"
WHITE_CSV = "fixed acidity;pH;quality\n7.0;3.0;6\n6.3;;6\n8.1;3.2;7\n"


def write_inputs(folder):
    """Write the fixed red and white samples into a folder and return their paths."""
    red_path = os.path.join(folder, "red.csv")
    white_path = os.path.join(folder, "white.csv")
    with open(red_path, "w") as f:
        f.write(RED_CSV)
    with open(white_path, "w") as f:
        f.write(WHITE_CSV)
    return red_path, white_path


def test_extract_reads_semicolon_files():
    """Extraction: 3 red and 3 white rows, with the pH and quality columns."""
    with tempfile.TemporaryDirectory() as folder:
        red, white = extract(*write_inputs(folder))
    assert len(red) == 3 and len(white) == 3
    assert "pH" in red.columns and "quality" in red.columns


def test_transform_averages_ph_by_type_and_quality():
    """Transformation: red quality 5 has pH 3.5 and 3.2, so mean 3.35 from 2 wines."""
    red = pd.DataFrame({"pH": [3.5, 3.2, 3.1], "quality": [5, 5, 6]})
    white = pd.DataFrame({"pH": [3.0], "quality": [6]})
    summary = transform(red, white)
    row = summary[(summary.wine_type == "red") & (summary.quality == 5)].iloc[0]
    assert row.mean_ph == 3.35
    assert row.wine_count == 2


def test_invalid_rows_are_rejected():
    """In case of invalid data: a missing pH and a text pH are dropped, leaving 1 white wine."""
    red = pd.DataFrame({"pH": [3.5], "quality": [5]})
    white = pd.DataFrame({"pH": ["3.0", None, "abc"], "quality": [6, 6, 6]})
    summary = transform(red, white)
    white_rows = summary[summary.wine_type == "white"]
    assert len(white_rows) == 1
    assert white_rows.iloc[0].wine_count == 1
    assert white_rows.iloc[0].mean_ph == 3.0


def test_load_writes_expected_columns():
    """Loading: the new CSV has the four summary columns and the same values."""
    summary = pd.DataFrame(
        {"wine_type": ["red"], "quality": [5], "mean_ph": [3.35], "wine_count": [2]}
    )
    with tempfile.TemporaryDirectory() as folder:
        path = os.path.join(folder, "summary.csv")
        load(summary, path)
        saved = pd.read_csv(path)
    assert list(saved.columns) == ["wine_type", "quality", "mean_ph", "wine_count"]
    assert saved.iloc[0].tolist() == ["red", 5, 3.35, 2]


def test_complete_pipeline():
    """Complete pipeline: the fixed sample gives exactly these 4 summary rows."""
    expected = [
        ["red", 5, 3.35, 2],
        ["red", 6, 3.1, 1],
        ["white", 6, 3.0, 1], 
        ["white", 7, 3.2, 1],
    ]
    with tempfile.TemporaryDirectory() as folder:
        red, white = extract(*write_inputs(folder))
        path = os.path.join(folder, "summary.csv")
        load(transform(red, white), path)
        saved = pd.read_csv(path)
    assert saved.values.tolist() == expected


TESTS = [
    test_extract_reads_semicolon_files,
    test_transform_averages_ph_by_type_and_quality,
    test_invalid_rows_are_rejected,
    test_load_writes_expected_columns,
    test_complete_pipeline,
]


def main():
    """Run every test and exit if any of them fail."""
    failed = 0
    for test in TESTS:
        try:
            test()
            print(f"PASS  {test.__name__}")
        except AssertionError:
            print(f"FAIL  {test.__name__}")
            failed += 1
    print(f"{len(TESTS) - failed} passed, {failed} failed")
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()