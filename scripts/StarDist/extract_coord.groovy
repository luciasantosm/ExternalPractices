
def viewer = getCurrentViewer()
def r = viewer.getDisplayedRegionShape().getBounds()
int x = r.x, y = r.y, w = r.width, h = r.height
println "Región visible: x=${x}, y=${y}, ancho=${w}, alto=${h}"
def req = RegionRequest.createInstance(getCurrentServer().getPath(), 1.0d, x, y, w, h)
writeRenderedImageRegion(viewer, req, "C:/Users/lucia/Desktop/MÁSTER/PRÁCTICAS/Muestras/TMA_3_4/regiones/CellVit_coord1.png")
println "Guardado"



