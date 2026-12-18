def muscleClass = getPathClass("MUSCLE")
getTileObjects().each { it.setPathClass(muscleClass) }
fireHierarchyUpdate()