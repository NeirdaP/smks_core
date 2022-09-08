"""Tools that allows using third party yz WeightSave scripts remotely."""
import maya.mel


def store_skin_yz_weightSave(geometry):
    """Use yzWeightSave scripts to store skin data."""
    maya.mel.eval('amSrc(amPath()+"external/yzWeightSaveUI.mel");')
    maya.cmds.select(geometry, replace=True)
    skin_backup = maya.mel.eval('yzwsStore(0);')
    print(skin_backup)
    return skin_backup


def restore_skin_yz_weightSave(geometry, skin_backup):
    """Use yzWeightSave scripts to restore skin data."""
    maya.mel.eval('amSrc(amPath()+"external/yzWeightSaveUI.mel");')
    maya.cmds.select(skin_backup, geometry, replace=True)
    maya.mel.eval('yzwsRestore(0, 0);')
    maya.cmds.select(clear=True)
    return True
