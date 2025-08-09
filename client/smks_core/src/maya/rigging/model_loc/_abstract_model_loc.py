# from smks_core.src.maya import CustomPymelTransform
from smks_core.src.maya.pymel.virtual_instances.custom import (
    CustomPymelTransform)


class AbstractModelLoc(CustomPymelTransform):
    """
    Class that holds models specific attributes defined through Pymel specific
    _postCreateVirtual method.
    """
    _transformClassID = 'model_loc'
    _registered_models = [f'_{_}_model' for _ in ('safe', 'type')]

    #  __             __   __            ___ ___       __   __   __
    # /  ` |     /\  /__` /__`     |\/| |__   |  |__| /  \ |  \ /__`
    # \__, |___ /~~\ .__/ .__/     |  | |___  |  |  | \__/ |__/ .__/
    @classmethod
    def _postCreateVirtual(cls, newNode, **kwargs):
        newNode.addAttr(cls._transformClassID, at='bool', dv=True)
        newNode.setAttr(cls._transformClassID, lock=True)

        for attr_name in cls._registered_models:
            newNode.addAttr(attr_name, dataType="string")
            newNode.attr(attr_name).set('{}')
