import numpy as np
from cellpose import models, core, io, plot
import matplotlib.pyplot as plt
import os 

out_dir = "save_results_path" # Replace with your desired output directory
os.makedirs(out_dir, exist_ok=True)

io.logger_setup() # run this to get printing of progress

#Check if there is GPU access
if core.use_gpu()==False:
  raise ImportError("No GPU access, change your runtime")

model = models.CellposeModel(gpu=True) 

img = io.imread("image_path") # Replace with your image path

first_channel = '0' # @param ['None', 0, 1, 2, 3, 4, 5]
second_channel = '1' # @param ['None', 0, 1, 2, 3, 4, 5]
third_channel = '2' # @param ['None', 0, 1, 2, 3, 4, 5]

selected_channels = []
for i, c in enumerate([first_channel, second_channel, third_channel]):
  if c == 'None':
    continue
  if int(c) > img.shape[-1]:
    assert False, 'invalid channel index, must have index greater or equal to the number of channels'
  if c != 'None':
    selected_channels.append(int(c))

img_selected_channels = np.zeros_like(img)
img_selected_channels[:, :, :len(selected_channels)] = img[:, :, selected_channels]

# Change these parameters as needed
flow_threshold = 0.4 # Then tried with 0.6
"""
flow_threshold is the maximum allowed error of the flows for each mask. The default is 0.4.

Increase this threshold if cellpose is not returning as many masks as you’d expect (or turn off completely with 0.0)
Decrease this threshold if cellpose is returning too many ill-shaped masks.
"""
cellprob_threshold = 0.0 #Then tried with -1
"""
cellprob_threshold determines proability that a detected object is a cell. The default is 0.0.

Decrease this threshold if cellpose is not returning as many masks as you’d expect or if masks are too small
Increase this threshold if cellpose is returning too many masks esp from dull/dim areas.
"""
tile_norm_blocksize = 0 #Then tried with 100
"""
tile_norm_blocksize determines the size of blocks used for normalizing the image. 

The default is 0, which means the entire image is normalized together. 
You may want to change this to 100-200 pixels if you have very inhomogeneous brightness across your image.
"""

# Run Cellpose
masks, flows, styles = model.eval(img_selected_channels, batch_size=32, flow_threshold=flow_threshold, cellprob_threshold=cellprob_threshold,
                                  normalize={"tile_norm_blocksize": tile_norm_blocksize})

# Save the masks as a .tif and .npy file
masks_path = out_dir + 'masks_cellpose.tif'
io.imsave(masks_path, masks.astype(np.uint32))
np.save(out_dir + 'masks_cellpose.npy', masks.astype(np.uint32))
print('Masks saved in', masks_path, flush=True)

# Plotting the segmentation results
try:
    fig = plt.figure(figsize=(12, 5))
    plot.show_segmentation(fig, img_selected_channels, masks, flows[0])
    plt.tight_layout()
    plt.savefig(out_dir + '/segmentation_cellpose.png', dpi=150, bbox_inches='tight')
    plt.close(fig)
    print('Figure saved.', flush=True)
except Exception as e:
    print('The figure failed:', repr(e), flush=True)
 
print('Finished.', flush=True)