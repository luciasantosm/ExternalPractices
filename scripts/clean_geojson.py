import json
import copy
import os

input_file = ("input_geojson_path") # Replace "input_geojson_path" with the actual path to your input GeoJSON file
output_file = ("output_cleaned_geojson_path") # Replace "output_cleaned_geojson_path" with the actual path where you want to save the cleaned GeoJSON file

# ============================================================
# READ INPUT
# ============================================================

def read_geojson(geojson_path):
    """
    Reads a GeoJSON file and check if it is a FeatureCollection. 

    Inputs:
        geojson_path (str): Path to the GeoJSON file.
    
    Outputs:
        dict: Parsed GeoJSON data.

    Raises:
        ValueError: If the input file is not a valid GeoJSON FeatureCollection.
    """

    with open(geojson_path, "r") as fh:
        data = json.load(fh)

    if data.get("type") != "FeatureCollection": # Check if the GeoJSON is a FeatureCollection
        raise ValueError("Input is not a GeoJSON FeatureCollection")

    return data

def convert_multipolygons(features):
    """
    Converts MultiPolygon features into individual Polygon features.

    Inputs:
        features (list): List of GeoJSON features.
    
    Outputs:
        tuple: A tuple containing:
            - new_features (list): List of cleaned GeoJSON features with MultiPolygons converted to Polygons.
            - stats (dict): Summary statistics of the conversion process, including counts of original Polygons, original MultiPolygons, and total Polygon components created from MultiPolygons.

    Raises:
        ValueError: If a feature has no geometry or an unsupported geometry type.
    """
    new_features = []

    stats = {
        "original_polygons": 0,
        "original_multipolygons": 0,
        "multipolygon_components": 0,
    }
 

    for index, feature in enumerate(features):
        geometry = feature.get("geometry")
        original_id = feature.get("id", index)

        if geometry is None:
            raise ValueError(f"Feature {original_id} has no geometry")

        geometry_type = geometry.get("type")

        
        #  If the geometry is a Polygon, keep it as is:
        if geometry_type == "Polygon":
            new_features.append(copy.deepcopy(feature))
            stats["original_polygons"] += 1

        # If the geometry is a MultiPolygon, split it into individual Polygon features:
        elif geometry_type == "MultiPolygon":
            stats["original_multipolygons"] += 1
            polygons = geometry["coordinates"]

            for component_number, polygon_coordinates in enumerate(polygons, start=1):
                new_feature = copy.deepcopy(feature) # Create a new feature for each polygon component

                # Give each resulting polygon a unique ID
                new_feature["id"] = f"{original_id}_part_{component_number}"
                new_feature["geometry"] = {
                    "type": "Polygon",
                    "coordinates": polygon_coordinates,
                }

                new_features.append(new_feature)
                stats["multipolygon_components"] += 1

        # If the geometry type is neither Polygon nor MultiPolygon, raise an error:
        else:
            raise ValueError(
                f"Unsupported geometry type: {geometry_type} "
                f"(feature ID: {original_id})"
            )
        return new_features, stats

# ============================================================
# CREATE NEW GEOJSON
# ============================================================

def write_geojson(output_path, features):
    """
    Writes the cleaned GeoJSON data to a file.

    Inputs:
        output_path (str): Path to save the cleaned GeoJSON file.
        features (list): List of cleaned GeoJSON features.
    """
    output_data = {
        "type": "FeatureCollection",
        "features": features,
    }

    with open(output_path, "w") as fh:
        json.dump(output_data, fh, separators=(",", ":"))

