from smks_core.src.maya.core.nodes.enums import MayaNode


class MayaDeformerType(MayaNode):
    """
    Enum for all Maya Dependency Graph Node Types available
    """
    # Graph Nodes
    BLENDSHAPE = 'blendShape'
    BEND = 'bend'
    WAVE = 'wave'
    SQUASH = 'squash'
    LATTICE = 'lattice'
    SKIN_CLUSTER = 'skinCluster'


class MayaPlugInDeformerType(MayaNode):
    BCS = 'DPK_bcs'
