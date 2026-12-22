import pandas as pd
from pathlib import Path

def spectrumCSV(experiment, allModesData, size_folder, library_name, PROJECT_DIR, output_folder):
    # define the number of data points
    wavelength = experiment["wavelength_nm"].to_numpy()
    n = len(wavelength)
    # Create a DataFrame to hold the data
    df = pd.DataFrame({
        'Sample': size_folder,
        'Library': library_name,
        'Wavelength (nm)': experiment["wavelength_nm"],
        'Experimental ext (OD)': experiment["ext_od"],
        'Experimental abs (OD)': experiment["abs_od"],
    })

    if "ext" in allModesData:
        df['Fitted ext only (OD)'] = allModesData["ext"]["fitted_od"]
        df['Residue ext (OD)'] = allModesData["ext"]["residue_od"]

    if "abs" in allModesData:
        df['Fitted abs only (OD)'] = allModesData["abs"]["fitted_od"]
        df['Residue abs (OD)'] = allModesData["abs"]["residue_od"]

    if "both" in allModesData:
        df['Fitted ext both (OD)'] = allModesData["both"]["fitted_od"][:n]
        df['Residue ext both (OD)'] = allModesData["both"]["residue_od"][:n]
        df['Fitted abs both (OD)'] = allModesData["both"]["fitted_od"][n:]
        df['Residue abs both (OD)'] = allModesData["both"]["residue_od"][n:]

    # Define the filename based on the mode
    filename = f"{size_folder}_spectrum.csv"

    # Save to CSV
    output_dir = Path(output_folder) / size_folder / Path(library_name).stem
    output_dir.mkdir(parents=True, exist_ok=True)
    filepath = output_dir / filename
    
    df.to_csv(filepath, index=False)

def psdCSV(allModesData, size_folder, library_name, PROJECT_DIR, output_folder):
    columns = {
        "Sample": size_folder,
        "Library": library_name,
    }
    mode_labels = {"ext": "Ext-only", "abs": "Abs-only", "both": "Both"}
    for mode, label in mode_labels.items():
        if mode not in allModesData:
            continue
        result = allModesData[mode]
        columns[f"{label} Active Sizes (nm)"] = pd.Series(result["active_sizes"])
        columns[f"{label} Active Concentrations (NPs/mL)"] = pd.Series(result["active_conc"])
        columns[f"{label} Active Fractions (%)"] = pd.Series(result["active_frac"])
        columns[f"{label} Mean Size (nm)"] = pd.Series([result["mean_size"]])
        columns[f"{label} Size Std (nm)"] = pd.Series([result["size_std"]])
        columns[f"{label} Mean Bootstrap Sizes (nm)"] = pd.Series([result["mean_bootstrap_sizes"]])
        columns[f"{label} Mean Bootstrap Total Concentrations (NPs/mL)"] = pd.Series([result["mean_bootstrap_total_concs"]])
        columns[f"{label} Std Bootstrap Sizes (nm)"] = pd.Series([result["std_bootstrap_sizes"]])
        columns[f"{label} Std Bootstrap Total Concentrations (NPs/mL)"] = pd.Series([result["std_bootstrap_total_concs"]])
    

    # Series align different mode lengths and leave empty cells where needed.
    df = pd.DataFrame(columns)

    # Define the filename based on the mode
    filename = f"{size_folder}_psd.csv"

    # Save to CSV
    output_dir = Path(output_folder) / size_folder / Path(library_name).stem
    output_dir.mkdir(parents=True, exist_ok=True)
    filepath = output_dir / filename
    
    df.to_csv(filepath, index=False)
