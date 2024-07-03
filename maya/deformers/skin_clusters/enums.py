class SurfaceAssociation:
    CLOSEST_POINT = "closestPoint"
    RAY_CAST = "rayCast"
    CLOSEST_COMPONENT = "closestComponent"


class InfluenceAssociation:
    CLOSEST_JOINT = "closestJoint"
    CLOSEST_BONE = "closestBone"
    LABEL = "label"
    NAME = "name"
    ONE_TO_ONE = "oneToOne"


class CopySkinWeightsArg:
    """
    copySkinWeights command arguments enum
    """
    SOURCE_SKIN = 'sourceSkin'
    DESTINATION_SKIN = 'destinationSkin'
    SURFACE_ASSOCIATION = 'surfaceAssociation'
    INFLUENCE_ASSOCIATION = 'influenceAssociation'
    NO_MIRROR = 'noMirror'
    MIRROR_INVERSE = 'mirrorInverse'
    MIRROR_MODE = 'mirrorMode'


class SkinClusterArg:
    """
    skinCluster command arguments enum
    """
    INFLUENCE = 'influence'
    OBEY_MAX_INFLUENCES = 'obeyMaxInfluences'
    MAXIMUM_INFLUENCES = 'maximumInfluences'
