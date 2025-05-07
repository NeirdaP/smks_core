from smks_core.src.logging import LOGGER
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.fk_rig_builder import \
    FkRigBuilder
from smks_core.src.pymonk.core.maya.limb_type_tools import (
    get_maya_limb_of_build_type)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import \
    LimbAttribute


class UpperJawPostRigBuilder(FkRigBuilder):
    """
    RigBuilder that should be run last, after every other builder.
    """
    def __init__(self, limb):
        super().__init__(limb)
        self.allowed_elements.update({
            LimbAttribute.FK_CHAIN_CONNECTED_ANIM_NULLS,
        })

    @log_build
    def build(self):
        LOGGER.info(f'Building UpperJawPostRigBuilder on {self.limb}')
        self._create_fk_anim_connected_nulls()
        self._connect_fk_anim_null()

    def _connect_fk_anim_null(self):
        jaw = get_maya_limb_of_build_type('jaw')
        LOGGER.info(f'jaw: {jaw}')

        fk_chain_connected_anim_nulls = self.fk_chain_connected_anim_nulls
        LOGGER.info(f'fk_chain_connected_anim_nulls: '
                    f'{fk_chain_connected_anim_nulls}')

        connected_null = fk_chain_connected_anim_nulls[0]
        jaw_skin = jaw.skin_joints[0]

        cnd = self._create_node(MayaDgType.CONDITION, 'jaw')
        jaw_skin.rx.connect(cnd.firstTerm)
        cnd.secondTerm.set(0)
        cnd.operation.set(4)  # Less Than
        jaw_skin.rx.connect(cnd.colorIfTrueR)
        cnd.colorIfFalseR.set(0)
        cnd.outColorR.connect(connected_null.rx)
