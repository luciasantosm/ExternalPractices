import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import scanpy as sc
import anndata
import smurf as su
import pickle
import copy
import gzip
import os
import torch


device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

print(device)

if device.type != "cuda":
    print("Warning: CUDA was not detected. The SMURF-full workflow may be impractically slow on CPU. Use the SMURF-lite tutorial instead if a GPU is not available.")

data_path = '/storage/scratch01/groups/ce/BLCA_Spatial/TMA_3_4/TMA_3_4_SRtest/'
save_path = '/storage/scratch01/groups/ce/BLCA_Spatial/SMURF/TMA_3_4_s/'

#load files:
# Define a function to load compressed pickles
def load_compressed_pickle(filename):
    with gzip.GzipFile(filename, 'rb') as f:
        return pickle.load(f)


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


adata = sc.read_h5ad(save_path + 'adata_filtered.h5ad')
adatas_final = sc.read_h5ad(save_path + 'adatas.h5ad')
with open(save_path + 'cells_final.pkl', 'rb') as f:
    cells_final = pickle.load(f)
with open(save_path + 'so_3_4.pkl', 'rb') as f:
    so_3_4 = pickle.load(f)

spot_cell_dic = su.start_optimization(spots_X_dic, celltypes_dic, cells_X_plus_dic,
                                      nonzero_indices_toml, device,
                                      num_epochs=1000, learning_rate=0.1,
                                      print_each=100, epsilon=0.00001)

with open(save_path + 'spot_cell_dic.pkl', 'wb') as f:
    pickle.dump(spot_cell_dic, f)                                                                                                               

su.make_pixels_cells(so_3_4, adata, cells_before_ml, spot_cell_dic,
                     spots_id_dic, spots_id_dic_prop, nonzero_indices_dic)
su.plot_results(so_3_4.image_temp(), so_3_4.pixels_cells, dpi=600,
                save=save_path + 'final_results.pdf')

adata1 = sc.read_10x_mtx(data_path +'outs/binned_outputs/square_002um/filtered_feature_bc_matrix')
adata1 = adata1[so_3_4.df[so_3_4.df.in_tissue == 1]['barcode']].copy()

weight_to_celltype = su.calculate_weight_to_celltype(adatas_final, adata1, cells_final, so_3_4)

adata_sc_final2 = su.get_finaldata(
    adata1, adatas_final, spot_cell_dic, weight_to_celltype, cells_before_ml,
    groups_combined, pct_toml_dic, nonzero_indices_dic,
    spots_X_dic=None, nonzero_indices_toml=nonzero_indices_toml,
    cells_before_ml_x=None, so=so_3_4)

adata_sc_final2.write(save_path + 'adata_sc_final2.h5ad')

with open(save_path + 'so_3_4_final.pkl', 'wb') as f:
    pickle.dump(so_3_4, f)

print(adata_sc_final2)


