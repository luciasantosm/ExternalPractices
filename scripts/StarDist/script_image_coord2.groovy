int  x=2621, y=2672, w=1477, h=1055
def req = RegionRequest.createInstance(getCurrentServer().getPath(), 1.0d, x, y, w, h)
writeRenderedImageRegion(getCurrentViewer(), req, "C:/Users/lucia/Desktop/MÁSTER/PRÁCTICAS/Muestras//TMA_3_4/regiones/Cellpose_2_norm_coord2.png")



