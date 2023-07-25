"""Selection Module."""
import maya.cmds as mc
import pymel.core as pm
from smks_core.logging import LOGGER, SPACE, Indent
from ..shapes import PM_COMPONENT_TYPES
from ..shapes import PM_DEFORMABLE_TYPES
from ..xforms import TRANSFORM_TYPES
from ..naming import get_pattern_from_name_parts
from ..naming import get_namespaces_from_items
from ..naming import get_replaced_items
from ..scene import mPrint


def clear_selection():
    """Clear current Maya Selection."""
    mc.select(clear=True)


def track_select_order():
    """Activate Selection Order Tracking."""
    mc.headsUpMessage('Now Tracking The Selection Order...')
    mc.selectPref(trackSelectionOrder=True)


def get_controllers_from_namespaces_seq(ns_seq, anim_suffix='*_anim'):
    """Return controllers from namespace sequence."""
    LOGGER.debug('ns_seq: {}'.format(ns_seq))

    body_controllers_pattern = get_pattern_from_name_parts(
        ns_seq, anim_suffix)
    controllers = mc.ls(body_controllers_pattern)

    LOGGER.debug(
        '{}controllers: {}'.format(SPACE, controllers))
    for controller in controllers:
        LOGGER.debug('{} - {}'.format(SPACE * 2, controller))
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
    LOGGER.debug('Getting namespace_seqs from selection...')
    namespace_seqs = get_namespaces_from_items(get_selected_items())
    LOGGER.debug('namespace_seqs: {}'.format(namespace_seqs))
    for ns_seq in namespace_seqs:
        LOGGER.debug('{} - {}'.format(SPACE, ns_seq))
    if not namespace_seqs:
        LOGGER.warning('No namespace found from selection.')

    # Add Optionnal Facial Namespace
    LOGGER.debug('Adding facial_namespace if necessary...')
    body_namespace_seqs = []
    facial_namespace_seqs = []
    if pattern in ('all', facial_namespace):
        for ns_seq in namespace_seqs:
            LOGGER.debug('{} - {}'.format(SPACE, ns_seq))
            if ns_seq:
                if facial_namespace not in ns_seq:
                    body_namespace_seqs.append(ns_seq)
                    new_seq = list(ns_seq)
                    new_seq.append(facial_namespace)
                    facial_namespace_seqs.append(new_seq)
                else:
                    facial_namespace_seqs.append(ns_seq)
    LOGGER.debug('body_namespace_seqs: {}'.format(body_namespace_seqs))
    for ns_seq in body_namespace_seqs:
        LOGGER.debug('{} - {}'.format(SPACE, ns_seq))

    LOGGER.debug('facial_namespace_seqs: {}'.format(facial_namespace_seqs))
    for ns_seq in facial_namespace_seqs:
        LOGGER.debug('{} - {}'.format(SPACE, ns_seq))

    # Get controllers from namespace sequences
    assets = []
    body_controllers = []
    for body_namespace_seq in body_namespace_seqs:
        LOGGER.debug('body_namespace_seq: {}'.format(body_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            body_namespace_seq, anim_suffix)
        assets.append(':'.join(body_namespace_seq))
        if controllers:
            body_controllers.extend(controllers)
    LOGGER.debug('body_controllers ({}):'.format(len(body_controllers)))
    for controller in body_controllers:
        LOGGER.debug('{} - {}'.format(SPACE, controller))

    facial_controllers = []
    for facial_namespace_seq in facial_namespace_seqs:
        LOGGER.debug('facial_namespace_seq: {}'.format(facial_namespace_seq))
        controllers = get_controllers_from_namespaces_seq(
            facial_namespace_seq, anim_suffix)
        if controllers:
            facial_controllers.extend(controllers)
    LOGGER.debug('facial_controllers ({}):'.format(len(facial_controllers)))
    for controller in facial_controllers:
        LOGGER.debug('{} - {}'.format(SPACE, controller))

    # Get Controllers to select -----------------------------------------------
    controllers = []
    if pattern == 'all':
        controllers = body_controllers + facial_controllers
    elif pattern == 'facial':
        controllers = facial_controllers
    elif pattern == 'body':
        controllers = body_controllers
    LOGGER.debug('controllers: {}'.format(controllers))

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
        LOGGER.warning(
            "Selected only {}/{} found controller{} '{}'."
            .format(sel_amount, ctrl_amount, 's' * plural, assets))
    else:
        LOGGER.debug(
            "Selected {} controller{} from {} asset{}: {}.".format(
                sel_amount,
                's' * plural,
                assets_amount,
                's' * assets_plural,
                assets))


def select_replaced_items(items, search='', replace=''):
    """Select Replaced Items."""
    valid_items_types = list, tuple
    if not isinstance(items, valid_items_types):
        raise TypeError('Expected items of type {}, got {}'.format(
            valid_items_types, type(items)))
    if not items:
        mPrint("items argument can not be empty!")

    if not search and not replace:
        mPrint(
            "Both search and replace are empty!"
            " select_replaced_items() aborted.")

    replaced_items = get_replaced_items(items, search, replace)
    mc.select(replaced_items, r=True)


def select_items(items, replace=True):
    """
    Select Specified items in a replace fashion (by default).
    :param items: list of Maya nodes to select.
    :type items: list, tuple
    :param replace: optional argument to replace the current selection default
    is True.
    :type replace: bool
    """
    valid_items_types = list, tuple
    if not isinstance(items, valid_items_types):
        raise TypeError(f'Expected items argument of type {valid_items_types}, '
                        f'got {type(items)}')
    LOGGER.debug(f'Items ({len(items)}):')
    for item in items:
        LOGGER.debug(f'{SPACE}- {item}')
    LOGGER.info(f'pm.select({[_.name() for _ in items]}, replace={replace})')
    pm.select(items, replace=replace)


def get_selected_items(os=False, fl=False, ordered_selection=False, typ=None):
    """
    Return a list of selected Items.
    :param os:
    :type os:
    :param fl:
    :type fl:
    :param ordered_selection:
    :type ordered_selection:
    :param typ:
    :type typ:
    :return:
    :rtype:
    """
    ls_arguments = {
        'fl': fl,
        'sl': True,
        # 'sn': True,
        'long': True,
    }
    if os or ordered_selection:
        ls_arguments['sl'] = False
        ls_arguments['os'] = True

    if typ:
        ls_arguments['typ'] = typ
    LOGGER.debug('ls_arguments: {}'.format(ls_arguments))

    selected_items = pm.ls(**ls_arguments)
    LOGGER.debug('selected_items: {}'.format(selected_items))
    if not selected_items:
        LOGGER.warning('No item selected')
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


def get_selected_transforms(ordered_selection=False):
    """
    Get Selected Transforms.

    Return every transform that is selected or associated with selected
    items such as components
    Return strictly selected transforms if from_components is set to False.
    """
    selected_transforms = pm.ls(type='transform', sl=True)
    LOGGER.debug('selected_transforms: {}'.format(selected_transforms))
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


def get_selected_items_of_shape_type(typ, ordered_selection=False, indent=0):
    """Return Selected Items of Shape Type."""
    ind = Indent(indent)
    selected_items = get_selected_items(ordered_selection=ordered_selection)
    LOGGER.debug('{}selected_items: {}'.format(ind.nt(), selected_items))
    transforms = []
    for item in selected_items:
        LOGGER.debug('{}- {}'.format(ind.nt(1), item))
        LOGGER.debug('{}typ: {}'.format(ind.nt(2), typ))
        shapes = pm.listRelatives(item, shapes=True, typ=typ)
        LOGGER.debug('{}shapes:'.format(ind.nt(3)))
        if shapes and item not in transforms:
            transforms.append(item)
    amount = 0
    LOGGER.debug(
        "{}Found {} transform{} of type '{}' from selection".format(
            ind.nt(), amount, 'es' * (amount > 1), typ))
    for transform in transforms:
        LOGGER.debug('{}- {}'.format(ind.nt(1), transform))
    return list(transforms)


def get_selected_components_of_shape_type(
        typ, ordered_selection=False, indent=0):
    ind = Indent(indent)
    selected_items = get_selected_items(ordered_selection=ordered_selection)
    LOGGER.debug('selected_items: {}'.format(selected_items))
    components = []
    for item in selected_items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
        if type(item) in PM_COMPONENT_TYPES:
            LOGGER.debug('{}shapes:'.format(ind.nt(2)))
            components.append(item)
    return list(components)


def get_selected_deformables(ordered_selection=False, indent=0):
    """Return Selected Deformables."""
    deformables = []
    ind = Indent(indent)
    LOGGER.debug('{}Getting selected deformables...'.format(ind.nt()))
    LOGGER.debug('{}lib.PM_DEFORMABLE_TYPES: '.format(
        ind.nt(1), PM_DEFORMABLE_TYPES))
    for typ in PM_DEFORMABLE_TYPES:
        LOGGER.debug('{}typ: {}'.format(ind.nt(1), typ))
        items = get_selected_items_of_shape_type(
            typ=typ, ordered_selection=ordered_selection)
        LOGGER.debug('{}items ({}): {}'.format(ind.nt(2), len(items), items))
        deformables.extend(items)
    LOGGER.debug('{}Returning {} deformables: {}'.format(
        ind.nt(1), len(deformables), deformables))
    return deformables


def get_selected_components(ordered_selection=False, indent=0):
    ind = Indent(indent)
    components = []
    LOGGER.debug('Getting selected components...')
    for typ in PM_COMPONENT_TYPES:
        LOGGER.debug('{}typ: {}'.format(ind.nt(1), typ))
        items = get_selected_components_of_shape_type(
            typ=typ, ordered_selection=ordered_selection)
        components.extend(items)
    return components


def get_selected_locators(ordered_selection=False):
    """Return Selected Locators."""
    return get_selected_items_of_shape_type(
        typ='locator', ordered_selection=ordered_selection)


def get_selected_sets():
    """Return Selected Sets."""
    return pm.ls(sl=True, type='objectSet')


def get_selected_reference():
    """Return selected Reference."""
    return pm.ls(ls=True, type='reference')


def get_selected_meshes(ordered_selection=False):
    """Return every selected item that is or has a mesh shape."""
    return get_selected_items_of_shape_type(
        typ='mesh', ordered_selection=ordered_selection)


def get_selected_curves(ordered_selection=False):
    """Return every selected item that is or has a nurbsCurve shape."""
    return get_selected_items_of_shape_type(
        typ='nurbsCurve', ordered_selection=ordered_selection)


def get_selected_non_linears(ordered_selection=False):
    """Return Selected NonLinear deformers."""
    LOGGER.info('Returning selected nonLinears')
    return get_selected_items(
        ordered_selection=ordered_selection, typ='nonLinear')
    # return get_selected_items_of_shape_type(
    #     typ='nonLinear', ordered_selection=ordered_selection)


def get_selected_squash_handle(ordered_selection=False):
    return get_selected_items_of_shape_type(
        ordered_selection=ordered_selection, typ='deformSquash')


def get_selected_bend_handle(ordered_selection=False):
    return get_selected_items_of_shape_type(
        ordered_selection=ordered_selection, typ='deformBend')


def get_selected_non_linear_handles(ordered_selection=False):
    return get_selected_items_of_shape_type(
        ordered_selection=ordered_selection, typ=['deformSquash', 'deformBend'])


def get_selected_deformers():
    """Get deformers list."""
    selected_deformers = []
    selected_items = get_selected_items()
    for item in selected_items:
        if type(item) is pm.nt.NonLinear:
            selected_deformers.append(item)
        elif type(item) in TRANSFORM_TYPES:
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
    LOGGER.debug('Found {} deformer{} from {} selected_items'.format(
        amount, 's' * plural, len(selected_items)))
    return selected_deformers


def get_selected_joints():
    """Return selected items of type joint."""
    # selected_joints = []
    # for item in get_selected_items():
    #     if type(item) is pm.nt.Joint:
    #         selected_joints.append(item)
    return pm.ls(sl=True, type='joint')
    # return selected_joints


def get_selected_items_of_type(item_type, ordered_selection=False):
    """Return a list."""
    if ordered_selection:
        return pm.ls(type=item_type, orderedSelection=ordered_selection)
    else:
        return pm.ls(type=item_type, selection=True)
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
    # return callback(ordered_selection=ordered_selection)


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
    LOGGER.debug('settings:')
    for obj_setting, attr_setting in settings:
        LOGGER.debug("{}- '{}'".format(SPACE, obj_setting))

        # Get Objects
        LOGGER.debug("{}Getting '{}'...".format(SPACE * 2, obj_setting))
        object_dict = {'query': True}
        object_dict[obj_setting] = True
        objects = pm.channelBox(channel_box, **object_dict)

        if objects:
            LOGGER.debug(
                "{}found {} objects in '{}'".format(
                    SPACE * 2, len(objects), obj_setting))

            # Get Attributes
            LOGGER.debug("{}Getting '{}'...".format(SPACE * 3, attr_setting))
            attributes_dict = {'query': True}
            attributes_dict[attr_setting] = True
            attributes = pm.channelBox(channel_box, **attributes_dict)

            if attributes:
                LOGGER.debug(
                    "{}found {} attributes in '{}'".format(
                        SPACE * 3, len(attributes), attr_setting))
                for obj in objects:
                    for attr in attributes:
                        return_list.append(pm.Attribute(obj + '.' + attr))
        else:
            LOGGER.debug(
                "{}No object could be found from '{}'".format(
                    SPACE * 2, attr_setting))

    LOGGER.debug('return_list: {}'.format(return_list))
    if not return_list:
        LOGGER.warning('No attribute selected')
    return return_list
