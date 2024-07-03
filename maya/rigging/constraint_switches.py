"""Module regrouping tools to create constraint_switches."""
import pymel.core as pm

from smks_core.logging import LOGGER, Indent

from smks_core.exceptions import MatrixSpaceError

from smks_core.maya.attributes.add import add_attr
from smks_core.maya.decorators import undoable
from smks_core.maya.constraints.get.pymel import get_weight_alias_list
from smks_core.maya.constraints.tools.pymel import (create_constraint,
                                                    check_constraint_types)
from smks_core.maya.xforms.pymel import PM_TRANSFORM_TYPES
from smks_core.python.math_tools import compare_list_signs
from smks_core.python.math_tools import compare_list_values

WORLD_PARENT_GRP_NAME = 'world_parent_grp'
WORLD_PARENT = 'World'


def get_nice_names_from_exceptions(leader_items, exceptions):
    """
    Return nice names for each leader item from a given list of exceptions.
    """
    nice_names = []
    for leader_item in leader_items:
        name_parts = leader_item.split('_')
        for exception in exceptions:
            while exception in name_parts:
                name_parts.remove(exception)
        nice_name = ' '.join(name_parts)
        nice_names.append(nice_name)
    return nice_names


def get_nice_names(leader_items, ignore_namespace=True):
    """
    Return a list of nice names built from each of the given leader_items.
    """
    exceptions = ['anim', 'parent', 'null', 'grp']
    side_exceptions = list(exceptions)
    side_exceptions.extend('lcr')
    nice_names = get_nice_names_from_exceptions(leader_items, side_exceptions)
    if len(set(nice_names)) < len(nice_names):
        nice_names = get_nice_names_from_exceptions(leader_items, exceptions)
    nice_names = [n.capitalize() for n in nice_names]
    if ignore_namespace:
        nice_names = [_.split(':')[-1] for _ in nice_names]
    return nice_names


def compare_lists_brute_force(list_of_lists):
    n = len(list_of_lists)
    total = 0
    identical_signs = []
    non_identical_signs = []
    for i in range(n):
        for j in range(i + 1, n):
            LOGGER.debug('Comparing: {} with {}'.format(i, j))
            if compare_list_signs(list_of_lists[i], list_of_lists[j]):
                identical_signs.append('{}, {}: True'.format(i, j))
            else:
                identical_signs.append('{}, {}: False'.format(i, j))
                non_identical_signs.append([i, j])
            total += 1
    LOGGER.debug('Compared a total of {} items'.format(total))
    LOGGER.debug('Found {} non identical signs'.format(len(non_identical_signs)))

    return non_identical_signs


def _check_constrained_items(constrained_items):
    if not constrained_items:
        raise RuntimeError('Please provide at least one constrained_item')

    # check that given constrained_items are transforms
    for item in constrained_items:
        if not isinstance(item, PM_TRANSFORM_TYPES):
            raise TypeError("Expected item of type {}, got {}".format(
                PM_TRANSFORM_TYPES, type(item)))


def _check_constrained_items_scales(constrained_items):
    """
    Check that given constrained_items have consistent world space scales
    :param constrained_items: list of existing Maya Transform nodes
    :type constrained_items: list
    :raise ValueError: if constrained_items do not have consistent scales
    """
    constrained_items_scales = [
        pm.xform(item, q=True, ws=True, s=True) for item in constrained_items]
    non_identical_signs = compare_lists_brute_force(constrained_items_scales)
    if non_identical_signs:
        for i, j in non_identical_signs:
            LOGGER.warning('{}{} has different sign from {}{}'.format(
                i, constrained_items_scales[i], j, constrained_items_scales[j]))
        raise ValueError('Expected constrained_items of same sign scale, '
                         'got {} anomalies'.format(len(non_identical_signs)))


