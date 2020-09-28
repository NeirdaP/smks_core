"""File Module."""
import maya.cmds as mc
from . import scene


def get_scene_path(startingDirectory):
    """Get Scene Path."""
    return mc.fileDialog2(
        startingDirectory=startingDirectory, fileMode=1)[0]


def import_mixamo_file(file_path):
    """Import a mixamo file with specific import options."""
    mc.file(
        file_path,
        i=True,
        type='FBX',
        ignoreVersion=True,
        options='fbx',
        renameAll=False,
        renamingPrefix='import_mixamo',
        mergeNamespacesOnClash=False,
        preserveReferences=False)


def import_automonk_file(file_path):
    """Import an automonk rig file with specific import options."""
    mc.file(
        file_path,
        i=True,
        type='mayaAscii',
        ignoreVersion=True,
        options='v=0',
        renameAll=False,
        renamingPrefix='import_mixamo',
        mergeNamespacesOnClash=False,
        preserveReferences=True)


def import_file(file_path, namespace='default_import_namespace'):
    """Import File."""
    mc.file(
        file_path,
        i=True,
        type='mayaAscii',
        ignoreVersion=True,
        options='v=0',
        renameAll=True,
        mergeNamespacesOnClash=False,
        namespace=namespace,
        preserveReferences=True,
    )


def import_obj(file_path):
    return mc.file(
        file_path, i=True, type='OBJ', ignoreVersion=True,
        mergeNamespacesOnClash=False, rpr='new', options='mo=1',
        returnNewNodes=True, pr=True)


def export_obj(file_path):
    scene.load_plugin('objExport')
    options = ('groups=0;ptgroups=0;materials=0;smoothing=0;normals=0')
    return mc.file(
        file_path, force=True, options=options,
        type='OBJexport',
        preserveReferences=False,
        exportSelected=True)


def reference_file(file_path, namespace='default_reference_namespace'):
    """Import a File as a reference."""
    mc.file(
        file_path, reference=True, type='mayaAscii', ignoreVersion=True,
        options='v=0', mergeNamespacesOnClash=False,
        preserveReferences=True, namespace=namespace)
