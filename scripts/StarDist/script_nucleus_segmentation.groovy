/**
 * This script provides a general template for nucleus detection using StarDist in QuPath.
 * The script is designed for use with a brightfield H&E slide.
 * 
 * It is based on the following references:
 *  - the original StarDist paper (https://doi.org/10.48550/arXiv.1806.03535)
 *  - the original QuPath paper (https://doi.org/10.1038/s41598-017-17204-5)
 *  
 */

import qupath.ext.stardist.StarDist2D
import qupath.lib.scripting.QP

// This model takes 3 channel RGB as input
def modelPath = "C:path_to_the_model/he_heavy_augment.pb" // Replace with your StarDist model path


// Create a StarDist2D object with the specified parameters
def stardist = StarDist2D
    .builder(modelPath)
    .normalizePercentiles(0.1, 99.9) // Percentile normalization
    .threshold(0.25)              // Probability (detection) threshold
    .pixelSize(0.5)              // Resolution for detection
    .measureShape()              // Add shape measurements
    .measureIntensity()          // Add nucleus measurements
    .build()
	 
// Define which objects will be used as the 'parents' for detection


// First, I draw a square ROI around the area of interest and then select it before running the script. 
def pathObjects = QP.getSelectedObjects() // In this case, we will use the selected objects in QuPath as the parent objects
 
// Run detection for the selected objects
def imageData = QP.getCurrentImageData()

if (pathObjects.isEmpty()) {
    QP.getLogger().error("No parent objects are selected!")
    return
}
stardist.detectObjects(imageData, pathObjects)
stardist.close() // This can help clean up & regain memory
println('Done!')