from smks_core.src.maya.core.nodes.enums import MayaNode


class MayaDeformerType(MayaNode):
    """
    Enum for all Maya Dependency Graph Node Types available
    """
    # Graph Nodes
    BLENDSHAPE = "blendShape"
    BEND = "bend"
    WAVE = "wave"
    SQUASH = "squash"
    LATTICE = "lattice"
    FFD = "ffd"
    SKIN_CLUSTER = "skinCluster"
    FLARE = "flare"


class MayaPlugInDeformerType(MayaNode):
    BCS = "DPK_bcs"
