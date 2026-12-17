import scanpy as sc
import numpy as np
import matplotlib.pyplot as plt 
import matplotlib as mpl

import cell2location
from cell2location.models import RegressionModel
import rich.pretty


adata = sc.read_h5ad("references_cell_type.h5ad")

cell2location.models.RegressionModel.setup_anndata(adata, labels_key='cell_type')


mod = RegressionModel(adata) 

# view anndata_setup as a sanity check
mod.view_anndata_setup()

mod.train(max_epochs=250, accelerator='cpu')

mod.save("reference_model", overwrite=True)

mod.plot_history(20)
plt.savefig("loss_history.png", dpi=300, bbox_inches="tight")
plt.close()