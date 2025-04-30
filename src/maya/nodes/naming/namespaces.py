from maya import cmds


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
