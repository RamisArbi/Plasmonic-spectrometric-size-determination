import numpy as np
from scipy.optimize import nnls

def build_linearSystem(mode, experiment, cross_sections_nm2, dilution_factor):

    if mode == "ext":
        # Experimental spectra
        ext = experiment["ext_od"].to_numpy()
        b = ext * np.log(10)
        # Mie cross sections
        A = cross_sections_nm2[0] 

    elif mode == "abs":
        # Experimental spectra
        absorb = experiment["abs_od"].to_numpy()
        b = absorb * np.log(10)
        # Mie cross sections
        A = cross_sections_nm2[1] 

    elif mode == "both":   
        # Experimental spectra
        ext = experiment["ext_od"].to_numpy()
        absorb = experiment["abs_od"].to_numpy()
        b = np.concatenate((ext, absorb)) * np.log(10)

        # Mie cross sections
        A = np.vstack((cross_sections_nm2[0],cross_sections_nm2[1]))

    else:
        raise ValueError("Invalid mode.")
    
    # convert nm² to cm² and concentration scaled by 1e9
    A = A * 1e-14 * 1e9 / dilution_factor

    return A, b


def fit_nnls(A, b):

    weights, residual_norm = nnls(A, b, maxiter=10000)

    concentrations = weights * 1e9

    return concentrations

def bootstrap_nnls(A, b, fitted, diameters_nm, n_boot):

    residuals = b - fitted
    rms = np.std(residuals)

    bootstrap_sizes = []
    bootstrap_total_concs = []

    for i in range(n_boot):

        # Random baseline offset
        offset = np.random.uniform(-rms, rms)

        # no negative values allowed
        b_boot = np.maximum(b + offset, 0)

        # Refit using NNLS
        conc_boot = fit_nnls(A, b_boot)

        # Calculate mean particle size
        total = conc_boot.sum()

        if total > 0:
            mean_size = (diameters_nm * conc_boot).sum() / total

            bootstrap_sizes.append(mean_size)
            bootstrap_total_concs.append(total)
            
    return np.array(bootstrap_sizes), np.array(bootstrap_total_concs)