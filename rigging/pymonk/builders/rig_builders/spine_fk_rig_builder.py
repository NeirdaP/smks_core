import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.builders.rig_builders.fk_rig_builder import (
    FkRigBuilder)
from smks_core.rigging.pymonk.limbs.maya_limbs.model.model_attributes import (
    AttributesEnum as Ae)


class SpineFkRigBuilder(FkRigBuilder):
    """
    Rig builder that creates basic skin joints and controllers based on guides
    joints.
    """
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)

    def _create_anims(self):
        """
        Create anim controllers for every guide_joint the limbs has
        """
        LOGGER.info(f'Getting first_controller_parent...')
        first_controller_parent = self._get_first_anim_parent()
        LOGGER.info(f'first_controller_parent: {first_controller_parent}')
        parent = None
        if not self.fk_anim_grp:
            parent = first_controller_parent

        parent_controller = first_controller_parent
        anims = []
        for i, guide_jnt in enumerate(self.guide_joints):
            # name = str(i + 1)
            name = str(i)
            kwargs = {'matrix': pm.xform(guide_jnt, q=True, ws=True,
                                         matrix=True)}

            null = self._create_null(name, parent=parent, **kwargs)
            self.connect_multi_element(
                null, Ae.FK_ANIM_NULLS,
                element_plug_attribute_name=Ae.LIMB_PART_LABEL)
            anim = self._create_anim(name, parent=null,
                                     parent_controller=parent_controller,
                                     **kwargs)
            LOGGER.info(f'################################################')
            LOGGER.info(f'Created anim: {anim} with parent: {parent}.')
            LOGGER.info(f'################################################')
            anims.append(anim)
            self._duplicate_guide_jnt_shape(guide_jnt, anim)
            if i > 1:
                # for spine specifically, parent the second spine anim to cog.
                parent = anim
                parent_controller = anim
        LOGGER.info(f'anims: {anims}')