def check_output_geometries(new_features):
    """
    Validates the geometries of the cleaned GeoJSON features. For each polygon, 
    it checks if the rings are closed and if the coordinates are valid numeric values. 
    It also counts the number of Polygon and MultiPolygon features.

    Inputs:
        new_features (list): List of cleaned GeoJSON features.
    
    Outputs:
        dict: Summary of geometry validation results.
            - polygon_count (int): Number of Polygon features.
            - multipolygon_count (int): Number of MultiPolygon features.
            - closed_rings (int): Number of closed rings in Polygon features.
            - open_rings (int): Number of open rings in Polygon features.
            - invalid_coordinates (int): Number of invalid coordinates detected.
            - xs (list): List of x-coordinates from valid points.
            - ys (list): List of y-coordinates from valid points.
    Raises:
        ValueError: If an unexpected geometry type is encountered or if a polygon has fewer than
        4 coordinates.
    """
    result = {
            "polygon_count": 0,
            "multipolygon_count": 0,
            "closed_rings": 0,
            "open_rings": 0,
            "invalid_coordinates": 0,
            "xs": [],
            "ys": [],
        }

    for feature in new_features:
        geometry = feature["geometry"]

        # Count the features based on their geometry type
        if geometry["type"] == "Polygon":
            result["polygon_count"] += 1
        elif geometry["type"] == "MultiPolygon":
            result["multipolygon_count"] += 1
        else:
            raise ValueError(f"Unexpected geometry type: {geometry['type']}")

        # Validate Polygon geometries
        if geometry["type"] == "Polygon":
            for ring in geometry["coordinates"]:
                if len(ring) < 4: # A ring must have at least 4 coordinates 
                    raise ValueError(
                        f"Polygon {feature.get('id')} has fewer than 4 coordinates"
                    )

                # Check if the ring is closed (first and last coordinates are the same)
                if ring[0] == ring[-1]:
                    result["closed_rings"] += 1
                else:
                    result["open_rings"] += 1

                for point in ring:
                    # Validate that each point is a list with at least two numeric values (x and y coordinates)
                    if (
                        not isinstance(point, list)
                        or len(point) < 2
                        or not isinstance(point[0], (int, float))
                        or not isinstance(point[1], (int, float))
                    ):
                        result["invalid_coordinates"] += 1
                    else:
                        result["xs"].append(point[0])
                        result["ys"].append(point[1])

    return result

def final_checks(result, new_features, expected_features):
    """
    Performs final checks on the cleaned GeoJSON features to ensure that all geometries are valid.

    Inputs:
        result (dict): Summary of geometry validation results.
        new_features (list): List of cleaned GeoJSON features.
        expected_features (int): Expected number of output features based on original counts.
    
    Raises:
        ValueError: If any of the final checks fail, indicating issues with the cleaned data.
    """

    if result["multipolygon_count"] != 0: # No MultiPolygon geometries should remain after conversion
        raise ValueError("ERROR: MultiPolygon geometries remain!")

    if len(new_features) != expected_features: # The number of output features should match the expected count 
        raise ValueError("ERROR: Unexpected number of output features!")

    if result["open_rings"] != 0: # All polygon rings should be closed
        raise ValueError("ERROR: Some polygon rings are not closed!")

    if result["invalid_coordinates"] != 0: # All coordinates should be valid numeric values
        raise ValueError("ERROR: Invalid coordinates detected!")



input_file = ("input_geojson_path") # Replace "input_geojson_path" with the actual path to your input GeoJSON file
output_file = ("output_cleaned_geojson_path") # Replace "output_cleaned_geojson_path" with the actual path where you want to save the cleaned GeoJSON file


# READ INPUT
print("Reading:", input_file)
data = read_geojson(input_file)

features = data["features"] # Extract the features from the GeoJSON data, each feature should correspon to a cell
print("Input features:", len(features))

# CONVERT MULTIPOLYGONS TO POLYGONS
new_features, stats = convert_multipolygons(features)

# CREATE NEW GEOJSON
write_geojson(output_file, new_features)

# SUMMARY
print("\n================================================")
print("CONVERSION SUMMARY")
print("================================================")
print("Original features:", len(features))
print("Original Polygon features:", stats["original_polygons"])
print("Original MultiPolygon features:", stats["original_multipolygons"])
print("MultiPolygon components:", stats["multipolygon_components"])
print("Output features:", len(new_features))

# CHECK OUTPUT GEOMETRIES
result = check_output_geometries(new_features)

# FINAL REPORT
print("\n================================================")
print("OUTPUT VALIDATION")
print("================================================")
print("Polygon:", result["polygon_count"])
print("MultiPolygon:", result["multipolygon_count"])
print("Closed rings:", result["closed_rings"])
print("Open rings:", result["open_rings"])
print("Invalid coordinates:", result["invalid_coordinates"])

# Print the coordinate range if valid coordinates were found
if result["xs"] and result["ys"]:
    print("\nCoordinate range:")
    print("X:", min(result["xs"]), "to", max(result["xs"]))
    print("Y:", min(result["ys"]), "to", max(result["ys"]))
else:
    print("\nNo valid coordinates found.")

# FINAL CHECK
expected_features = stats["original_polygons"] + stats["multipolygon_components"]

print("\nExpected output features:", expected_features)
print("Actual output features:  ", len(new_features))

final_checks(result, new_features, expected_features)

# If all checks pass, print a success message
print("\n================================================")
print("PASS")
print("================================================")
print("The output contains Polygon geometries only.")
print("All polygon rings are closed.")
print("All coordinates are numeric.")
print("\nOutput file:")
print(os.path.abspath(output_file))   