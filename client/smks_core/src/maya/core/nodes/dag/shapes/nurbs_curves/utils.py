import maya.api.OpenMaya as om


def get_curve_cv_positions(curve_name):
    """Retrieves all CV world positions in a single call."""
    selection = om.MSelectionList()
    selection.add(curve_name)
    dag_path = selection.getDagPath(0)

    # Extend to the shape if the transform was provided
    dag_path.extendToShape()

    mfn_curve = om.MFnNurbsCurve(dag_path)
    # Returns an MPointArray of all CVs in world space
    return mfn_curve.cvPositions(space=om.MSpace.kWorld)