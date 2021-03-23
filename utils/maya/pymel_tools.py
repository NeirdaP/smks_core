import pymel.core as pm


def cast_node(name):
    """
    Get a PyNode instance from given item name. return type depends on the
    original maya type of item

    :return: A PyNode instance of given item
    :rtype: pm.PyNode
    """
    return pm.PyNode(name)


def get_namespace(pynode):
    """
    Return item's namespace using builtin pymel method namespace()

    :return: namespace or '' if none
    :rtype: unicode
    """
    return pynode.namespace()
