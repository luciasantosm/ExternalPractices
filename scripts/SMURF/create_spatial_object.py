import numpy as np
import matplotlib.pyplot as plt
import scanpy as sc
import smurf as su
import tifffile as tiff
import pickle
import os

"""
Note: This script is adapted specifically to work with Space Ranger output segmentation.
Modify the paths according to the custom segmentation mask you are using.
"""

data_path = 'path_to_SpaceRanger_output_dir'
save_path = 'path_to_results_dir'
image_path = 'path_to_the_histological_image'

# Check if the directory exists
if not os.path.exists(save_path):
    os.makedirs(save_path)
    
# First step to build so (spatial object)
so = su.prepare_dataframe_image(data_path+'outs/binned_outputs/square_002um/spatial/tissue_positions.parquet', image_path)

plt.imshow(so.image_temp())
plt.show()
plt.close()

tiff_mask = tiff.imread(data_path+'/outs/nucleus_instance_mask.tiff')
# The nucleus segmented mask generated with the segment option in Space Ranger is in .tiff format.
# SMURF does not allows this format, so a conversion to array has to be made
array_mask = np.array(tiff_mask)

so.segmentation_final = array_mask # Assing the segmented mask in array format to the spatial object

so.generate_cell_spots_information() # Generate the information that links the cells in the mask to the spots

adata = sc.read_h5ad(save_path + 'adata_filtered.h5ad') # Load the filtered expression data (AnnData object)

su.nuclei_rna(adata, so) # Assign RNA expression to the nuclei using the spatial object

# Save the spatial object 
with open(save_path + 'so.pkl', 'wb') as f:
    pickle.dump(so, f, protocol=pickle.HIGHEST_PROTOCOL)
