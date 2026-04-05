from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER

from smks_core.src.maya.core.file_utils import reference_file
from smks_core.src.maya.core.references_utils import remove_reference
from smks_core.src.maya.naming_conventions.constants import (
    LENGTH_PUPPET_NAMESPACE, LENGTH_PUPPET_REF_NODE)

# Local Relative Imports
from .constants import LENGTH_PUPPET_FILE_PATH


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

