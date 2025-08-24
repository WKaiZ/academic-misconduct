#!/bin/bash

# =============================================================================
# Script: run_all.sh
# Purpose: Automate the process of extracting student notebooks, converting them
#          to Python scripts, installing dependencies, and running MOSS similarity
#          checks.
# Usage: ./run_all.sh <source_directory> <destination_directory>
# Arguments:
#   <source_directory>     - Path to folder containing student .ipynb submissions
#   <destination_directory> - Path where converted .py files and reports will be saved
# =============================================================================

# Check that exactly two arguments are provided
if [ $# -ne 2 ]; then
    echo "Usage: $0 <source_directory> <destination_directory>"
    exit 1
fi

SOURCE_DIR="$1"
DEST_DIR="$2"

# -------------------------------------------------------------------
# Step 0: Install Python dependencies
# -------------------------------------------------------------------
# Checks if requirements.txt exists and installs all packages using pip.
# Exits the script if installation fails.
if [ -f "requirements.txt" ]; then
    echo "Installing Python dependencies from requirements.txt..."
    pip install -r requirements.txt
    if [ $? -ne 0 ]; then
        echo "Failed to install dependencies. Exiting."
        exit 1
    fi
else
    echo "requirements.txt not found. Skipping dependency installation."
fi

# -------------------------------------------------------------------
# Step 1: Extract and convert notebooks
# -------------------------------------------------------------------
# Calls the Python conversion script (convert.py) to:
# - Extract all .ipynb files from the source directory
# - Convert them to .py scripts
# - Filter out grader.check lines
# - Flag notebooks containing Chinese comments
echo "Extracting notebooks from $SOURCE_DIR to $DEST_DIR ..."
python3 convert.py "$SOURCE_DIR" "$DEST_DIR"
if [ $? -ne 0 ]; then
    echo "Notebook extraction failed. Exiting."
    exit 1
fi

# -------------------------------------------------------------------
# Step 2: Run MOSS similarity check
# -------------------------------------------------------------------
# Runs the MOSS (Measure of Software Similarity) script to check for
# similarities between student submissions.
# - '-l python' specifies the language
# - '-c "MOSS Checking"' adds a comment for the report
# - '-b base.py' specifies the base assignment to ignore in similarity checks
echo "Running MOSS similarity check..."
./moss.pl \
  -l python \
  -c "MOSS Checking" \
  -b "$DEST_DIR/base.py" \
  "$DEST_DIR"/*.py

# After execution, the MOSS service will return a URL in the terminal
# that you can open in a browser to review similarity reports.
