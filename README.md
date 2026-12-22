# NNLS fitting notebooks of UV/Vis spectra of Gold Nanoparticles

The data and code provided here is provided as a supplementary tool as used in a submitted research paper, please refer to the end of the document for citation details.

The notebook requires JupyterLab. You can use it in VS Code with Jupyter
installed or use Jupyter through Anaconda.

It is recommended to install the program in a new virtual environment, but
this is not necessary as long as the required packages are installed.
The instructions below are adapted for a Jupyter installation on Anaconda.

1. Activate your virtual environment.
2. Start a terminal, change to the notebook folder, and install the required
   packages:

   ```bash
   cd "PATH TO NOTEBOOK FOLDER"
   pip install -r requirements.txt
   ```

3. Launch the notebook:

   ```bash
   jupyter lab NNLS_notebook.ipynb
   ```

4. Run all cells in order, starting with the package check.
5. In section 2, edit `size_folder` to select sample folders from
   `1_Row_datas`, for example `"80nm"`. Each selected folder must contain:
   - one Cary extinction file (`.csv` or `.xlsx`);
   - one file whose name contains `_direct_`;
   - one file whose name contains `_indirect_`;
   - one file beginning with `water_direct_`;
   - one file beginning with `water_indirect_`.

   The four non-Cary files are expected to be semicolon-delimited integrating
   sphere `.TXT` files with eight header rows.

6. In section 3, choose the appropriate library directory. Add the exact Mie
   CSV filenames to `library_name`. The folder choice and filenames must refer
   to the same diameter range.
7. In section 4, set:
   - `target_wavelength`: keep it within the wavelength ranges of both the
     experimental measurements and selected Mie libraries. The default is every
     nanometer from 400 through 800 nm.
   - `modes`: use `"ext"` (extinction only), `"abs"` (absorption only),
     and/or `"both"`.
   - `output_folder`: the default is `2_Results`.
   - `dpi`: image resolution, with 300 as the default.
8. Run the final cell. The analysis performs 2,000 bootstrap fits per sample,
   library, and mode, so multiple selections can take significant time.
9. Review the generated files under `2_Results/<sample>/<library-name>/`. The
   notebook writes spectrum and PSD PNG plots plus:
   - `<sample>_spectrum.csv`: measured and fitted spectra;
   - `<sample>_psd.csv`: active particle sizes, concentrations, and fit
     statistics.

## Troubleshooting

- Ensure selected sample folders have exactly one Cary `.csv`/`.xlsx` and four
  integrating sphere `.TXT` files recognized by the required names.
- If a wavelength-range error occurs, narrow `target_wavelength` to the overlap
  of the Cary, sphere, and Mie data.
- If Python cannot import the project modules, confirm the nine `.py` files are
  beside the notebook and restart the kernel from this folder.

Please reference any use of this code using the citation below:
Larraga-Urdaz, A. L., Zatko, D., Zhang, R., Madirov, E., Arbi, R., Hildebrandt, N. "Simple Fitting Approach to Determine Concentrations and Sizes of Gold Nanoparticles from UV-Vis Spectra". In Submission.

For any issues/comments regarding this code or data, please contact one of the following corresponding authors:
Andrea Lizette Larraga-Urdaz larragaa@mcmaster.ca
Niko Hildebrandt hildebrandt@mcmaster.ca