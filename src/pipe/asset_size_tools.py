from maya import cmds

from smks_core.src.logging import LOGGER
from .file_paths import LENGTH_PUPPET_FILE_PATH
from smks_core.src.maya.files.actions import reference_file
from smks_core.src.maya.naming_conventions.constants import (LENGTH_PUPPET_NAMESPACE,
                                                             LENGTH_PUPPET_REF_NODE)
from smks_core.src.maya.references.cmds import remove_reference


def reference_length_puppet(file_path=LENGTH_PUPPET_FILE_PATH,
                            namespace=LENGTH_PUPPET_NAMESPACE):
    return reference_file(file_path, namespace=namespace)

def remove_length_puppet(ref_node=LENGTH_PUPPET_REF_NODE):
    remove_reference(ref_node)

def manage_length_puppet(ref_node='length_puppetRN'):
    if cmds.objExists(ref_node):
        remove_length_puppet()
    else:
        result = reference_length_puppet()
        LOGGER.info('result: {}'.format(result))

