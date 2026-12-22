import numpy as np
import pandas as pd
from instruConfig import cary_6000_light_path_cm, integrating_sphere_light_path_cm

def process_ext(cary_od):
    return cary_od / cary_6000_light_path_cm

def process_abs(sample_direct, sample_indirect,
                water_direct, water_indirect):

    sample_od = -np.log10(sample_direct / sample_indirect)
    water_od = -np.log10(water_direct / water_indirect)

    absorption = (sample_od - water_od) / integrating_sphere_light_path_cm

    return absorption



def align_and_combine(cary_wavelength, ext,
                      sphere_wavelength, absorb,
                      target_wavelength):

    # Convert to NumPy arrays
    cary_wavelength = np.asarray(cary_wavelength, dtype=float)
    sphere_wavelength = np.asarray(sphere_wavelength, dtype=float)
    target_wavelength = np.asarray(target_wavelength, dtype=float)

    ext = np.asarray(ext, dtype=float)
    absorb = np.asarray(absorb, dtype=float)

    # Sort wavelengths (required by np.interp)
    cary_order = np.argsort(cary_wavelength)
    sphere_order = np.argsort(sphere_wavelength)

    cary_wavelength = cary_wavelength[cary_order]
    ext = ext[cary_order]

    sphere_wavelength = sphere_wavelength[sphere_order]
    absorb = absorb[sphere_order]

    # Prevent extrapolation outside measured wavelengths
    if (target_wavelength.min() < max(cary_wavelength.min(), sphere_wavelength.min())
        or target_wavelength.max() > min(cary_wavelength.max(), sphere_wavelength.max())):
        raise ValueError("Target wavelengths exceed experimental range")

    # Check for duplicate wavelengths
    if (np.any(np.diff(cary_wavelength) <= 0)
        or np.any(np.diff(sphere_wavelength) <= 0)):
        raise ValueError("Duplicate or invalid wavelengths")

    # Interpolate to a common wavelength grid
    ext_interp = np.interp(target_wavelength, cary_wavelength, ext)
    abs_interp = np.interp(target_wavelength, sphere_wavelength, absorb)

    # Combine into one DataFrame
    experiment = pd.DataFrame({
        "wavelength_nm": target_wavelength,
        "ext_od": ext_interp,
        "abs_od": abs_interp
    })

    return experiment

def preprocess_experiment(raw_data, target_wavelength):

    # Step 1: Calculate extinction
    ext = process_ext(raw_data["cary_od"])

    # Step 2: Calculate absorption
    absorb = process_abs(
        raw_data["sample_direct"],
        raw_data["sample_indirect"],
        raw_data["water_direct"],
        raw_data["water_indirect"]
    )

    # Step 3: Interpolate and combine
    experiment = align_and_combine(
        raw_data["cary_wavelength"],
        ext,
        raw_data["sphere_wavelength"],
        absorb,
        target_wavelength
    )

    return experiment