import pandas as pd
import numpy as np


from pathlib import Path
import pandas as pd

def read_cary(file_path):

    file_path = Path(file_path)

    if file_path.suffix.lower() == ".csv":
        df = pd.read_csv(file_path, header=1)

    elif file_path.suffix.lower() == ".xlsx":
        df = pd.read_excel(file_path, header=1)

    else:
        raise ValueError("Unsupported Cary file format")

    # Remove completely empty columns
    df = df.dropna(axis=1, how="all")

    wavelength = pd.to_numeric(df.iloc[:, -2], errors="coerce")
    od = pd.to_numeric(df.iloc[:, -1], errors="coerce")

    valid = wavelength.notna() & od.notna()

    return wavelength[valid].to_numpy(), od[valid].to_numpy()

def read_integrating_sphere(path):
    wavelength, intensity = np.loadtxt(
        path,
        delimiter=";",
        skiprows=8,
        usecols=(0, 4),
        unpack=True
    )

    return wavelength, intensity

import numpy as np

def read_experiment(paths):

    # Read Cary
    cary_wavelength, cary_od = read_cary(paths["cary"])

    # Read integrating sphere
    sphere_wavelength, sample_direct = read_integrating_sphere(paths["sample_direct"])
    wl_si, sample_indirect = read_integrating_sphere(paths["sample_indirect"])
    wl_wd, water_direct = read_integrating_sphere(paths["water_direct"])
    wl_wi, water_indirect = read_integrating_sphere(paths["water_indirect"])

    # Check wavelength consistency
    for wl in (wl_si, wl_wd, wl_wi):
        if not np.array_equal(sphere_wavelength, wl):
            raise ValueError("Integrating sphere wavelengths do not match")

    # Organize raw data
    raw_data = {
        "cary_wavelength": cary_wavelength,
        "cary_od": cary_od,
        "sphere_wavelength": sphere_wavelength,
        "sample_direct": sample_direct,
        "sample_indirect": sample_indirect,
        "water_direct": water_direct,
        "water_indirect": water_indirect
    }

    return raw_data

import csv
import numpy as np


def read_mie_library(file_path):

    # Read CSV
    with open(file_path, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.reader(f))

    # Read diameters
    diameters_nm = np.array(rows[0][1:], dtype=float)

    # Find section positions
    ext_row = rows.index(["ext"])
    abs_row = rows.index(["abs"])
    sca_row = rows.index(["sca"])

    # Read cross sections
    ext = np.array(rows[ext_row + 1:abs_row], dtype=float)
    absorb = np.array(rows[abs_row + 1:sca_row], dtype=float)
    sca = np.array(rows[sca_row + 1:], dtype=float)

    # Extract wavelengths
    wavelength_nm = ext[:, 0]

    # Check wavelength consistency
    if not (
        np.array_equal(wavelength_nm, absorb[:, 0])
        and np.array_equal(wavelength_nm, sca[:, 0])
    ):
        raise ValueError("Mie library wavelengths do not match")

    # Combine cross sections
    cross_sections_nm2 = np.stack((
        ext[:, 1:],
        absorb[:, 1:],
        sca[:, 1:]
    ))

    return wavelength_nm, diameters_nm, cross_sections_nm2