def _check_leader_items(leader_items):
    """
    Check if every given leader_item exists
    :param leader_items:
    :type leader_items: tuple, list
    :raise RuntimeError: if any leader_item does not exist
    :rtype: NoneType
    """
    unrecognized_leader_items = []

    for i, leader_item in enumerate(leader_items):
        if leader_item == WORLD_PARENT:
            if not pm.objExists(WORLD_PARENT_GRP_NAME):
                leader_items[i] = pm.createNode('transform', name=WORLD_PARENT_GRP_NAME)
                if pm.objExists('system_grp'):
                    pm.parent(WORLD_PARENT_GRP_NAME, 'system_grp')
            else:
                leader_items[i] = pm.PyNode(WORLD_PARENT_GRP_NAME)
        else:
            if not pm.objExists(leader_item):
                unrecognized_leader_items.append(leader_item)

    # ask user if parent must be created under the world or ignored when
    # parent could not be found
    force_creation = 0
    if unrecognized_leader_items:
        LOGGER.error(f'{len(unrecognized_leader_items)} leader items could not be found. Do you '
                     f'want to ignore them or to force the creation of a leader_null under the '
                     'world for them anyway?')
        # Choices: Ignore / Force Creation
        if force_creation:
            raise RuntimeError('forcing creation...Not Implemented Yet.')
        else:
            raise RuntimeError('Constraint_switch aborted because of missing leader_items.')


def _get_leader_short_name(leader_item):
    if leader_item == WORLD_PARENT:
        return leader_item.lower()
    else:
        return leader_item.shortName()


def _check_xforms(constrained_item, leader_null, indent=0):
    ind = Indent(indent)

    for channel in ('t', 'ro', 's'):
        kwargs = {'q': True, 'ws': True, channel: True}
        constrained_item_xforms = pm.xform(constrained_item, **kwargs)
        leader_null_xforms = pm.xform(leader_null, **kwargs)

        pre_message = f'{ind.nt()}{channel}'
        message = (f'mismatch between constrained_item \'{constrained_item}\' and leader_null '
                   f'\'{leader_null}\'')
        if False in compare_list_values(
                constrained_item_xforms, leader_null_xforms):
            raise MatrixSpaceError(f'{pre_message} value {message}')
        # if False in compare_list_signs(
        #         constrained_item_xforms, leader_null_xforms):
        #     raise ValueError('{} sign {}'.format(pre_message, message))


def _create_leader_duplicate(constrained_item, leader_item, indent=0):
    ind = Indent(indent)
    constrained_item_matrix = pm.xform(constrained_item, q=True, ws=True, matrix=True)
    leader_null_name = '_'.join([constrained_item.shortName(), _get_leader_short_name(leader_item),
                                 'parent'])
    leader_null = pm.duplicate(constrained_item, po=True, n=leader_null_name)[0]
    constrained_item_parent = constrained_item.getParent()
    LOGGER.info(f'leader_null: {leader_null}')
    LOGGER.info(f'constrained_item_parent: {constrained_item_parent}')
    pm.parent(leader_null, constrained_item_parent)
    # pm.parent(leader_null, leader_item)
    pm.xform(leader_null, ws=True, matrix=constrained_item_matrix)
    pm.parentConstraint(leader_item, leader_null, mo=True)
    pm.scaleConstraint(leader_item, leader_null, mo=True)

    # try:
    #     _check_xforms(constrained_item, leader_null, indent=indent)
    # except MatrixSpaceError as e:
    #     LOGGER.warning('{}, Trying to solve it...'.format(str(e)))
    #     mirror_scale_null = pm.createNode('transform',
    #                                       n='tmp_mirror_scale_null')
    #     pm.parent(leader_null, mirror_scale_null)
    #     mirror_scale_null.scaleX.set(-1)
    #     pm.xform(leader_null, ws=True, matrix=constrained_item_matrix)
    #     pm.parent(mirror_scale_null, leader_item)
    #
    # _check_xforms(constrained_item, leader_null, indent=indent)
    return leader_null


def _consistent_scales(leader_item, constrained_item):
    """
    Return True if scale are consistent (same values and sign on three axes)
    :param leader_item:
    :type leader_item: Maya node
    :param constrained_item:
    :type constrained_item: Maya node
    :return: True if scale are consistent (same values and sign on three
    axes) or False otherwise
    :rtype: bool
    """
    leader_item_scale = pm.xform(leader_item, q=True, ws=True, s=True)
    constrained_item_scale = pm.xform(constrained_item, q=True, ws=True, s=True)

    couple = (leader_item_scale, constrained_item_scale)
    signs = compare_list_signs(*couple)
    if False in signs:
        LOGGER.warning(f'Scales {couple[0]}, {couple[1]} have different signs')
    values = compare_list_values(*couple)
    if False in values:
        LOGGER.warning(f'Scales {couple[0]}, {couple[1]} have different values')

    if False in signs or False in values:
        return False


