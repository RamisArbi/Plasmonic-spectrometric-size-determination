from filePaths import get_file_paths
from inversion import build_linearSystem, build_linearSystem, fit_nnls, bootstrap_nnls
from readRowData import read_experiment, read_mie_library
from preprocess import preprocess_experiment
from analysis import analyze_fit
from plotFigure import plot_spectrum, plot_psd
from saveCSV import spectrumCSV, psdCSV

from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt

def get_all_experiment_row_data(exp_data_folder, size_folder):
    row_datas = {}
    for size in size_folder:
        full_folder = exp_data_folder / size
        # Get file paths
        exp_paths = get_file_paths(full_folder)
        # Read raw data
        raw_data = read_experiment(exp_paths)
        # save raw datas
        row_datas[size] = raw_data

    return row_datas

def get_all_mie_library(library_folder, library_name):
    library_data = {}
    for name in library_name:
        library_path = library_folder / name
        # Read Mie Library
        wavelength_nm, diameters_nm, mie_cross_sections_nm2 = read_mie_library(library_path)
        library_data[name] = (wavelength_nm, diameters_nm, mie_cross_sections_nm2)

    return library_data

def preprocess_all_experiments(row_datas, target_wavelength, size_folder):
    # Preprocess experimental spectra
    for size in size_folder:
        experiment = preprocess_experiment(row_datas[size], target_wavelength)
        row_datas[size] = experiment
    return row_datas

def analyze_all_modes(modes, all_library_data, all_preprocessed_row_datas):
    allModesData = {}

    for size in all_preprocessed_row_datas:
        experiment = all_preprocessed_row_datas[size]
        for library_name in all_library_data:
            for mode in modes:

                wavelength_nm, diameters_nm, mie_cross_sections_nm2 = all_library_data[library_name]
                
                # Build NNLS system
                A, b = build_linearSystem(mode=mode, experiment=experiment, cross_sections_nm2=mie_cross_sections_nm2, dilution_factor=10)

                # Run NNLS
                concentrations = fit_nnls(A, b)
                # Analyze fit
                mean_size, size_std, residue, fitted = analyze_fit(A, b, concentrations, diameters_nm)
                # bootstrap analysis
                np.random.seed(42)
                bootstrap_sizes, bootstrap_total_concs = bootstrap_nnls(A, b, fitted, diameters_nm, n_boot=2000)
                # for i in range(len(bootstrap_sizes)):
                #     print(f"Bootstrap sample {i}: size = {bootstrap_sizes[i]}, total conc = {bootstrap_total_concs[i]}")
                # print(len(bootstrap_sizes), len(bootstrap_total_concs))
                print(np.mean(bootstrap_sizes), np.mean(bootstrap_total_concs))
                std_bootstrap_sizes = np.std(bootstrap_sizes)
                std_bootstrap_total_concs = np.std(bootstrap_total_concs)

                # convert fitted spectrum to OD
                fitted_od = fitted / np.log(10)
                residue_od = residue / np.log(10)

                active = concentrations > 0
                active_sizes = diameters_nm[active]
                active_conc = concentrations[active]
                total_conc = concentrations.sum()
                active_frac = active_conc / total_conc * 100

                allModesData[(mode, size, library_name)] = {
                    "mean_size": mean_size,
                    "size_std": size_std,
                    "residue": residue,
                    "fitted": fitted,
                    "fitted_od": fitted_od,
                    "residue_od": residue_od,
                    "active_sizes": active_sizes,
                    "active_conc": active_conc,
                    "total_conc": total_conc,
                    "active_frac": active_frac,
                    "mean_bootstrap_sizes": np.mean(bootstrap_sizes),
                    "mean_bootstrap_total_concs": np.mean(bootstrap_total_concs),
                    "std_bootstrap_sizes": std_bootstrap_sizes,
                    "std_bootstrap_total_concs": std_bootstrap_total_concs
                    }
    return allModesData

