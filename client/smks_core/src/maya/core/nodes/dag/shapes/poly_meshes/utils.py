import maya.api.OpenMaya as om


def is_mesh_symmetric(mesh_name: str, axis='x', tolerance=1e-5):
    """
    Checks if a polygon mesh is symmetric across the given axis.

    # Example usage:
    result, bad_vertices = is_mesh_symmetric("pCube1", axis='x')

    if result:
        print("Mesh is symmetric!")
    else:
        print("Mesh is NOT symmetric.")
        print("Problem vertices:", bad_vertices)


    Args:
        mesh_name: Name of the mesh transform or shape
        axis: 'x', 'y', or 'z'
        tolerance: Floating point tolerance

    Returns:
        (bool, list_of_problem_vertices)
    """
    # Get DAG path
    selection = om.MSelectionList()
    selection.add(mesh_name)
    dag_path = selection.getDagPath(0)

    # Extend to shape if transform is passed
    if dag_path.apiType() == om.MFn.kTransform:
        dag_path.extendToShape()

    mesh_fn = om.MFnMesh(dag_path)

    # Get all vertex positions in world space
    points = mesh_fn.getPoints(om.MSpace.kWorld)

    axis_index = {'x': 0, 'y': 1, 'z': 2}[axis.lower()]

    # Build lookup set
    pos_set = set()
    for p in points:
        key = (
            round(p.x / tolerance) * tolerance,
            round(p.y / tolerance) * tolerance,
            round(p.z / tolerance) * tolerance
        )
        pos_set.add(key)

    problems = []

    for i, p in enumerate(points):
        x, y, z = p.x, p.y, p.z

        if axis_index == 0:
            if abs(x) <= tolerance:  # If vertex lies on symmetry plane
                continue
            mirrored = (-x, y, z)
        elif axis_index == 1:
            if abs(y) <= tolerance:  # If vertex lies on symmetry plane
                continue
            mirrored = (x, -y, z)
        else:
            if abs(z) <= tolerance:  # If vertex lies on symmetry plane
                continue
            mirrored = (x, y, -z)

        key = (
            round(mirrored[0] / tolerance) * tolerance,
            round(mirrored[1] / tolerance) * tolerance,
            round(mirrored[2] / tolerance) * tolerance
        )

        if key not in pos_set:
            problems.append(i)

    return problems
