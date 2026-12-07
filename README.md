# CGM Data Analysis & Glycemic Risk Index (GRI) Calculator

A comprehensive data analysis pipeline for processing Continuous Glucose Monitoring (CGM) datasets, calculating the Glycemic Risk Index (GRI), and performing sliding window analysis across multiple clinical databases.

## Overview

This project analyzes large-scale CGM patient data from multiple clinical databases, implementing sophisticated time-series analysis with sliding windows, date continuity validation, and statistical risk assessment. The pipeline processes over 100,000 patient records across 400+ patients, generating 63,000+ analytical windows.

## Features

- **Multi-Database Integration**: Import and process data from 4 distinct SQL databases
- **Glycemic Risk Index Calculation**: Weighted formula accounting for glucose value distributions
- **Sliding Window Analysis**: 14-day windows with consecutive day grouping
- **Alphabet Composition Analysis**: Letter distribution statistics for CGM patterns
- **Date Continuity Validation**: Automatic gap detection and handling
- **Multi-Format Export**: Results available in CSV, Excel, and JSON formats

## Databases Processed

| Database | Records | Patients | Description |
|----------|---------|----------|-------------|
| daily_bionic_profiles | ~25,000 | ~100 | Bionic pancreas CGM data |
| daily_pdap_profiles | 26,429 | 109 | PDAP clinical study data |
| daily_dclp3_profiles | 32,950 | 171 | DCLP3 clinical trial data |
| cgm_dclp5_index | 14,138 | 101 | DCLP5 index dataset |

## Glycemic Risk Index Formula

```
GRI = 3.0 × VLow% + 2.4 × Low% + 1.6 × VHigh% + 0.8 × High%
```

**Glucose Value Bands:**
- Very Low (VLow): < 54 mg/dL
- Low: 54 - 69 mg/dL
- In Range: 70 - 179 mg/dL
- High: 180 - 249 mg/dL
- Very High (VHigh): ≥ 250 mg/dL

## Project Structure

```
.
├── gri_analysis.py                    # Initial GRI analysis script
├── gri_all_patients_combined.py       # Combined analysis for all patients
├── gri_pdap_all_patients.py          # PDAP/DCLP3/DCLP5 analysis
├── import_sql.py                      # SQL database import utility
├── verify_import.py                   # Database verification script
├── check_date_continuity.py           # Date continuity validator
├── analyze_alphabet_mapping.py       # Alphabet pattern analyzer
├── generate_visualizations.py         # Data visualization generator
├── CV_Data_Analysis_Entry.md          # CV entry documentation
└── README.md                          # This file
```

## Installation

```bash
pip install pandas mysql-connector-python openpyxl matplotlib seaborn
```

## Usage

### Import SQL Database

```python
python import_sql.py
```

### Run GRI Analysis

```python
python gri_all_patients_combined.py
```

### Generate Visualizations

```python
python generate_visualizations.py
```

## Output Files

The analysis generates the following files for each database:

- `gri_all_patients_combined_14day_windows.csv` - Tabular results
- `gri_all_patients_combined_14day_windows.xlsx` - Excel workbook
- `gri_all_patients_combined_14day_windows.json` - JSON export

### Output Columns

- Patient_ID, Group, Window, Start_Date, End_Date
- GRI, Valid_Reading_Percent, Reliable
- Alphabet_String, Alphabet_Length
- Letter_Counts (comma-separated: W, L, D, E, G, F, H, V, X)
- Letter_Percentages (comma-separated with %)
- Band counts and percentages (VLow, Low, InRange, High, VHigh)
- Total_Valid_Readings, Total_Readings

## Key Statistics

- **Total Records Processed**: 100,000+
- **Total Patients**: 400+
- **Total Analytical Windows**: 63,000+
- **Date Continuity Groups**: Automatically identified and processed
- **Data Validation**: Gaps < 13 days skipped automatically

## Technical Stack

- **Python**: Core programming language
- **pandas**: Data manipulation and analysis
- **mysql-connector-python**: Database connectivity
- **openpyxl**: Excel file generation
- **matplotlib/seaborn**: Data visualization
- **MySQL**: Database management

## Analysis Pipeline

1. **Data Import**: SQL databases imported to MySQL
2. **Patient Identification**: Extract unique patient IDs
3. **Date Continuity Check**: Identify consecutive day groups
4. **Sliding Window Generation**: Create 14-day windows within groups
5. **GRI Calculation**: Apply weighted formula to each window
6. **Alphabet Analysis**: Calculate letter distribution statistics
7. **Export**: Generate CSV, Excel, and JSON outputs

## Example Results

Sample output showing GRI analysis for a single patient window:

```
Patient: 1 | Group: 1 | Window: 1
Date Range: 2020-11-06 to 2020-11-19
GRI: 45.67 | Valid Reading %: 98.2% | Reliable: True

Letter Distribution:
W: 2.5%, L: 4.7%, D: 9.6%, E: 11.2%, G: 6.2%, F: 8.9%, H: 26.1%, V: 23.3%, X: 9.0%

Band Distribution:
VLow: 0.5% | Low: 2.1% | InRange: 45.3% | High: 32.4% | VHigh: 19.7%
```

## License

This project is for educational and research purposes.

## Author

Data analysis project demonstrating proficiency in:
- Database management and SQL
- Python programming and automation
- Statistical analysis and time-series processing
- Data visualization and reporting
