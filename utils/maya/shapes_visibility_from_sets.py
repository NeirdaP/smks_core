import maya.cmds as mc
import logging
import traceback


def get_shapes_from_set(set_name):
    """
    Return a list of the shapes.
    """
    item_type = mc.objectType(set_name)
    if item_type != 'objectSet':
        raise TypeError(
            "Object '{}'  (type: '{}') is not an 'objectSet'!"
            .format(set_name, item_type))

    set_members = mc.sets(set_name, q=True)
    shapes = []
    if set_members:
        for item in set_members:
            shapes.extend(mc.listRelatives(item, ad=True, shape=True))

    logging.debug('shapes:')
    for shape in shapes:
        logging.debug('    - {}'.format(shape))

    return shapes


def display_shape(item, state=False):
    if not item:
        print "Please provide an item to hide"
        return False
    shapes = mc.listRelatives(item, shapes=True)
    logging.debug('shapes: {}'.format(shapes))
    for shape in shapes:
        action = 'Hiding'
        if state:
            action = 'Showing'
        logging.debug("{} shape '{}'...".format(action, shape))
        mc.setAttr('{}.visibility'.format(shape), state)
    return True


def display_shapes(items, state=False):
    if not items:
        print "Please provide at least one item to hide"
        return False
    for item in items:
        display_shape(item=item, state=state)
    return True


def toggle_shapes_from_set_visibility(selected_set=None, state=False):
    mc.undoInfo(openChunk=True)
    try:
        if not selected_set:
            selected_sets = mc.ls(sl=True, type='objectSet')
            if not selected_sets:
                print "Please provide a set to hide members shapes"
                return False

        success = True
        for selected_set in selected_sets:
            items = mc.sets(selected_set, query=True)
            if type(items) in (list, unicode, str):
                success = display_shapes(items=items, state=state)
            else:
                print "Unrecognized items {}".format(items)
        return success
    except Exception:
        traceback.print_exc()
    mc.undoInfo(closeChunk=True)


def hide_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=False)


def show_shapes_from_set(selected_set=None):
    return toggle_shapes_from_set_visibility(
        selected_set=selected_set, state=True)
