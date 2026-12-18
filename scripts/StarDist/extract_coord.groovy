// This script extracts the coordinates of the visible region in the current viewer. 
// This script is useful for determining the coordinates of the area currently displayed in QuPath,
// and use them to extract the corresponding region with the script image_coord.groovy

def viewer = getCurrentViewer()
def r = viewer.getDisplayedRegionShape().getBounds() // Get the bounds of the visible region in pixels
int x = r.x, y = r.y, w = r.width, h = r.height // Get the coordinates of the visible region in pixels
println "Visible region: x=${x}, y=${y}, width=${w}, height=${h}"




