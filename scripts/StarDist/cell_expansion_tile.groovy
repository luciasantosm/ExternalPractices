// This script expands the detected nuclei into cells, and clip...
// FIXME

import qupath.lib.objects.CellTools
import qupath.lib.objects.PathObjects
import qupath.lib.roi.GeometryTools
import org.locationtech.jts.index.strtree.STRtree
import org.locationtech.jts.geom.util.PolygonExtracter
import org.locationtech.jts.operation.union.UnaryUnionOp

// ----PARAMETERS----
setPixelSizeMicrons(0.5, 0.5) // Replace the pixel size according to your image

double expansionMicrons = 8.0
String clipMode = "union_tiles"   // "own_tile" o "union_tiles"
// - "own_tile": 
// - "union_tiles": 

def cal = getCurrentServer().getPixelCalibration()
double expansionPixels = cal.hasPixelSizeMicrons() ? expansionMicrons / cal.getAveragedPixelSizeMicrons() : expansionMicrons

def gf = GeometryTools.getDefaultFactory()

// Deja solo la parte poligonal de una geometria
def polygonal = { g ->
    def polys = PolygonExtracter.getPolygons(g)
    if (polys.isEmpty()) {
        return null
    }
    return gf.buildGeometry(polys)
}

// Solo nucleos: ni tiles ni celulas ya existentes
def nuclei = getDetectionObjects().findAll { !it.isTile() && !it.isCell() }
println "Nucleos a expandir: " + nuclei.size()
if (nuclei.isEmpty()) {
    println "No hay nucleos"
    return
}

// Indice espacial de tiles
def tiles = getTileObjects()
int nTilesBefore = tiles.size()
println "Tiles: " + nTilesBefore
def index = new STRtree()
for (t in tiles) {
    index.insert(t.getROI().getGeometry().getEnvelopeInternal(), t)
}
index.build()

// Expansion normal
def cells = CellTools.detectionsToCells(nuclei, expansionPixels, -1)

int clippedCount = 0
int failed = 0
def finalCells = []

for (cell in cells) {
    try {
        def nucROI = cell.getNucleusROI()
        def nucGeom = polygonal(nucROI.getGeometry())
        def cellGeom = polygonal(cell.getROI().getGeometry())
        if (nucGeom == null || cellGeom == null) {
            finalCells << cell
            continue
        }

        def candidates = index.query(cellGeom.getEnvelopeInternal()).findAll { it.getROI().getGeometry().intersects(cellGeom) }
        if (candidates.isEmpty()) {
            finalCells << cell   // no toca ningun tile: se deja igual
            continue
        }

        def tileUnion = UnaryUnionOp.union(candidates.collect { polygonal(it.getROI().getGeometry()) })
        double cx = nucROI.getCentroidX()
        double cy = nucROI.getCentroidY()
        def own = candidates.find { it.getROI().contains(cx, cy) }

        def clipped = null
        if (own != null) {
            def region = tileUnion
            if (clipMode == "own_tile") {
                region = polygonal(own.getROI().getGeometry())
            }
            clipped = cellGeom.intersection(region)
        } else {
            clipped = cellGeom.difference(tileUnion)
        }

        // El nucleo siempre se conserva completo
        clipped = polygonal(clipped)
        if (clipped == null) {
            clipped = nucGeom
        } else {
            clipped = polygonal(clipped.union(nucGeom))
        }

        // Conservar solo las partes conectadas al nucleo
        def parts = PolygonExtracter.getPolygons(clipped).findAll { it.intersects(nucGeom) }
        if (!parts.isEmpty()) {
            clipped = gf.buildGeometry(parts)
        }

        def roi = GeometryTools.geometryToROI(clipped, nucROI.getImagePlane())
        finalCells << PathObjects.createCellObject(roi, nucROI, cell.getPathClass(), cell.getMeasurementList())
        clippedCount++
    } catch (Exception e) {
        failed++
        finalCells << cell   // si algo falla, se deja la celula sin recortar
    }
}

// La jerarquia solo se modifica al final
getCurrentHierarchy().removeObjects(nuclei, true)
getCurrentHierarchy().addObjects(finalCells)
fireHierarchyUpdate()

println "Celulas creadas: " + finalCells.size()
println "Celulas recortadas: " + clippedCount + " | con error (sin recortar): " + failed
println "Tiles antes/despues: " + nTilesBefore + " / " + getTileObjects().size()