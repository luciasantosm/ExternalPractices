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
import tifffile as tiff

data_path = '/storage/scratch01/groups/ce/BLCA_Spatial/TMA_3_4/TMA_3_4_SRtest/'
save_path = '/storage/scratch01/groups/ce/BLCA_Spatial/SMURF/TMA_3_4_s/'

with open(save_path + 'so_3_4.pkl', 'rb') as file:
    so_3_4 = pickle.load(file)

adata = sc.read_10x_mtx(data_path +'outs/binned_outputs/square_002um/filtered_feature_bc_matrix')
adata = copy.deepcopy(adata[so_3_4.df[so_3_4.df.in_tissue == 1]['barcode']])
adata.obs    

sc.pp.filter_genes(adata, min_counts=1000)

su.nuclei_rna(adata,so_3_4)
adata_sc = copy.deepcopy(so_3_4.final_nuclei)
adata_sc

sc.pp.filter_cells(adata_sc, min_counts=5) 
adata_raw = copy.deepcopy(adata_sc)

adata_sc = su.singlecellanalysis(adata_sc,resolution=1) #estaba en 2, pero lo bajo para hacer una prueba inicial

su.itering_arragement(adata_sc, adata_raw, adata, so_3_4, resolution=1, save_folder = save_path, show = True, keep_previous = False)

adatas_final = sc.read_h5ad(save_path +'adatas.h5ad')

with open(save_path +'cells_final.pkl', 'rb') as file:
    cells_final = pickle.load(file)

with open(save_path +'weights_record.pkl', 'rb') as file:
    weights_record = pickle.load(file)

(pct_toml_dic, spots_X_dic, celltypes_dic, cells_X_plus_dic, nonzero_indices_dic, nonzero_indices_toml, cells_before_ml, cells_before_ml_x, groups_combined, spots_id_dic, spots_id_dic_prop) = su.make_preparation(cells_final, so_3_4, adatas_final, adata, weights_record, maximum_cells=6000)


def save_compressed_pickle(data, filename):
    with gzip.GzipFile(filename, 'wb') as f:
        pickle.dump(data, f, protocol=pickle.HIGHEST_PROTOCOL)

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

adata.write(save_path + 'adata_filtered.h5ad')
with open(save_path + 'so_3_4.pkl', 'wb') as f:
    pickle.dump(so_3_4, f)