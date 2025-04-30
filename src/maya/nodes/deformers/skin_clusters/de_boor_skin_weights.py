import maya.cmds as cmds
import maya.OpenMaya as om


# De Boor algorithm for B-spline interpolation
def de_boor(k, x, t, c, p):
    """
    Evaluates a B-spline at x using De Boor's algorithm.

    k - Index of knot interval
    x - Evaluation point
    t - Knot vector
    c - Control points (weights)
    p - Degree of the B-spline
    """
    # Ensure x is within the valid knot range
    x = max(t[0], min(x, t[-1]))

    # Find the proper interval k safely
    for i in range(len(t) - 1):
        if t[i] <= x < t[i + 1]:
            k = i
            break

    # Ensure k is within bounds for control points
    if k - p < 0 or k >= len(c):
        print(f"Warning: k={k} out of range for control points. Clamping.")
        k = max(p, min(k, len(c) - 1))

    # Initialize de Boor recursion
    d = [c[j] for j in range(max(0, k - p), min(len(c), k + 1))]

    for r in range(1, p + 1):
        for j in range(min(p, len(d) - 1), r - 1, -1):
            denom = (t[j + 1 + k - p] - t[j + k - p])
            alpha = (x - t[j + k - p]) / denom if denom != 0 else 0
            d[j] = (1 - alpha) * d[j - 1] + alpha * d[j]

    return d[min(p, len(d) - 1)]  # Ensure valid index


# Get curve parameter at the closest point
def get_closest_point_on_curve(curve, point):
    """
    Returns the closest parameter on the curve for a given point.
    """
    point_obj = om.MPoint(point[0], point[1], point[2])
    selection = om.MSelectionList()
    selection.add(curve)
    curve_path = om.MDagPath()
    selection.getDagPath(0, curve_path)

    curve_fn = om.MFnNurbsCurve(curve_path)
    param_util = om.MScriptUtil()
    param_util.createFromDouble(0.0)
    param_ptr = param_util.asDoublePtr()

    curve_fn.closestPoint(point_obj, param_ptr, 0.001, om.MSpace.kWorld)
    param_value = param_util.getDouble(param_ptr)

    return param_value


# Transfer weights from curve to poly geometry
def transfer_curve_weights_to_mesh(curve, mesh, num_bones=3, degree=3):
    """
    Transfers weights from a NURBS curve to a polygon mesh using B-spline
    interpolation.
    """
    # Get all vertices of the mesh
    verts = cmds.ls(mesh + ".vtx[*]", fl=True)

    # Get curve length and create knot vector
    curve_length = cmds.arclen(curve)

    # Create control points (adjusted to your specific needs)
    control_points = [i / (num_bones - 1) * curve_length for i in
                      range(num_bones)]

    # Create a valid knot vector: [0, 0, ..., control_points..., curve_length, curve_length, ...]
    knots = [0] * degree + control_points + [curve_length] * degree

    # Ensure the control points and weights align properly
    weights = [i / (num_bones - 1) for i in range(num_bones)]

    # Find the skin cluster
    skin_clusters = cmds.listHistory(mesh, pdo=True) or []
    skin_cluster = None
    for sc in skin_clusters:
        if cmds.nodeType(sc) == "skinCluster":
            skin_cluster = sc
            break

    if not skin_cluster:
        cmds.warning("No skinCluster found on " + mesh)
        return

    # Get joint influences
    joints = cmds.skinCluster(skin_cluster, query=True, influence=True)

    # Assign weights per vertex
    for v in verts:
        pos = cmds.pointPosition(v, world=True)
        raw_param = get_closest_point_on_curve(curve, pos)

        # Keep param inside knot range
        param = max(knots[0], min(raw_param, knots[-1]))
        assert param == raw_param, (f'Expected a clamped param ({param}), '
                                    f'got: {raw_param}')

        # Find corresponding knot index
        k = len(knots) - 2  # Default to last valid interval
        for i in range(len(knots) - 1):
            if knots[i] <= param < knots[i + 1]:
                k = i
                break

        # Compute the weight using De Boor's algorithm
        weight = de_boor(k, param, knots, weights, degree)

        print(
            f"Vertex: {v}, Param: {param}, k={k}, Knots={knots}, Weights={weights}, Computed Weight={weight}")

        # Ensure weights sum up to 1.0
        weight_distribution = {joints[i]: max(0, min(1, weight)) for i in
                               range(min(num_bones, len(joints)))}

        # Normalize manually if needed
        total_weight = sum(weight_distribution.values())
        if total_weight > 1.0:
            scale = 1.0 / total_weight
            weight_distribution = {j: w * scale for j, w in
                                   weight_distribution.items()}

        cmds.skinPercent(skin_cluster, v,
                         transformValue=list(weight_distribution.items()))

    print("Skin weights transferred from curve to mesh successfully.")
