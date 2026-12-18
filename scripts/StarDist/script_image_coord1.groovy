// This script extracts a specific region from the current image in QuPath, based on the coordinates specified by the user.
// You can use the script extract_coord.groovy to obtain the coordinates of the visible region in the current viewer,
// and then use those coordinates to extract the corresponding region with this script.

int x = 2997, y = 8390, w = 1477, h = 1054 // Replace these values with the coordinates of the region you want to extract (in pixels)
def req = RegionRequest.createInstance(getCurrentServer().getPath(), 1.0d, x, y, w, h)
writeRenderedImageRegion(getCurrentViewer(), req, "path_to_the_results_dir/image_coord.png") // Replace with the path where you want to save the extracted region