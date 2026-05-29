# Telecom KPI Analyzer

A small Python CLI project that reads telecom KPI data from JSON and prints a health report for each site.

## What It Checks

- Availability
- Throughput
- Drop rate

## Project Structure

```text
telecom-kpi-analyzer/
├── main.py
├── sample_data.json
└── README.md
```

## How to Run

From this folder:

```powershell
python main.py
```

## Example Output

```text
Telecom KPI Health Report
==========================

Site: ADD-001 - Addis Ababa
Status: HEALTHY
Availability: 99.72%
Throughput: 86.4 Mbps
Drop Rate: 0.28%
Finding: no major KPI issues
```

## Next Improvements

- Read KPI data from CSV.
- Save the report to a text file.
- Add command-line arguments.
- Add unit tests for threshold logic.
- Add AI-generated recommendations for unhealthy sites.
