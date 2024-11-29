import pymel.core as pm

from smks_core.logging import LOGGER

from smks_core.maya.rigging.attribute_switches import create_switch_attribute
from smks_core.pymonk.assets.maya.limbs.builders.rig_builders._base_rig_builder import (
    _BaseRigBuilder)
from smks_core.pymonk.assets.maya.limbs.models.attribute_registry import (
    AttributeRegistry as Ae)


class GeometriesVisibilitySwitchRigBuilder(_BaseRigBuilder):

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.replace = f'_{self.unique_label}_msh'

    def build(self):
        limb_geometries = self.limb_geometries
        assert limb_geometries, (f'Expected limb_geometries, got: '
                                 f'{limb_geometries}.')

        anim_ctrl = self.fk_anims[0]
        visibility_attrs = [geo.v for geo in limb_geometries]
        replace = self.replace

        # check that anim_ctrl exists
        assert pm.objExists(anim_ctrl), f'anim_ctrl {anim_ctrl} does not exist.'
        # check attrs amount
        amount = len(visibility_attrs)
        # assert amount == 8, f'Expected 8 teeth visibility_attrs, got:
        # {amount}. check that all attrs exist
        for visibility_attr in visibility_attrs:
            assert pm.objExists(visibility_attr), (f'visibility_attr: '
                                                   f'{visibility_attr} does '
                                                   f'not exist.')
        # ---------------------------------------------------------------------

        labels = [
            _.node().nodeName(stripNamespace=True).replace(replace,'').capitalize()
            for _ in visibility_attrs]
        LOGGER.info('labels:')
        for i, (geometry, label) in enumerate(zip(visibility_attrs, labels)):
            LOGGER.info(f'    - {i}: geo: {geometry}, label: {label}')

        pymel_anim_ctrl = pm.PyNode(anim_ctrl)
        create_switch_attribute(master_item=pymel_anim_ctrl,
                                attr_name=Ae.GEOMETRY_VISIBILITY_ENUM,
                                inputs=visibility_attrs, add_switch_attr=True,
                                labels=labels)
        LOGGER.info('Successfully created switch_attribute:')
