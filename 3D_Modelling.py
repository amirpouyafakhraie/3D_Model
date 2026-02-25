import ezdxf


# Step 1: Read DXF file and extract polylines
def read_dxf(file_path):
    doc = ezdxf.readfile(file_path)
    polylines = []

    print(f"Reading DXF file: {file_path}")

    # Handle both LWPOLYLINE and POLYLINE entities
    line_count = 0
    polyline_count = 0

    # Loop through all LWPOLYLINE entities
    for entity in doc.modelspace().query('LWPOLYLINE'):
        points = [(point[0], point[1]) for point in entity.vertices()]
        # Add Z-coordinate as 0 (assuming 2D polylines)
        points_3d = [(x, y, 0) for x, y in points]
        polylines.append(points_3d)
        polyline_count += 1

    # Loop through all POLYLINE entities
    for entity in doc.modelspace().query('POLYLINE'):
        points = [(point[0], point[1]) for point in entity.vertices()]
        points_3d = [(x, y, 0) for x, y in points]
        polylines.append(points_3d)
        polyline_count += 1

    # Loop through all LINE entities
    for entity in doc.modelspace().query('LINE'):
        start_point = (entity.dxf.start.x, entity.dxf.start.y, entity.dxf.start.z)
        end_point = (entity.dxf.end.x, entity.dxf.end.y, entity.dxf.end.z)
        polylines.append([start_point, end_point])  # Store as list for consistency
        line_count += 1

    # Debugging output
    print(f"Found {line_count} LINE entities.")
    print(f"Found {polyline_count} POLYLINE or LWPOLYLINE entities.")

    if line_count == 0 and polyline_count == 0:
        print("No LINE or POLYLINE entities found in the DXF file.")
    else:
        print(f"Total extracted polylines: {len(polylines)}")

    return polylines


# Step 2: Convert 2D polyline data to 3D by adding Z-coordinates
def convert_to_3d(polyline, z=0):
    # Check if each point is 2D or 3D
    if len(polyline[0]) == 2:
        # 2D polyline: Add Z coordinate as 0
        return [(x, y, z) for x, y in polyline]
    elif len(polyline[0]) == 3:
        # 3D polyline: Return as is
        return polyline
    else:
        # Handle unexpected cases (e.g., invalid data)
        raise ValueError("Polyline points must be either 2D or 3D.")


# Step 3: Generate PDMS text file from 3D polylines
def generate_pdms_text_file(polylines, output_file):
    with open(output_file, 'w') as file:
        # Header (optional, depends on your PDMS setup)
        file.write('* Generated PDMS Model\n')

        point_counter = 1
        polyline_counter = 1

        # Loop through each polyline and create the PDMS elements
        for polyline in polylines:
            # Extract 3D coordinates for PDMS
            # Assuming elevation changes dynamically (example: 105000.000, 104000.000)
            z_value = 105000.0 - polyline_counter * 150.0  # Example of dynamic elevation change (adjust as needed)

            # Write points for the polyline
            file.write(f"NEW POLPTL\n")
            for point in polyline:
                x, y, z = point
                file.write(f"NEW POIN\n")
                file.write(f"POS E {x:.4f} N {y:.4f} U {z_value:.4f}\n")
                point_counter += 1

            # Write VXREFS for the polyline (creating references to points)
            file.write("NEW POLFAC\n")
            file.write("NEW POLOOP\n")
            file.write("NEW LOOPTS\n")
            for i in range(1, len(polyline)):
                file.write(f"VXREFS NUM {i} POIN {i} OF POLPTL {polyline_counter} OF $!!CE.owner\n")

            polyline_counter += 1
            file.write("INVI FALSE FALSE FALSE FALSE\n")

        # Footer (optional, depends on your PDMS setup)
        file.write('* End of PDMS Model\n')


# Main function to run the process
def main():
    # Update the file path with the actual path to your DXF file
    file_path = r'C:\Users\a.fakhraei\Desktop\Ditch\sample.dxf'

    # Read DXF and extract polylines
    polylines = read_dxf(file_path)

    if not polylines:
        print("No polylines extracted from the DXF file. Exiting.")
        return

    print(f"Extracted {len(polylines)} polylines from DXF file.")

    # Step 2: Convert the 2D polylines to 3D
    # Convert all polylines to 3D with appropriate Z values
    all_polylines_3d = []

    for polyline in polylines:
        polyline_3d = convert_to_3d(polyline, z=0)  # Assuming Z=0 for 2D polylines (modify Z as necessary)
        all_polylines_3d.append(polyline_3d)
        print(f"Polyline converted to 3D, has {len(polyline_3d)} points")

    # Step 3: Generate the PDMS-compatible text file
    output_file = 'pdms_model.txt'  # Define the output PDMS file name
    generate_pdms_text_file(all_polylines_3d, output_file)
    print(f"PDMS model has been saved to {output_file}")


# Run the script
if __name__ == "__main__":
    main()