def process_and_plot(all_library_data, all_preprocessed_row_datas, allModesData, modes, PROJECT_DIR, output_folder, dpi):
    for library_name in all_library_data:
        for size in all_preprocessed_row_datas:
            experiment = all_preprocessed_row_datas[size]
            mode_data = {}

            for mode in modes:
                result = allModesData[(mode, size, library_name)]
                mode_data[mode] = result

                plot_spectrum(
                    mode=mode,
                    experiment=experiment,
                    fitted_od=result["fitted_od"],
                    residue=result["residue_od"],
                    size_folder=size,
                    library_name=library_name,
                    PROJECT_DIR=PROJECT_DIR,
                    output_folder=output_folder,
                    dpi=dpi
                )

                plot_psd(
                    mode=mode,
                    mean_size=result["mean_size"],
                    active_sizes=result["active_sizes"],
                    active_conc=result["active_conc"],
                    total_conc=result["total_conc"],
                    active_frac=result["active_frac"],
                    mean_bootstrap_sizes=result["mean_bootstrap_sizes"],
                    mean_bootstrap_total_concs=result["mean_bootstrap_total_concs"],
                    std_bootstrap_sizes=result["std_bootstrap_sizes"],
                    std_bootstrap_total_concs=result["std_bootstrap_total_concs"],
                    size_folder=size,
                    library_name=library_name,
                    PROJECT_DIR=PROJECT_DIR,
                    output_folder=output_folder,
                    dpi=dpi
                )

def save_csv(all_library_data, all_preprocessed_row_datas, allModesData, modes, PROJECT_DIR, output_folder):
    for library_name in all_library_data:
        for size in all_preprocessed_row_datas:
            experiment = all_preprocessed_row_datas[size]
            mode_data = {}
            for mode in modes:
                result = allModesData[(mode, size, library_name)]
                mode_data[mode] = result
            spectrumCSV(
                experiment, mode_data, size, library_name, PROJECT_DIR, output_folder
            )
            psdCSV(
                mode_data, size, library_name, PROJECT_DIR, output_folder
            )
            
if __name__ == "__main__":

    # Define project folder paths
    PROJECT_DIR = Path(r"/Users/rongfei/Documents/VS Code/Plasmonic-Spectrometric-Size-Determination_dev/v4")
    output_folder = PROJECT_DIR / "2_Results"

    # Define experimental data folder
    exp_data_folder = PROJECT_DIR / "1_Row_datas"
    size_folder = ["60+100nm"] #"12nm","30nm","45nm","60nm","80nm","100nm","60+100nm"
    row_datas = get_all_experiment_row_data(exp_data_folder, size_folder)
    print(row_datas.keys())

    # Define Mie library path

    library_folder = PROJECT_DIR / "0_Libraries" / "5_300nm"

    library_name = [
    # Libraries of RI in 5-120nm
    # bulk
    # "gold_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Johnson_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # # Thin film
    # "Yakubovsky-4nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-6nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-9nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-25nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-53nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-117nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # "Rosenblatt-11nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Rosenblatt-21nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Rosenblatt-44nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # "Lemarchand-3.96nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Lemarchand-4.62nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Lemarchand-5.77nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Lemarchand-11.7nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # # Nanoparticles
    # "Klinavicius-7.2nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-11.4nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-19.7nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-30.4nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-40.0nm_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # # Simulations
    # "Rakic-BB_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Rakic-LD_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # "Werner-DFT_Au_water_d5to120nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # Libraries of RI in 5-300nm
    # bulk
    "gold_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Johnson_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # Thin film
    # "Yakubovsky-4nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-6nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-9nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-25nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-53nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Yakubovsky-117nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # "Rosenblatt-11nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Rosenblatt-21nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Rosenblatt-44nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # "Lemarchand-3.96nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Lemarchand-4.62nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Lemarchand-5.77nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Lemarchand-11.7nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # # Nanoparticles
    # "Klinavicius-7.2nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-11.4nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-19.7nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-30.4nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Klinavicius-40.0nm_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # # Simulations
    # "Rakic-BB_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",
    # "Rakic-LD_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",

    # "Werner-DFT_Au_water_d5to300nm_dStep0.5_lambda400to800nm_lStep1.csv",





    ]

    all_library_data = get_all_mie_library(library_folder, library_name)
    print(all_library_data.keys())

    # Preprocess all experimental data to match the target wavelength grid
    target_wavelength = np.arange(400, 801, 1) # Target wavelength grid
    all_preprocessed_row_datas = preprocess_all_experiments(row_datas, target_wavelength, size_folder)
    print(all_preprocessed_row_datas.keys())

    # Analyze all modes for the preprocessed experimental data against the Mie library
    modes = ["ext", "abs", "both"]
    allModesData = analyze_all_modes(modes, all_library_data, all_preprocessed_row_datas)
    print(allModesData.keys())

    # Plot results 
    process_and_plot(all_library_data, all_preprocessed_row_datas, allModesData, modes, PROJECT_DIR, output_folder, dpi=300)
    # plt.show()
    # save results
    save_csv(all_library_data, all_preprocessed_row_datas, allModesData, modes, PROJECT_DIR, output_folder)
