// This script filters out annotations based on their area in µm². 
// It removes annotations whose area is smaller than a specified threshold (minArea).


// Fix the pixel size in (µm/píxel)
// This can be extracted from space_ranger_analysis/outs/binned_outputs/square_002um/spatial/scalefactors_json.json
// All resolutions are valid to extract the pixel size (002, 008 and 016)
setPixelSizeMicrons(0.675, 0.675)

// Umbral de área: 16 x 16 µm² = 256 µm²
double minArea = 256 // Replace with your desired minimum area threshold in µm²

// Get the pixel calibration to convert pixel area to µm²
def cal = getCurrentServer().getPixelCalibration()
double pw = cal.getPixelWidthMicrons() // Get the pixel width in microns
double ph = cal.getPixelHeightMicrons() // Get the pixel height in microns

// Filter annotations based on area, removing those with area smaller than minArea
def toRemove = getAnnotationObjects().findAll { ann ->
    def roi = ann.getROI()
    roi != null && roi.getScaledArea(pw, ph) < minArea // getScaledArea returns the area in µm²
}

removeObjects(toRemove, true)   // true = keep the "children" of the removed annotations
fireHierarchyUpdate()

println "Removed annotations: ${toRemove.size()}"