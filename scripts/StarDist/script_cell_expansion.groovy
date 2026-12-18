import qupath.lib.objects.CellTools

setPixelSizeMicrons(0.5, 0.5)

double expansionMicrons = 8.0
def cal = getCurrentServer().getPixelCalibration()
double expansionPixels = cal.hasPixelSizeMicrons() ? expansionMicrons / cal.getAveragedPixelSizeMicrons() : expansionMicrons

def nuclei = getDetectionObjects()
def cells = CellTools.detectionsToCells(nuclei, expansionPixels, -1)

removeObjects(nuclei, true)
addObjects(cells)
fireHierarchyUpdate()
println('Done!')