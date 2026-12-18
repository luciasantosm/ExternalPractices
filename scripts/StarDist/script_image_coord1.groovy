int x = 2997, y = 8390, w = 1477, h = 1054
def req = RegionRequest.createInstance(getCurrentServer().getPath(), 1.0d, x, y, w, h)
writeRenderedImageRegion(getCurrentViewer(), req, "C:/Users/lucia/Desktop/MÁSTER/PRÁCTICAS/Muestras//TMA_3_4/regiones/Cellpose_2_norm_coord1.png")