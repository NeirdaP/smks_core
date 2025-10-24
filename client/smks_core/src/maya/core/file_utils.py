import os

from maya import cmds, mel

from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.maya.plugins import load_plugin


def import_file(file_path, namespace='default_import_namespace'):
    """Import File."""
    return cmds.importFile(file_path,
                           namespace=namespace,
                           ignoreVersion=True,
                           mergeNamespacesOnClash=False,
                           renameAll=True,
                           preserveReferences=True,
                           returnNewNodes=True)


def export_obj(file_path):
    """
    Export selected as obj file
    Note: mel.eval allows to specify options to avoid exporting materials
    """
    load_plugin('objExport')
    dirname = os.path.dirname(file_path)
    if not os.path.isdir(dirname):
        message = ('Required dirname: {} does not exist'.format(dirname))
        LOGGER.warning(message)
        # raise RuntimeError(message)
        os.mkdir(dirname)
    options = ('groups=0;ptgroups=0;materials=0;smoothing=0;normals=0')
    return mel.eval('file -force -options "{}" -typ "OBJexport" -es "{}";'
                    .format(options, file_path.replace('\\', '/')))


def reference_file(file_path, namespace='default_reference_namespace'):
    """Import a File as a reference."""
    cmds.createReference(file_path, namespace=namespace)