def _get_valid_leader_item(leader_item, constrained_item, maintain_offset, indent=0):
    """
    Create a valid leader item, which is a duplicate of leader item from given
    leader_item, with the exact same
    world matrix as constrained item, to seamlessly constrain it.
    :param leader_item: leader item that will be the parent of new
    valid_leader_item
    :type leader_item: pm.nt.Transform
    :param constrained_item: item that world matrix need to be matched for
    newly created item.
    :type constrained_item: pm.nt.Transform
    :param maintain_offset: True if maintain offset is required
    :type maintain_offset: bool
    :param indent: logging indentation level
    :type indent: int
    :return: valid leader item transform
    :rtype: pm.nt.Transform
    """
    if leader_item != WORLD_PARENT:
        if not _consistent_scales(leader_item, constrained_item):
            return _create_leader_duplicate(constrained_item, leader_item)
        else:
            if maintain_offset:
                return _create_leader_duplicate(constrained_item, leader_item)
            else:
                return leader_item

    raise RuntimeError(f'Unable to return any valid_leader_item from {leader_item}.')


def _get_valid_leader_items(leader_items, constrained_item, maintain_offset=True, indent=0):
    """
    Get valid leader items from given leader items and constrained items
    which are items with the exact same world matrix as constrained item,
    but which will be children of corresponding leader item.
    :param leader_items: list of leader items.
    :type leader_items: list
    :param constrained_item:
    :type constrained_item: pm.nt.Transform
    :param maintain_offset:
    :type maintain_offset: bool
    :param indent: logging indentation level.
    :type indent: int
    :return: list of valid leader items with the same scale as constrained_item
    :rtype: list
    """
    valid_leader_items = []
    for leader_item in leader_items:
        valid_leader_items.append(_get_valid_leader_item(leader_item, constrained_item,
                                                         maintain_offset))
    return valid_leader_items


def get_control_attr_name(constraint_type):
    assert isinstance(constraint_type, str), (f'Expected str constraint_type, got: '
                                              f'{constraint_type} of type: {type(constraint_type)}'
                                              f'.')
    return f'{constraint_type}_leader'


def get_control_attrs(control_node):
    """
    Return a dict of constraint_switch system related control attributes that control_node may have.
    Args:
        control_node: usually a transform, but could be any Maya node that can hold a custom
        enum attribute.

    Returns:
        dict
    """
    # return pm.listAttr(f'{control_node}.*_leader', type='enum')

    control_attrs = {}
    for constraint_type in ('point', 'orient', 'parent'):
        attrs = pm.ls(f'{control_node}.{constraint_type}_leader')
        if attrs:
            print(f'Found: {attrs} from {constraint_type}')
            if len(attrs) > 1:
                raise IndexError(f'Expected a single attribute for constraint_type '
                                 f'{constraint_type}, got: {len(control_attrs)}.')
            attr = attrs[0]
            print(f'Adding control_attrs[{constraint_type}] = {attr}')
            choices = dict(attr.getEnums())
            sub_dict = {attr: choices}

            control_attrs[constraint_type] = sub_dict

    print('control_attrs:')
    for _, attr in control_attrs.items():
        print(f'    - {_}: {attr}')

    return control_attrs


