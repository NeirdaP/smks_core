import os


def _exported_names(*objects):
    """
    __all__ is built dynamically so IDE refactors keep it in sync with imports.
    It falls back to repr(name) if an object lacks a __name__ attribute.
    """
    exported = []
    for obj in objects:
        try:
            exported.append(obj.__name__)
        except AttributeError:
            # Fallback for constants or non-callables
            exported.append(str(obj))
    return exported


def export_fbx(object, file_path):
    import pymel.core as pm
    import maya.cmds as cmds

    if not file_path.endswith(".fbx"):
        file_path = file_path + ".fbx"
    cmds.loadPlugin("fbxmaya")  # LOAD PLUGIN
    cmds.select(object)
    pm.mel.FBXExport(f=file_path, s=True)


def export_abc(object, file_path):
    import maya.cmds as cmds
    import os
    import shutil

    if not file_path.endswith(".abc"):
        file_path = file_path + ".abc"
    cmds.loadPlugin("AbcExport")  # LOAD PLUGIN
    cmds.select(object)
    alembic = cmds.AbcExport(
        verbose=True, j="-sl -file %r" % os.path.basename(file_path))
    shutil.copyfile(alembic, file_path)


def export_obj(object, file_path):
    import maya.cmds as cmds
    if not file_path.endswith(".obj"):
        file_path = file_path + ".obj"
    cmds.loadPlugin("objExport.mll")
    original_name = cmds.file(q=True, sn=True)
    cmds.file(rename=file_path)
    cmds.select(object)
    try:
        print(cmds.file(
            file_path, force=True, exportSelected=True, type="OBJexport",
            op="groups=0;"))
    except RuntimeError as e:
        print(e)
    cmds.file(rename=original_name)


def compute_export_path():
    import getpass
    import maya.cmds as cmds

    worspace_path = cmds.workspace(q=True, rd=True)
    path = os.path.join(
        os.path.dirname(os.path.dirname(worspace_path)),
        "Users", getpass.getuser(), 'export')
    try:
        os.makedirs(path)
    except OSError:
        pass
    return str(path)
