// This script removes all nuclei that intersect with the annotated muscle areas. 
// It is intended to be run after the nuclei detection step, and it assumes that all annotations in the image are muscle areas.

def muscle = getAnnotationObjects() //Change this if you want to select another object type 

// Join all muscle annotations into a single geometry to reduce time complexity 
def muscleGeom = muscle.collect { it.getROI().getGeometry() }
                       .inject { a, b -> a.union(b) }

// Check if there are any muscle annotations
if (muscleGeom == null) {
    println "There are no muscle annotations in the image."
    return
}

// Nuclei that intersect with the muscle areas will be removed
def toClean = getDetectionObjects().findAll { det ->
    det.getROI().getGeometry().intersects(muscleGeom)
}

removeObjects(toClean, false)
fireHierarchyUpdate()

println "Removed nuclei: ${toClean.size()}"
	