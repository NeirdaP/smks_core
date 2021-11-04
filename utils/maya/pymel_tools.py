from smks_core.utils.python import logging_tools
import pymel.core as pm

LOGGER = logging_tools.get_smks_core_logger()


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
        LOGGER.warning(e)
        return item


def check_pymel_types():
    """
    Count occurences of eache type present in the scene and then try to
    instanciate one of each found type.
    """
    # SNIPPET: GET COUNT FOR ALL TYPES
    allColl = pm.ls('*')
    typeColl = list(set([x.type() for x in allColl]))
    # counter = 0

    typeCollCount = [[len(pm.ls(type=x)), x] for x in typeColl]
    typeCollCount.sort(key=lambda x: x[0])

    for typeCount, eachType in typeCollCount:
        if typeCount > 0:
            print('{:<5} {}'.format(typeCount, str(eachType)))

            # Try to instantiate one as a PyNode, and see if it causes a
            # warning.
            pm.PyNode(pm.ls(type=eachType)[0])
