import scanpy as sc
import smurf as su
import pickle
import copy
import gzip

"""
Note: This script is adapted specifically to work with Space Ranger output segmentation.
Modify the paths according to the custom segmentation mask you are using.
"""

data_path = 'path_to_SpaceRanger_output_dir'
save_path = 'path_to_results_dir'

# Load the spatial object (so) saved by the script create_spatial_object.py
with open(save_path + 'so.pkl', 'rb') as file:
    so = pickle.load(file)

# Read the 2 µm binned expression matrix into an AnnData object
# Resolution can be changed according to your main objective
adata = sc.read_10x_mtx(data_path +'outs/binned_outputs/square_002um/filtered_feature_bc_matrix')
adata = copy.deepcopy(adata[so.df[so.df.in_tissue == 1]['barcode']]) # Keep only the bins (barcodes) that are in tissue

sc.pp.filter_genes(adata, min_counts=1000) # Remove genes with fewer than 1000 total count

su.nuclei_rna(adata,so) # Assign the RNA expression of the bins to the segmented nuclei
adata_sc = copy.deepcopy(so.final_nuclei)

sc.pp.filter_cells(adata_sc, min_counts=5) # Remove nuclei with fewer than 5 total counts
adata_raw = copy.deepcopy(adata_sc)

# Single-cell analysis of the nuclei data (clustering at the given resolution)
adata_sc = su.singlecellanalysis(adata_sc, resolution=1) 

# Iterative arrangement of the results; saves its outputs in save_folder
su.itering_arragement(adata_sc, adata_raw, adata, so, resolution=1, save_folder = save_path, show = True, keep_previous = False)

# Load the results of the iterative arrangement
adatas_final = sc.read_h5ad(save_path +'adatas.h5ad')

with open(save_path +'cells_final.pkl', 'rb') as file:
    cells_final = pickle.load(file)

with open(save_path +'weights_record.pkl', 'rb') as file:
    weights_record = pickle.load(file)

# Prepare the data structures used afterwards (limited to 6000 cells at most)
(pct_toml_dic, spots_X_dic, celltypes_dic, cells_X_plus_dic, nonzero_indices_dic, nonzero_indices_toml, cells_before_ml, cells_before_ml_x, groups_combined, spots_id_dic, spots_id_dic_prop) = su.make_preparation(cells_final, so_3_4, adatas_final, adata, weights_record, maximum_cells=6000)


def save_compressed_pickle(data, filename):
    """
    Save any Python object as a gzip-compressed pickle file.
    
    Inputs:
        data: object to save.
        filename (str): path of the output file (.pkl.gz).
    
    Outputs:
        None: the result is the file written to disk.
    """
    with gzip.GzipFile(filename, 'wb') as f:
        pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)

# Save the prepared data
save_compressed_pickle(spots_X_dic, save_path + "spots_X_dic.pkl.gz")
save_compressed_pickle(celltypes_dic, save_path + "celltypes_dic.pkl.gz")
save_compressed_pickle(nonzero_indices_dic, save_path + "nonzero_indices_dic.pkl.gz")
save_compressed_pickle(nonzero_indices_toml, save_path + "nonzero_indices_toml.pkl.gz")
save_compressed_pickle(cells_X_plus_dic, save_path + "cells_X_plus_dic.pkl.gz")
save_compressed_pickle(cells_before_ml, save_path + "cells_before_ml.pkl.gz")
save_compressed_pickle(cells_before_ml_x, save_path + "cells_before_ml_x.pkl.gz")
save_compressed_pickle(groups_combined, save_path + "groups_combined.pkl.gz")
save_compressed_pickle(spots_id_dic, save_path + "spots_id_dic.pkl.gz")
save_compressed_pickle(spots_id_dic_prop, save_path + "spots_id_dic_prop.pkl.gz")
save_compressed_pickle(pct_toml_dic, save_path + 'pct_toml_dic.pkl.gz')

adata.write(save_path + 'adata_filtered.h5ad') # Save the filtered AnnData object

with open(save_path + 'so.pkl', 'wb') as f:
    pickle.dump(so, f)