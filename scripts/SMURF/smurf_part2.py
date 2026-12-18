import scanpy as sc
import smurf as su
import pickle
import gzip
import torch

"""
Note: This script is adapted specifically to work with Space Ranger output segmentation.
Modify the paths according to the custom segmentation mask you are using.

Step 3 of 3: loads the data prepared by the analysis script, runs the SMURF
optimization and generates the final results.
"""

# Use the GPU if CUDA is available, otherwise fall back to the CPU
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

if device.type != "cuda":
    print("Warning: CUDA was not detected. The SMURF-full workflow may be impractically slow on CPU. Use the SMURF-lite tutorial instead if a GPU is not available.")


data_path = 'path_to_SpaceRanger_output_dir'
save_path = 'path_to_results_dir'

# -------------------------------------------------------------
# LOAD FILES
# -------------------------------------------------------------

# Define a function to load compressed pickles
def load_compressed_pickle(filename):
    """
    Load a Python object from a gzip-compressed pickle file.

    Inputs:
        filename (str): path of the compressed pickle file (.pkl.gz).

    Outputs:
        The object stored in the file (its type depends on what was saved).
    """
    with gzip.GzipFile(filename, 'rb') as f:
        return pickle.load(f)

# Prepared data saved by the previous script (compressed pickles)
spots_X_dic = load_compressed_pickle(save_path + 'spots_X_dic.pkl.gz')
celltypes_dic = load_compressed_pickle(save_path + 'celltypes_dic.pkl.gz')
cells_X_plus_dic = load_compressed_pickle(save_path + 'cells_X_plus_dic.pkl.gz')
nonzero_indices_dic = load_compressed_pickle(save_path + 'nonzero_indices_dic.pkl.gz')
nonzero_indices_toml = load_compressed_pickle(save_path + 'nonzero_indices_toml.pkl.gz')
cells_before_ml = load_compressed_pickle(save_path + 'cells_before_ml.pkl.gz')
groups_combined = load_compressed_pickle(save_path + 'groups_combined.pkl.gz')
spots_id_dic = load_compressed_pickle(save_path + 'spots_id_dic.pkl.gz')
spots_id_dic_prop = load_compressed_pickle(save_path + 'spots_id_dic_prop.pkl.gz')
pct_toml_dic = load_compressed_pickle(save_path + 'pct_toml_dic.pkl.gz')

# Filtered expression data (AnnData) saved by the previous script
adata = sc.read_h5ad(save_path + 'adata_filtered.h5ad')

# Results of the iterative arrangement (AnnData)
adatas_final = sc.read_h5ad(save_path + 'adatas.h5ad')

# Final cells saved by the iterative arrangement
with open(save_path + 'cells_final.pkl', 'rb') as f:
    cells_final = pickle.load(f)

# Spatial object 
with open(save_path + 'so.pkl', 'rb') as f:
    so = pickle.load(f)

# -------------------------------------------------------------
# OPTIMIZATION
# -------------------------------------------------------------
"""
Run the SMURF optimization on the selected device. It returns a dictionary
(spot_cell_dic) with the result of assigning the spots to the cells.
    - num_epochs: number of optimization iterations
    - learning_rate: optimizer step size
    - print_each: print progress every 100 epochs
    - epsilon: small constant used by the optimization
"""
spot_cell_dic = su.start_optimization(spots_X_dic, celltypes_dic, cells_X_plus_dic,
                                      nonzero_indices_toml, device,
                                      num_epochs=1000, learning_rate=0.1,
                                      print_each=100, epsilon=0.00001)

# Save the optimization result
with open(save_path + 'spot_cell_dic.pkl', 'wb') as f:
    pickle.dump(spot_cell_dic, f)                                                                                                               

# -------------------------------------------------------------
# PLOT RESULTS
# -------------------------------------------------------------

# Build the pixel-level cell map from the optimization result
su.make_pixels_cells(so, adata, cells_before_ml, spot_cell_dic,
                     spots_id_dic, spots_id_dic_prop, nonzero_indices_dic)

# Plot the result over the histological image and save it as a PDF
su.plot_results(so.image_temp(), so.pixels_cells, dpi=600,
                save=save_path + 'final_results.pdf')

# -------------------------------------------------------------
# FINAL DATA
# -------------------------------------------------------------

# Read the 2 µm binned expression matrix again 
adata1 = sc.read_10x_mtx(data_path +'outs/binned_outputs/square_002um/filtered_feature_bc_matrix')
# Keep only the bins (barcodes) in tissue
adata1 = adata1[so.df[so.df.in_tissue == 1]['barcode']].copy()

# Calculate the weight of each cell type (used to build the final data)
weight_to_celltype = su.calculate_weight_to_celltype(adatas_final, adata1, cells_final, so)

# Generate the final single-cell AnnData object from the optimization result
# (spots_X_dic and cells_before_ml_x are not needed here, so they are set to None)
adata_sc_final2 = su.get_finaldata(
    adata1, adatas_final, spot_cell_dic, weight_to_celltype, cells_before_ml,
    groups_combined, pct_toml_dic, nonzero_indices_dic,
    spots_X_dic=None, nonzero_indices_toml=nonzero_indices_toml,
    cells_before_ml_x=None, so=so)

# Save the final AnnData object
adata_sc_final2.write(save_path + 'adata_sc_final2.h5ad')

# Save the final spatial object
with open(save_path + 'so_final.pkl', 'wb') as f:
    pickle.dump(so, f)



