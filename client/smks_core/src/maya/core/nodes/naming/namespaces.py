from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER, SPACE


def get_namespaces():
    return cmds.namespaceInfo(listOnlyNamespaces=True, r=False)


def check_namespace(namespace):
    return cmds.namespace(exists=namespace)


def delete_namespace(namespace):
    """
    Delete given namespace (and its content) from the scene.
    """
    if cmds.namespaceInfo(currentNamespace=True) == namespace:
        cmds.namespace(setNamespace=':')
    cmds.namespace(deleteNamespaceContent=True, removeNamespace=namespace)


def get_namespace(item: str) -> str:
    namespace_parts = item.split(':')
    namespace = ''
    if len(namespace_parts) > 1:
        namespace = ':'.join(namespace_parts[:-1])
    return namespace