def _create_constraint(constraint_type, leader_items, constrained_item, control_object,
                       default_leader_index=0, enum_labels=(), indent=0):
    """

    :param constraint_type:
    :type constraint_type: str
    :param leader_items:
    :type leader_items: list
    :param constrained_item:
    :type constrained_item: Maya Node
    :param control_object:
    :type control_object: Maya Node
    :param default_leader_index:
    :type default_leader_index: int
    :param enum_labels: list of enum labels
    :type enum_labels: tuple, list
    :param indent:
    :type indent: int
    :raises:
        IndexError: if enum_labels if not empty, and if length does not match
        leader_items' length.
    """
    ind = Indent(indent)
    if enum_labels:
        leader_length = len(leader_items)
        labels_length = len(enum_labels)
        if labels_length != leader_length:
            raise IndexError(f'Expected an enum label list of the same size as '
                             f'leader_items ({leader_length}), got: '
                             f'{labels_length}.')

    # Create control attr on control object
    add_attr(control_object, attr_type='separator', ln=f'{constraint_type}_switch')
    if not enum_labels:
        enum_labels = get_nice_names(leader_items)
    else:
        enum_labels = get_nice_names(enum_labels)
    en = ':'.join(enum_labels)

    control_attr_name = get_control_attr_name(constraint_type)
    control_attr = add_attr(control_object, 'enum', control_attr_name, en=en,
                            dv=default_leader_index)

    new_constraint = create_constraint(leader_items, constrained_item, constraint_type,
                                       maintain_offset=False)
    weights_aliases = get_weight_alias_list(new_constraint)

    for i, weight_alias in enumerate(weights_aliases):
        # Create network --------------------------------------
        node_name = '_'.join([constrained_item.shortName(),
                              constraint_type,
                              leader_items[i].shortName(),
                              'switch',
                              'cnd'])
        cnd_node = pm.createNode('condition', name=node_name)

        # Set Network nodes values ----------------------------
        cnd_node.firstTerm.set(i)
        cnd_node.colorIfTrueR.set(1)
        cnd_node.colorIfFalseR.set(0)

        # Connect Network input and output --------------------
        pm.connectAttr(control_attr, cnd_node.secondTerm)
        pm.connectAttr(cnd_node.outColorR, weight_alias)


def _constraint_switch(
        constraint_type,
        leader_items,
        constrained_item,
        control_object,
        default_leader_index=0,
        maintain_offset=True,
        ignore_namespaces=True,
        indent=0):
    """

    :param constraint_type: constraint type name
    :type constraint_type: str
    :param leader_items: list of leader items
    :type leader_items: list
    :param constrained_item: item that should become constrained by leader items
    :type constrained_item: Maya node
    :param control_object: item that should hold the enum switch attribute
    :type control_object: Maya node
    :param default_leader_index: default value of the enum switch attribute
    :type default_leader_index: int
    :param maintain_offset:
    :type maintain_offset: bool
    :param ignore_namespaces:
    :type ignore_namespaces:
    :param indent:
    :type indent: int
    :return:
    :rtype:
    """
    leader_items = list(leader_items)
    # short_leader_items = [i.split('|')[-1] for i in leader_items]
    # if ignore_namespaces:
    #     LOGGER.debug('ignoring namespaces...')
    #     short_leader_items = [i.split(':')[-1] for i in short_leader_items]
    # LOGGER.debug('short_leader_items:')
    # for item in short_leader_items:
    #     LOGGER.debug('{}- {}'.format(SPACE, item))

    _check_leader_items(leader_items)

    # Get constrained_item's scale as a reference to compare leader_items with
    valid_leader_items = _get_valid_leader_items(
        leader_items, constrained_item, maintain_offset=maintain_offset)
    _create_constraint(constraint_type,
                       valid_leader_items,
                       constrained_item,
                       control_object,
                       default_leader_index=default_leader_index,
                       enum_labels=leader_items)


@undoable
def add_constraint_switch(
        constraint_types,
        leader_items,
        constrained_items,
        control_object,
        default_leader_index=0,
        maintain_offset=True,
        ignore_namespaces=True,
        indent=0):
    """
    Create a constraint switch system.
    :param constraint_types: list of item among ('point', 'parent', 'orient',
    'scale')
    :type constraint_types: list, tuple
    :param leader_items: list of potential leader items
    :type leader_items: list, tuple
    :param constrained_items: list of elements to constrain
    :type constrained_items: list, tuple
    :param control_object: item that will hold the switch attribute
    :type control_object: Maya item
    :param default_leader_index:
    :type default_leader_index: int
    :param maintain_offset:
    :type maintain_offset: bool
    :param ignore_namespaces:
    :type ignore_namespaces: bool
    :param indent:
    :type indent: int
    :return:
    :rtype:
    """
    check_constraint_types(constraint_types)
    _check_constrained_items(constrained_items)
    _check_constrained_items_scales(constrained_items)

    for constrained_item in constrained_items:
        for constraint_type in constraint_types:
            _constraint_switch(constraint_type,
                               leader_items,
                               constrained_item,
                               control_object,
                               default_leader_index=default_leader_index,
                               maintain_offset=maintain_offset,
                               ignore_namespaces=ignore_namespaces)
