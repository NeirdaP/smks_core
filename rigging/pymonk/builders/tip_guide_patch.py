import pymel.core as pm
from smks_core.logging import LOGGER
from smks_core.rigging.pymonk.assets.asset_controller import AssetController
from smks_core.rigging.pymonk.limbs.maya_limbs.pymel_limbs.\
    pymel_limb_exceptions import TipGuideError, MissingPymelLimbAttributeError


def run():
    proper_tip_guides = []
    for limb in AssetController.get_pymel_limbs():
        try:
            proper_tip_guides.append(limb.get_tip_guide())
        except TipGuideError as e:
            guides = limb.get_guides()
            for guide in guides:
                attribute_name = 'tip_guide'
                try:
                    if pm.objExists(guide.tip):
                        # limb.add_attribute(attribute_name, multi=False)
                        limb.add_attribute(attribute_name)
                        limb.connect_single_element(guide, attribute_name)
                except (MissingPymelLimbAttributeError, AttributeError) as e:
                    LOGGER.warning(str(e))
                    if guide.endswith('_tip_guide'):
                        # limb.add_attribute(attribute_name, multi=False)
                        limb.add_attribute(attribute_name)
                        limb.connect_single_element(guide, attribute_name)
