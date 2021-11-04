"""File Module."""
import os
import pymel.core as pm
import maya.mel as mel
from . import scene
from smks_core.utils.python import logging_tools
LOGGER = logging_tools.get_smks_core_logger()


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
    return pm.importFile(
        file_path, namespace=namespace,
        ignoreVersion=True,
        mergeNamespacesOnClash=False, renameAll=True, preserveReferences=True,
        returnNewNodes=True)


def export_obj(file_path):
    """
    Export selected as obj file
    Note: mel.eval allows to specify options to avoid exporting materials
    """
    scene.load_plugin('objExport')
    LOGGER.info('exporting selected items to location:')
    LOGGER.info('file_path: {}'.format(file_path))
    dirname = os.path.dirname(file_path)
    if not os.path.isdir(dirname):
        message = ('Required dirname: {} does not exist'.format(
            dirname))
        LOGGER.warning(message)
        # raise RuntimeError(message)
        LOGGER.info('Creating directory {}...'.format(dirname))
        os.mkdir(dirname)
    options = ('groups=0;ptgroups=0;materials=0;smoothing=0;normals=0')
    return mel.eval(
        'file -force -options "{}" -typ "OBJexport" -es "{}";'
        .format(options, file_path.replace('\\', '/')))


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


def get_windows_path(maya_file_path):
    """
    :return: file path using exclusively '\\' separators
    :rtype: str
    """
    win_path = maya_file_path.replace('/', '\\')
    return win_path


def get_maya_path(windows_file_path):
    """
    :return: file path using exclusively '/' separators
    :rtype: str
    """
    maya_path = windows_file_path.replace('\\', '/')
    return maya_path
