from smks_core.utils.maya import pymel_tools


class AbstractModelLoc(pymel_tools.CustomPymelTransform):
    """
    Class that holds model specific attributes defined through Pymel specific
    _postCreateVirtual method.
    """
    _transformClassID = 'model_loc'
    _registered_models = [
        '_{}_model'.format(_) for _ in (
            # 'raw',
            'safe',
            'type')]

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
