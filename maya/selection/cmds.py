from typing import List, Union, Tuple

from maya import cmds as mc, cmds

from smks_core.logging import LOGGER, SPACE
from smks_core.maya.naming import (get_replaced_items,
                                   get_namespaces_from_items,
                                   get_pattern_from_name_parts)
from smks_core.maya.nodes.types.enums import MayaDgType
from smks_core.maya.ui.messages import mPrint
from smks_core.maya.selection.pymel import get_selected_items
from smks_core.python.object_types import check_types


def get_node_types_list(
        node_type_input: Union[MayaDgType,
        List[MayaDgType], Tuple[MayaDgType]]) -> List[str]:
    """ Convenient way to turn a MayaNodeType enum into a str."""
    if isinstance(node_type_input, (tuple, list)):
        check_types(node_type_input, MayaDgType, 'maya_node_type')
        node_types_list = [_.value for _ in node_type_input]
    elif isinstance(node_type_input, MayaDgType):
        node_types_list = [node_type_input.value, ]
    else:
        raise TypeError(f'Expected node_type of type (MayaNodeType, list, '
                        f'tuple), got: {node_type_input} of type: '
                        f'{type(node_type_input)}')
    return [_.value for _ in node_types_list]


def get_maya_nodes(
        node_type_input: Union[MayaDgType, List[MayaDgType],
        Tuple[MayaDgType]]=None) -> List[str]:
    node_types = get_node_types_list(node_type_input)
    return cmds.ls(type=node_types)


def get_related_transform(item: str) -> str:
    """
    Args:
        item:
    return either the transform or the shape (not suitable)
    """
    return item.partition('.')[0]


def get_related_transforms(items: list) -> list:
    return list({get_related_transform(_) for _ in items})


# def get_related_transforms():
#     selected_items = get_selected_items()
#     transforms = []
#     for item in selected_items:
#         transform = item.split('.')[0]
#         if transform not in transforms:
#             transforms.append(transform)
#
#     if not transforms:
#         raise RuntimeError('No transform selected')
#     return transforms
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


def get_selection(long_name=True):
    selected_items = mc.ls(selection=True, int=long_name)
    return selected_items
