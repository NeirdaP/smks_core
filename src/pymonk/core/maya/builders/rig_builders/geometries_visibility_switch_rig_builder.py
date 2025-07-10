import pymel.core as pm

from smks_core.src.logging.singletons import LOGGER

from smks_core.src.maya.rigging.attribute_switches import (
    create_switch_attribute, create_visibility_attribute)
from smks_core.src.pymonk.core.exceptions import PymonkException
from smks_core.src.pymonk.core.maya.builders.decorators import log_build
from smks_core.src.pymonk.core.maya.builders.rig_builders.rig_builder import (
    RigBuilder)
from smks_core.src.pymonk.core.maya.limbs.attributes.limb_attributes import (
    LimbAttribute)


class GeometriesVisibilitySwitchRigBuilder(RigBuilder):
    def __init__(self, limb):
        super().__init__(limb)
        self.replace = f'_{self.unique_label}_msh'

    # region Public Methods
    @log_build
    def build(self):
        limb_geometries = self.limb_geometries
        assert limb_geometries, (f'Expected limb_geometries, got: '
                                 f'{limb_geometries}.')

        anim_ctrl = self.limb.fk_anims[0]
        visibility_attrs = [geo.v for geo in limb_geometries]
        replace = self.replace

        # check that anim_ctrl exists
        if not pm.objExists(anim_ctrl):
            raise PymonkException(f'anim_ctrl {anim_ctrl} does not exist.')

        # check attrs amount
        amount = len(visibility_attrs)
        # assert amount == 8, f'Expected 8 teeth visibility_attrs, got:
        # {amount}. check that all attrs exist
        for visibility_attr in visibility_attrs:
            if not pm.objExists(visibility_attr):
                raise PymonkException(f'visibility_attr: {visibility_attr} '
                                      f'does not exist.')
        # ---------------------------------------------------------------------

        labels = [
            _.node().nodeName(stripNamespace=True).replace(replace,'').capitalize()
            for _ in visibility_attrs]
        LOGGER.info('labels:')
        for i, (geometry, label) in enumerate(zip(visibility_attrs, labels)):
            LOGGER.info(f'    - {i}: geo: {geometry}, label: {label}')

        pymel_anim_ctrl = pm.PyNode(anim_ctrl)
        if len(visibility_attrs) == 1:
            create_visibility_attribute(
                    leader_item=str(anim_ctrl),
                    visibility_attr_model=LimbAttribute.GEOMETRY_VISIBILITY,
                    inputs=[str(_) for _ in visibility_attrs])
        elif len(visibility_attrs) > 1:
            create_switch_attribute(
                    master_item=pymel_anim_ctrl,
                    attr_name=LimbAttribute.GEOMETRY_VISIBILITY_ENUM,
                    inputs=visibility_attrs, add_switch_attr=True, labels=labels)
        else:
            raise RuntimeError('Expected at least one visibility_attr, '
                               f'got: {visibility_attrs}')
        LOGGER.info('Successfully created switch_attribute:')
    # endregion
