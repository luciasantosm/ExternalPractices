
// Todas las anotaciones son músculo
def muscle = getAnnotationObjects() 

// Unir todas las anotaciones en una sola geometría (más rápido y evita duplicados)
def muscleGeom = muscle.collect { it.getROI().getGeometry() }
                       .inject { a, b -> a.union(b) }

if (muscleGeom == null) {
    println "No hay anotaciones"
    return
}

// Núcleos cuya geometría intersecta con el músculo
def toClean = getDetectionObjects().findAll { det ->
    det.getROI().getGeometry().intersects(muscleGeom)
}

removeObjects(toClean, false)
fireHierarchyUpdate()

println "Núcleos eliminados: ${toClean.size()}"
	