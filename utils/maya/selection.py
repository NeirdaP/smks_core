"""Selection Module."""
import maya.cmds as mc
import pymel.core as pm
import logging
from . import lib, name, scene


SPACE = ' ' * 4


def clear_selection():
    """Clear current Maya Selection."""
    mc.select(clear=True)


def track_select_order():
    """Activate Selection Order Tracking."""
    mc.headsUpMessage('Now Tracking The Selection Order...')
    mc.selectPref(trackSelectionOrder=True)


def get_controllers_from_namespaces_seq(ns_seq, anim_suffix='*_anim'):
    """Return controllers from namespace sequence."""
    logging.debug('ns_seq: {}'.format(ns_seq))

    body_controllers_pattern = name.get_pattern_from_name_parts(
        ns_seq, anim_suffix)
    controllers = mc.ls(body_controllers_pattern)

    logging.debug(
        '{}controllers: {}'.format(SPACE, controllers))
    for controller in controllers:
        logging.debug('{} - {}'.format(SPACE * 2, controller))
    return controllers


def select_controllers(
        pattern='all', anim_suffix='*_anim', facial_namespace='facial'):
    """
    Select Controllers.

    Select all maya items by name, following this pattern example:
    'Character_id0:*_anim'
    'Character_id0:facial:*_anim'.
    """
    # Get namespace_seqs
    logging.debug('Getting namespace_seqs from selection...')
    namespace_seqs = name.get_namespaces_from_items(get_selected_items())
    logging.debug('namespace_seqs: {}'.format(namespace_seqs))
    for ns_seq in namespace_seqs:
        logging.debug('{} - {}'.format(SPACE, ns_seq))
    if not namespace_seqs:
        logging.warning('No namespace found from selection.')

    # Add Optionnal Facial Namespace
    logging.debug('Adding facial_namespace if necessary...')
    body_namespace_seqs = []
    facial_namespace_seqs = []
    if pattern in ('all', facial_namespace):
        for ns_seq in namespace_seqs:
            logging.debug('{} - {}'.format(SPACE, ns_seq))
            if ns_seq:
                if facial_namespace not in ns_seq:
                    body_namespace_seqs.append(ns_seq)
                    new_seq = list(ns_seq)
                    new_seq.append(facial_namespace)
                    facial_namespace_seqs.append(new_seq)
                else:
                    facial_namespace_seqs.append(ns_seq)
    logging.debug('body_namespace_seqs: {}'.format(body_namespace_seqs))
    for ns_seq in body_namespace_seqs:
        logging.debug('{} - {}'.format(SPACE, ns_seq))

    logging.debug('facial_namespace_seqs: {}'.format(facial_namespace_seqs))
    for ns_seq in facial_namespace_seqs:
        logging.debug('{} - {}'.format(SPACE, ns_seq))

    # Get controllers from namespace sequences
    assets = []
    body_controllers = []
    for body_namespace_seq in body_namespace_seqs:
        logging.debug('body_namespace_seq: {}'.format(body_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            body_namespace_seq, anim_suffix)
        assets.append(':'.join(body_namespace_seq))
        if controllers:
            body_controllers.extend(controllers)
    logging.debug('body_controllers ({}):'.format(len(body_controllers)))
    for controller in body_controllers:
        logging.debug('{} - {}'.format(SPACE, controller))

    facial_controllers = []
    for facial_namespace_seq in facial_namespace_seqs:
        logging.debug('facial_namespace_seq: {}'.format(facial_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            facial_namespace_seq, anim_suffix)
        if controllers:
            facial_controllers.extend(controllers)
    logging.debug('facial_controllers ({}):'.format(len(facial_controllers)))
    for controller in facial_controllers:
        logging.debug('{} - {}'.format(SPACE, controller))

    # Get Controllers to select -----------------------------------------------
    controllers = []
    if pattern == 'all':
        controllers = body_controllers + facial_controllers
    elif pattern == 'facial':
        controllers = facial_controllers
    elif pattern == 'body':
        controllers = body_controllers
    logging.debug('controllers: {}'.format(controllers))

    mc.select(controllers, r=True)
    selected = mc.ls(sl=True)

    sel_amount = len(selected)
    ctrl_amount = len(controllers)
    assets_amount = len(assets)

    plural = False
    if sel_amount > 1:
        plural = True

    assets_plural = False
    if assets_amount > 1:
        assets_plural = True

    if sel_amount != ctrl_amount:
        logging.warning(
            "Selected only {}/{} found controller{} '{}'."
            .format(sel_amount, ctrl_amount, 's' * plural, assets))
    else:
        logging.debug(
            "Selected {} controller{} from {} asset{}: {}.".format(
                sel_amount,
                's' * plural,
                assets_amount,
                's' * assets_plural,
                assets))


def select_replaced_items(items=[], search='', replace=''):
    """Select Replaced Items."""
    if not items:
        scene.mPrint("items argument can not be empty!")

    if search == '' and replace == '':
        scene.mPrint(
            "Both search and replace are empty!"
            " select_replaced_items() aborted.")

    replaced_items = name.get_replaced_items(items, search, replace)
    mc.select(replaced_items, r=True)


def select_items(items=[], replace=True):
    """Select Specified items in a replace fashion (by default)."""
    logging.debug('Items ({}):'.format(len(items)))
    for item in items:
        logging.debug('{}- {}'.format(SPACE, item))
    pm.select(items, replace=replace)


def get_selected_items(os=False, fl=False, orderedSelection=False, typ=None):
    """Return selected Items."""
    ls_arguments = {
        'fl': fl,
        'sl': True,
        # 'sn': True,
        'long': True,
    }
    if os or orderedSelection:
        ls_arguments['sl'] = False
        ls_arguments['os'] = True

    if typ:
        ls_arguments['typ'] = typ
    logging.debug('ls_arguments: {}'.format(ls_arguments))

    selected_items = pm.ls(**ls_arguments)
    logging.debug('selected_items: {}'.format(selected_items))
    if not selected_items:
        logging.warning('No item selected')
    return selected_items


def get_selected_vertices(ex=True):
    """Return selected Vertices."""
    return pm.filterExpand(ex=ex, sm=31)


def get_selected_edges(ex=True):
    """Return selected Edges."""
    return pm.filterExpand(ex=ex, sm=32)


def get_selected_faces(ex=True):
    """Return selected Faces."""
    return pm.filterExpand(ex=ex, sm=34)


def get_selected_cvs(ex=True):
    """Return selected Control Vertices."""
    return pm.filterExpand(ex=ex, sm=28)


def get_selected_transforms(orderedSelection=False):
    """
    Get Selected Transforms.

    Return every transform that is selected or associated with selected
    items such as components
    Return strictly selected transforms if from_components is set to False.
    """
    selected_transforms = pm.ls(type='transform', sl=True)
    logging.info('selected_transforms: {}'.format(selected_transforms))
    return selected_transforms


def get_related_transforms():
    selected_items = get_selected_items()
    transforms = []
    for item in selected_items:
        transform = item.split('.')[0]
        if transform not in transforms:
            transforms.append(transform)

    if not transforms:
        raise RuntimeError('No transform selected')
    return transforms


def get_selected_items_of_shape_type(typ, orderedSelection=False):
    """Return Selected Items of Shape Type."""
    selected_items = get_selected_items(orderedSelection=orderedSelection)
    logging.debug('selected_items: {}'.format(selected_items))
    transforms = []
    for item in selected_items:
        logging.debug('{}- {}'.format(SPACE, item))
        shapes = pm.listRelatives(item, shapes=True, typ=typ)
        logging.debug('{}shapes:'.format(SPACE * 2))
        if shapes and item not in transforms:
            transforms.append(item)
    amount = 0
    plural = ''

    # transforms = set(matching_transforms)
    if transforms:
        amount = len(transforms)
        if amount > 1:
            plural = 'es'
    logging.debug(
        "Found {} transform{} of type '{}' from selection".format(
            amount, plural, typ))
    for transform in transforms:
        logging.debug('{}- {}'.format(SPACE, transform))
    return list(transforms)


def get_selected_deformables(orderedSelection=False):
    """Return Selected Deformables."""
    deformables = []
    for typ in lib.DEFORMABLE_TYPES:
        items = get_selected_items_of_shape_type(
            typ=typ, orderedSelection=orderedSelection)
        deformables.extend(items)
    return deformables


def get_selected_locators(orderedSelection=False):
    """Return Selected Locators."""
    return get_selected_items_of_shape_type(
        typ='locator', orderedSelection=orderedSelection)


def get_selected_sets():
    """Return Selected Sets."""
    return pm.ls(sl=True, type='objectSet')


def get_selected_reference():
    """Return selected Reference."""
    return pm.ls(ls=True, type='reference')


def get_selected_meshes(orderedSelection=False):
    """Return every selected item that is or has a mesh shape."""
    return get_selected_items_of_shape_type(
        typ='mesh', orderedSelection=orderedSelection)


def get_selected_curves(orderedSelection=False):
    """Return every selected item that is or has a nurbsCurve shape."""
    return get_selected_items_of_shape_type(
        typ='nurbsCurve', orderedSelection=orderedSelection)


def get_selected_nonlinears(orderedSelection=False):
    """Return Selected NonLinear deformers."""
    return get_selected_items_of_shape_type(
        typ='nonLinear', orderedSelection=orderedSelection)


def get_selected_deformers():
    """Get deformers list."""
    selected_deformers = []
    selected_items = get_selected_items()
    for item in selected_items:
        if type(item) is pm.nt.NonLinear:
            selected_deformers.append(item)
        elif type(item) in lib.TRANSFORM_TYPES:
            raw_connections = pm.listConnections(item, s=True)
            if raw_connections:
                connections = list(set(raw_connections))
                for connection in connections:
                    if type(connection) in pm.nt.NonLinear:
                        selected_deformers.append(connection)

    amount = len(selected_deformers)
    plural = False
    if amount > 1:
        plural = True
    logging.debug('Found {} deformer{} from {} selected_items'.format(
        amount, 's' * plural, len(selected_items)))
    return selected_deformers


def get_selected_joints():
    """Return selected items of type joint."""
    selected_joints = []
    for item in get_selected_items():
        if type(item) is pm.nt.Joint:
            selected_joints.append(item)
    return selected_joints


def get_selected_items_of_type(item_type, orderedSelection=False):
    """Return a list."""
    return pm.ls(sl=True, type=item_type, orderedSelection=orderedSelection)
    # callback_dict = {
    #     'transform': get_selected_transforms,
    #     'joint': get_selected_joints,
    #     'objectSet': get_selected_sets,
    #     'mesh': get_selected_meshes,
    #     'attribute': get_selected_attributes,
    #     'nurbsCurve': get_selected_curves,
    #     'deformer': get_selected_deformers,
    #     'reference': get_selected_reference,
    # }

    # types_dict = {
    #     'transform': pm.nt.Transform,
    #     'joint': pm.nt.Joint,
    #     'objectSet': pm.nt.ObjectSet,
    #     'mesh': pm.nt.Mesh,
    #     'attribute': pm.nt.Attribute,
    #     'nurbsCurve': pm.nt.NurbsCurve,
    #     'deformer': pm.nt.Deformer,
    #     'reference': pm.nt.Reference,
    # }
    # callback = callback_dict.get(item_type, get_selected_items)
    # return callback(orderedSelection=orderedSelection)


def get_selected_attributes(main=True, shape=True, history=True, output=True):
    """Return Selected Attributes from the Channel Box."""
    # channel_box = 'mainChannelBox'
    channel_boxes = pm.lsUI(type='channelBox')
    channel_box = channel_boxes[0]
    return_list = []

    settings = []

    fields = []
    if main:
        fields.append('main')
    if shape:
        fields.append('shape')
    if history:
        fields.append('history')
    if output:
        fields.append('output')
    for field in fields:
        settings.append(
            (
                '{}ObjectList'.format(field),
                'selected{}Attributes'.format(field.capitalize())))
    logging.debug('settings:')
    for obj_setting, attr_setting in settings:
        logging.debug("{}- '{}'".format(SPACE, obj_setting))

        # Get Objects
        logging.debug("{}Getting '{}'...".format(SPACE * 2, obj_setting))
        object_dict = {'query': True}
        object_dict[obj_setting] = True
        objects = pm.channelBox(channel_box, **object_dict)

        if objects:
            logging.debug(
                "{}found {} objects in '{}'".format(
                    SPACE * 2, len(objects), obj_setting))

            # Get Attributes
            logging.debug("{}Getting '{}'...".format(SPACE * 3, attr_setting))
            attributes_dict = {'query': True}
            attributes_dict[attr_setting] = True
            attributes = pm.channelBox(channel_box, **attributes_dict)

            if attributes:
                logging.debug(
                    "{}found {} attributes in '{}'".format(
                        SPACE * 3, len(attributes), attr_setting))
                for obj in objects:
                    for attr in attributes:
                        return_list.append(pm.Attribute(obj + '.' + attr))
        else:
            logging.debug(
                "{}No object could be found from '{}'".format(
                    SPACE * 2, attr_setting))

    logging.debug('return_list: {}'.format(return_list))
    if not return_list:
        logging.warning('No attribute selected')
    return return_list
