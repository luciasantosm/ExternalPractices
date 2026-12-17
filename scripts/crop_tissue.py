import pandas as pd
import tifffile as tiff
import os


def crop_tissue_tiff(parquet_path, image_path, output_path):
    """
    The function crops the original image based on the exact coordinates of the spots that are within the tissue.
    To do this, it first reads the .parquet file containing the coordinates and filters those that are within the tissue.
    Then, it extracts the minimum and maximum coordinates of the spots within the tissue and crops the original image based on those coordinates.

    Inputs:
    -----------
    parquet_path: str
        Path to the .parquet file containing the spot coordinates.
    image_path: str
        Path to the original tissue image (TIFF format).
    output_path: str                
        Path where the cropped image will be saved (TIFF format).

    Outputs:
    -----------
    Saves the cropped image to the specified output path. (TIFF format)    
    """

    # Read the parquet file from SpaceRanger binned outputs
    df = pd.read_parquet(parquet_path)
    tissue_df = df[df['in_tissue']==1] #filter tissue coordinates

    #Extract x and y coordinates
    y = tissue_df["pxl_row_in_fullres"].values   
    x = tissue_df["pxl_col_in_fullres"].values

    image = tiff.imread(image_path)

    # Boundaries coordinates of the tissue 
    y0, y1 = int(y.min()), int(y.max()) 
    x0, x1 = int(x.min()), int(x.max())


    crop_image = image[y0:y1, x0:x1] #extract the tissue area from the original image

    tiff.imwrite(output_path, crop_image)


# Execution module

parquet_path = "/home/luciasm/CNIO/TMA_15_16/tissue_positions.parquet"
image_path = "/home/luciasm/CNIO/TMA_15_16/AL-7332_99B-1457-23F_15_20B-03630_16.ome.tif"
output_image_path = "/home/luciasm/CNIO/TMA_15_16/AL-7332_99B-1457-23F_15_20B-03630_16_crop.ome.tif"  

crop_tissue_tiff(parquet_path, image_path, output_image_path)
