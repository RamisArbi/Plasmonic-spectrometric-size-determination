import numpy as np

def analyze_fit(A, b, concentrations, diameters_nm):

    # Mean diameter
    total_conc = concentrations.sum()

    mean_size = np.sum(
        diameters_nm * concentrations
    ) / total_conc

    # PSD standard deviation
    size_std = np.sqrt(
        np.sum(concentrations * (diameters_nm - mean_size)**2)
        / total_conc
    )

    # Reconstructed spectrum
    fitted = A @ (concentrations / 1e9)

    # Residue
    res = b - fitted

    return mean_size, size_std, res, fitted