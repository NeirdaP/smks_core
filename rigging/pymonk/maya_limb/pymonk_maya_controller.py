import pymel.core as pm
from smks_core.logging import LOGGER

from smks_core.rigging.pymonk.maya_limb.pymel_limb_attributes import \
    AttributesEnum
from smks_core.shared_controllers.maya_scene_controller import \
    MayaSceneController


class PymonkMayaController(MayaSceneController):
    def __init__(self):
        super(PymonkMayaController, self).__init__()

    @staticmethod
    def is_guide(item):
        LOGGER.info(f'Checking if item {item} is a guide...')
        return any([
            AttributesEnum.GUIDES in connection.attrName()
            for connection in pm.listConnections(
                f'{item}.{AttributesEnum.LIMB_PART_TYPE}', p=True)])

    @property
    def selected_guides(self):
        return [_ for _ in self.selected_transforms if self.is_guide(_)]

    @staticmethod
    def set_maya_to_guide_mode():
        """
        Disable Maya selection of all types except for nurbsSurface
        :return:
        :rtype:
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsCurve=True)

    @staticmethod
    def set_maya_to_anim_mode():
        """
        Disable Maya selection of all types except for nurbsCurves
        """
        pm.selectType(allObjects=False)
        pm.selectType(nurbsCurve=True)
