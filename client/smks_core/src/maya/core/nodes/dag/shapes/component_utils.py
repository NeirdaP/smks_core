import maya.api.OpenMaya as om


def get_suffix_from_api_type(api_type: str):
    # Detect component type
    if api_type == om.MFn.kMeshPolygonComponent:
        return "f"
    elif api_type == om.MFn.kMeshEdgeComponent:
        return "e"
    elif api_type == om.MFn.kMeshVertComponent:
        return "vtx"
    elif api_type == om.MFn.kCurveCVComponent:
        return "cv"
    else:
        return None
