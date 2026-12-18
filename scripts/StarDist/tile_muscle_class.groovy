// This script set the "MUSCLE" class to each tile.
// The name saved to each tile is "Tile..." followed by a number code, so to facilitate posterior analysis, it is recommended to change
// the class to the corresponding tissue. 

def muscleClass = getPathClass("MUSCLE")
getTileObjects().each { it.setPathClass(muscleClass) }
fireHierarchyUpdate()