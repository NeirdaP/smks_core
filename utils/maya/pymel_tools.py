import logging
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


def get_pymel_item(item):
    """
    Convert given item into a pymel instance or return item if it already is
    :return: PyNode instance of given item, or item if it already is
    :rtype: pm.PyNode
    """
    if item is None:
        raise NameError('Expected a string or a Pymel item, got \'None\'')
    try:
        return pm.PyNode(item)
    except Exception as e:
        logging.warning(e)
        return item
