from maya import cmds
from ..maya import files, references
from smks_core.logging import LOGGER
from .directories import LENGTH_PUPPET_FILE_PATH
from ..maya.naming_conventions import (LENGTH_PUPPET_NAMESPACE,
                                       LENGTH_PUPPET_REF_NODE, )


def reference_length_puppet(file_path=LENGTH_PUPPET_FILE_PATH,
                            namespace=LENGTH_PUPPET_NAMESPACE):
    files.reference_file(file_path, namespace=namespace)

def remove_length_puppet(ref_node=LENGTH_PUPPET_REF_NODE):
    references.remove_reference(ref_node)

def manage_length_puppet(ref_node='length_puppetRN'):
    if cmds.objExists(ref_node):
        remove_length_puppet()
    else:
        result = reference_length_puppet()
        LOGGER.info('result: {}'.format(result))

