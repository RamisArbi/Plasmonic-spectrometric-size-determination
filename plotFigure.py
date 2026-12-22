import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

def plot_spectrum(mode, experiment, fitted_od, residue, size_folder, library_name, PROJECT_DIR, output_folder, dpi):
    library_stem = Path(library_name).stem
    library_label = library_stem.split("_")[0]
    title_prefix = f"{size_folder} - {library_label}"
    output_dir = Path(output_folder) / size_folder / library_stem
    output_dir.mkdir(parents=True, exist_ok=True)

    # define the number of data points
    wavelength = experiment["wavelength_nm"].to_numpy()
    n = len(wavelength)

    if mode == "ext":
        #Plot extinction only     
        plt.figure(figsize=(16, 4))
        #Plot extinction spectrum
        plt.subplot(1, 2, 1)
        plt.plot(wavelength, experiment["ext_od"], label="Ext Experiment")
        plt.plot(wavelength, fitted_od, "--", label=f"{library_label} {mode} only Fitting")
        plt.title(f"{title_prefix} - {mode}-only Fitting")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("OD")
        plt.legend()
        #Plot extinction only residue
        plt.subplot(1, 2, 2)
        plt.plot(wavelength, residue, label="Ext Residue")
        plt.plot(wavelength, experiment["ext_od"] - fitted_od[:n], "--", label="Ext Residue check")
        plt.title(f"{title_prefix} - {mode}-only Residue")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("Residual (OD)")
        plt.legend()
        # Save the figure
        plt.savefig(output_dir / f"{size_folder}_{mode}-only_spectrum.png", dpi=dpi)
        #plt.close()

    elif mode == "abs":
        #Plot absorption only
        plt.figure(figsize=(16, 4))
        #Plot absorption spectrum
        plt.subplot(1, 2, 1)
        plt.plot(wavelength, experiment["abs_od"], label="Abs Experiment")
        plt.plot(wavelength, fitted_od, "--", label=f"{library_label}-{mode}-Abs Fitting")
        plt.title(f"{title_prefix} - {mode}-only Fitting")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("OD")
        plt.legend()
        #Plot absorption residue
        plt.subplot(1, 2, 2)
        plt.plot(wavelength, residue, label="Abs only Residue")
        plt.plot(wavelength, experiment["abs_od"] - fitted_od, "--", label="Abs only Residue check")
        plt.title(f"{title_prefix} - {mode}-only Residue")
        plt.xlabel("Wavelength (nm)")   
        plt.ylabel("Residual (OD)")
        plt.legend()
        # Save the figure
        plt.savefig(output_dir / f"{size_folder}_{mode}-only_spectrum.png", dpi=dpi)
        #plt.close()

    elif mode == "both":
         #Plot extinction       
        plt.figure(figsize=(16, 4))
        #Plot extinction spectrum
        plt.subplot(1, 2, 1)
        plt.plot(wavelength, experiment["ext_od"], label="Ext Experiment")
        plt.plot(wavelength, fitted_od[:n], "--", label=f"{library_label}-{mode}-Ext Fitting")
        plt.title(f"{title_prefix} - {mode}-Ext Fitting")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("OD")
        plt.legend()
        #Plot extinction residue
        plt.subplot(1, 2, 2)
        plt.plot(wavelength, residue[:n], label="Ext Residue")
        plt.plot(wavelength, experiment["ext_od"] - fitted_od[:n], "--", label="Ext Residue check")
        plt.title(f"{title_prefix} - {mode}-Ext Residue")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("Residual (OD)")
        plt.legend()
        # Save the figure
        plt.savefig(output_dir / f"{size_folder}_{mode}-ext_spectrum.png", dpi=dpi)
        #plt.close()

        #Plot absorption
        plt.figure(figsize=(16, 4))
        #Plot absorption spectrum
        plt.subplot(1, 2, 1)
        plt.plot(wavelength, experiment["abs_od"], label="Abs Experiment")
        plt.plot(wavelength, fitted_od[n:], "--", label=f"{library_label}-{mode}-Abs Fitting")
        plt.title(f"{title_prefix} - {mode}-Abs Fitting")
        plt.xlabel("Wavelength (nm)")
        plt.ylabel("OD")
        plt.legend()
        #Plot absorption residue
        plt.subplot(1, 2, 2)
        plt.plot(wavelength, residue[n:], label="Abs Residue")
        plt.plot(wavelength, experiment["abs_od"] - fitted_od[n:], "--", label="Abs Residue check")
        plt.title(f"{title_prefix} - {mode}-Abs Residue")
        plt.xlabel("Wavelength (nm)")   
        plt.ylabel("Residual (OD)")
        plt.legend()
        output_dir = Path(output_folder) / size_folder / library_stem
        output_dir.mkdir(parents=True, exist_ok=True)
        # Save the figure
        plt.savefig(output_dir / f"{size_folder}_{mode}-abs_spectrum.png", dpi=dpi)
        #plt.close()





def plot_psd(mode, mean_size, active_sizes, active_conc, total_conc, active_frac, mean_bootstrap_sizes, mean_bootstrap_total_concs, std_bootstrap_sizes, std_bootstrap_total_concs, size_folder, library_name, PROJECT_DIR, output_folder, dpi):
    library_stem = Path(library_name).stem
    library_label = library_stem.split("_")[0]
    output_dir = Path(output_folder) / size_folder / library_stem
    output_dir.mkdir(parents=True, exist_ok=True)
    plt.figure(figsize=(10, 6))

    # Assign different colors to active sizes
    colors = plt.get_cmap("tab10")(np.arange(len(active_sizes)) % 10)

    # Plot bars
    bars = plt.bar(active_sizes,active_conc,width=1,color=colors)
    plt.xlim(0, 130)
    # title and labels
    plt.title(f"{size_folder} - {library_label} - {mode}")
    plt.xlabel("Diameter (nm)")
    plt.ylabel("Concentration (NPs/mL)")

    # summary text
    summary_text = (
        f"mean size = {mean_size:.2f} nm\n"
        f"total conc = {total_conc:.2e} NPs/mL (100%)\n"
        f"mean bootstrap sizes = {mean_bootstrap_sizes:.2f} nm\n"
        f"mean bootstrap total concs = {mean_bootstrap_total_concs:.2e} NPs/mL\n"
        f"std bootstrap sizes = {std_bootstrap_sizes:.2f} nm\n"
        f"std bootstrap total concs = {std_bootstrap_total_concs:.2e} NPs/mL"
        
    )

    plt.text(
        0,1,
        summary_text,
        transform=plt.gca().transAxes,
        fontsize=14,
        va="top"
    )

    # legend labels for each active size
    legend_labels = [
        f"{size:.1f} nm: {conc:.2e} NPs/mL ({frac:.2f}%)"
        for size, conc, frac in zip(active_sizes, active_conc, active_frac)
    ]

    plt.legend(
        bars,
        legend_labels,
        loc="upper center",
        bbox_to_anchor=(0.62, 0.83),
        frameon=False,
        fontsize=12
    )

    plt.tight_layout()
    # Save the figure
    output_dir = Path(output_folder) / size_folder / library_stem
    output_dir.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_dir / f"{size_folder}_{mode}-psd.png", dpi=dpi)
    #plt.close()

