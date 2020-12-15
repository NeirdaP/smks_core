"""File Module."""
import pymel.core as pm
import maya.cmds as mc
import maya.mel as mel
from . import scene


def get_scene_path(startingDirectory):
    """Get Scene Path."""
    return pm.fileDialog2(
        startingDirectory=startingDirectory, fileMode=1)[0]


def import_mixamo_file(file_path):
    """Import a mixamo file with specific import options."""
    pm.file(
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
    pm.file(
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
    # pm.file(
    #     file_path,
    #     i=True,
    #     type='mayaAscii',
    #     ignoreVersion=True,
    #     options='v=0',
    #     renameAll=True,
    #     mergeNamespacesOnClash=False,
    #     namespace=namespace,
    #     preserveReferences=True,
    # )
    return pm.importFile(
        file_path, namespace=namespace,
        ignoreVersion=True,
        mergeNamespacesOnClash=False, renameAll=True, preserveReferences=True,
        returnNewNodes=True)


# def import_obj(file_path):
#     return pm.file(
#         file_path, i=True, type='OBJ', ignoreVersion=True,
#         mergeNamespacesOnClash=False, rpr='new', options='mo=1',
#         returnNewNodes=True, pr=True)
#     return pm.importFile(
#         file_path, namespace=namespace,
#         ignoreVersion=True,
#         mergeNamespacesOnClash=False, renameAll=True, preserveReferences=True)


def export_obj(file_path):
    scene.load_plugin('objExport')
    return mel.eval(
        'file -force -options "groups=0;ptgroups=0;materials=0;'
        'smoothing=0;normals=0" -typ "OBJexport" -es "E:/TPS/wall_msh.obj";')
    # options = ('groups=0; ptgroups=0; materials=0; smoothing=0; normals=0')
    # return mc.file(
    #     file_path, force=True, options=options,
    #     type='OBJexport',
    #     preserveReferences=False,
    #     exportSelected=True)
    # return pm.exportSelected(
    #     file_path,
    #     type='OBJexport',
    #     force=True,
    #     options="groups=0;ptgroups=0;materials=0;smoothing=0;normals=0",
    # )


def reference_file(file_path, namespace='default_reference_namespace'):
    """Import a File as a reference."""
    # pm.file(
    #     file_path, reference=True, type='mayaAscii', ignoreVersion=True,
    #     options='v=0', mergeNamespacesOnClash=False,
    #     preserveReferences=True, namespace=namespace)
    pm.createReference(
        file_path,
        namespace=namespace,
        # reference=True,
        # type='mayaAscii',
        # ignoreVersion=True,
        # options='v=0',
        # mergeNamespacesOnClash=False,
        # preserveReferences=True,
    )
