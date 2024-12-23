from maya import cmds as mc


def get_namespaces():
    return mc.namespaceInfo(listOnlyNamespaces=True, r=False)


def check_namespace(namespace):
    return mc.namespace(exists=namespace)


def delete_namespace(namespace):
    """
    Delete given namespace (and its content) from the scene.

    :return: None
    :rtype: None
    """
    if mc.namespaceInfo(currentNamespace=True) == namespace:
        mc.namespace(setNamespace=':')

    mc.namespace(
        deleteNamespaceContent=True, removeNamespace=namespace)
