# Data Preparation Toolkit

![Project Status](https://img.shields.io/badge/status-active-success.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Version](https://img.shields.io/badge/version-1.0-blue.svg)

## Overview

In measurement and signal analytics, we repeatedly prepare measured datasets (numeric series or grids) from sensors and instruments—force, torque, vibration, AE, surface profiles/height maps (e.g., laser or stylus scans), etc. We clean raw files, remove unnecessary metadata, select only the needed channels, segment data, sample/re-sample (with constant or random delays), find peaks, and more. These tasks happen in almost every project and are often rebuilt from scratch.

This tool aims to centralize that work: a shared, continuously improving set of utilities to wrangle measured numeric datasets under one roof—reducing duplication, speeding up iteration, and enabling consistent, reproducible workflows. “Signal” here is inclusive shorthand for any measured numeric dataset from sensors or instruments (series or grids alike)—force, torque, acceleration, AE, surface profiles/height maps, and similar.

**Goal**: Ensure generalizable handling of diverse raw signal formats (varying by experiment, sensor, motive) under a unified, extensible toolkit.

---

## Project Structure

```text
Data-Preparation-Toolkit/
│
│   [CORE CONFIGURATION & DOCUMENTATION]
├── LICENSE                     # Project license terms and conditions
├── README.md                   # Project documentation and setup instructions
├── requirements.txt            # Python dependencies for the tools
├── version.py                  # Current version of the toolkit
└── .gitignore                  # Git ignore rules for virtual environments and caches
│
│   [AUTOMATION SCRIPTS]
├── setup.bat                   # One-time script to create environment and install packages
└── run_launcher.bat            # Quick launcher script to start the toolkit anytime
│
│   [CORE PYTHON APPLICATIONS]
├── launcher.py                 # Central dashboard with buttons to run specific tools
├── data-inserter.py            # Add metadata and insert columns (single or batch)
├── loader-parser-viewer.py     # Load raw signal files, parse/select columns, view plots
├── peak-finder.py              # Peak detection (maxima / minima / both) with optional constraints
├── sampler.py                  # Sampling with constant or random delays
├── segmentation-roi.py         # ROI-based segmentation utilities
├── segmentation-roi-multi.py   # Multi-channel ROI segmentation with synchronized subplots
└── segmentation-threshold.py   # Threshold/rule-based segmentation utilities
│
│   [GRAPHICAL ASSETS]
├── icon-png.ico                # App icon for Windows application windows (preferred)
└── icon.png                    # Fallback icon for window instances
```

---

## Install & Run (Windows)

To ensure strict scientific reproducibility and avoid library dependency errors, please follow these exact steps.

### Step 1: Install a Verified Python Version
This toolkit is optimized and strictly verified for specific Python 3.12 micro-releases. The setup process intentionally blocks older micro-releases (e.g., 3.12.3) as well as newer lines (3.13+) to prevent library dependency errors. 

Please download and install one of the following verified releases:
*   [Python 3.12.6 (Windows 64-bit Direct Link)](https://www.python.org/ftp/python/3.12.6/python-3.12.6-amd64.exe)
*   [Python 3.12.10 (Windows 64-bit Direct Link)](https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe)

⚠️ **CRITICAL INSTALLATION INSTRUCTIONS:**
When the Python installer window opens, you **must** check the following boxes before clicking **Install Now**:
1. Check **"Use admin privileges when installing py.exe"**
2. Check **"Add python.exe to PATH"**

### Step 2: Download the Toolkit
Click the direct download link below to get the project files immediately:

📥 **[Download Toolkit (ZIP)](https://github.com/commons-repo/003-data-preparation-toolkit/archive/refs/heads/main.zip)**

Once downloaded, **Extract the ZIP file contents to a convenient location on your computer**.

### Step 3: Run the Setup Script
Open the extracted folder, locate the file named `setup.bat`, and double-click it. 

If Step 1 was completed correctly, the script will automatically:
*   Verify your Python environment matches the strict requirements.
*   Create an isolated virtual environment (`myenv`) in the same folder.
*   Install all required dependencies from `requirements.txt`.

Please wait for the automated installation process to complete.

### Step 4: Complete Setup
Once the setup is successfully completed, the command prompt window will display a completion message advising you that you can now run the toolkit. Press any key to close the setup window.

### Step 5: Launch the Toolkit
Locate the `run_launcher.bat` file in the same folder and double-click it. This will open the central toolkit launcher, granting you access to all available tools.

> ℹ️ **Note:** The `setup.bat` process only needs to be run once. For all future uses, you only need to double-click `run_launcher.bat` to start the software.

---

## Sample Data

To test the toolkit and verify its functionality, you can download the official benchmarking datasets used in our research:

📥 **[Access Sample Data Portal](https://commons-repo.github.io/003-sample-data/)**

The portal provides sample data across several manufacturing experiments:
1. **Micro-Drilling Experiments** 
2. **End Milling Experiments**
3. **Turning Experiments** 
4. **Grinding Experiments** 

---

### Using the Tools

Each tool includes built-in help documentation. Look for the **"ℹ About This Tool"** button at the bottom of each tool window for:

- Tool purpose and use cases
- Step-by-step workflow guide
- Parameter explanations
- Output format details

The launcher also includes an **"About"** button with project overview and team credits.

### Typical Workflow

1. **Load data** using the Loader-Parser-Viewer tool
2. **Parse data** as per requirement using the same Loader-Parser-Viewer tool
3. **Segment** your data using one of the segmentation tools (ROI or threshold-based)
4. **Process** using sampler, peak-finder, or data-inserter as needed
5. **Export** results for further analysis

## Batch Processing

Several tools now support batch runs:

- **loader-parser-viewer.py**: Batch parse/select/export using current settings across a folder of .txt/.csv files.
- **segmentation-threshold.py**: Folder-based threshold segmentation (already batch).
- **sampler.py**: Use the **Batch Process** button to apply current sampling settings to all .txt/.csv files in a folder.
- **peak-finder.py**: Use the **Batch Process** button to apply current peak settings to all .txt/.csv files in a folder.
- **data-inserter.py**: Batch add metadata and/or insert a generated column across all files in a folder.

Other tools remain interactive (e.g., ROI-based segmentation is intentionally manual).

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Developers

- Angkush Kumar Ghosh – Lead Developer; Assistant Professor, Kitami Institute of Technology (Japan). Architecture, core feature implementation, ongoing module development and integration.
- 小河原 悠 (Kogawara Yu) – Contributor and Tester; 4th-year undergraduate student (Machine Intelligence & Biomechanics Course, Kitami Institute of Technology). Implemented rule/threshold-based segmentation module.
- Saman Fattahi – Contributor and Tester; Postdoctoral Researcher, KSF – Institute for Advanced Manufacturing, Furtwangen University (Germany). Broad experimental signal validation across sensor types and acquisition contexts.

## Research & Citation

This toolkit and sample datasets accompany our research work:
> **Systematizing Data Preparation in Smart Manufacturing via Axiomatic Design: A Toolkit Integrating GUI and Agentic AI**

For detailed methodologies, toolkit implementations, and experimental setups, please refer to the article available at:  
DOI: [10.21203/rs.3.rs-8872511/v1](https://doi.org/10.21203/rs.3.rs-8872511/v1)

