"""Module regrouping tools to create constraint_switches."""
import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, SPACE, Indent
import pymel.core as pm
from smks_core.utils.maya import attributes, constraint, decorators
from smks_core.utils.maya.constraint import check_constraint_types
from smks_core.utils.maya.xforms import PM_TRANSFORM_TYPES
from smks_core.utils.python.math_tools import compare_list_signs
from smks_core.utils.python.math_tools import compare_list_values
from smks_core.rigging.exceptions import MatrixSpaceError


LINE = '-' * 80
WORLD_PARENT_GRP_NAME = 'world_parent_grp'
WORLD_PARENT = 'World'


def get_nice_names_from_exceptions(leader_items, exceptions):
    """
    Return nice names for each leader item from a given list of exceptions.
    """
    nice_names = []
    for leader_item in leader_items:
        LOGGER.debug('{}- {}'.format(SPACE, leader_item))
        name_parts = leader_item.split('_')
        for exception in exceptions:
            while exception in name_parts:
                LOGGER.debug(
                    '{}Removing exception {}...'.format(SPACE * 2, exception))
                name_parts.remove(exception)
        nice_name = ' '.join(name_parts)
        nice_names.append(nice_name)

    for leader_item, nice_name in zip(leader_items, nice_names):
        LOGGER.debug('{}- leader_item: {}'.format(SPACE, leader_item))
        LOGGER.debug('{}nice_name: {}'.format(SPACE * 2, nice_name))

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


def _check_leader_items(leader_items, indent=0):
    """
    Check if every given leader_item exists
    :param leader_items:
    :type leader_items:
    :param indent:
    :type indent:
    :raise RuntimeError: if any leader_item does not exist
    :rtype:
    """
    ind = Indent(indent)
    LOGGER.debug('{}Checking leader_items...'.format(ind.nt(2)))

    unrecognized_leader_items = []

    LOGGER.debug('{}leader_items:'.format(ind.nt(3)))
    for i, leader_item in enumerate(leader_items):
        LOGGER.debug('{}- {}'.format(ind.nt(4), leader_item))

        if leader_item == 'World':
            LOGGER.debug(
                "{}leader_item is 'World', looking for an existing "
                "world_parent_grp named '{}'".format(
                    ind.nt(5), WORLD_PARENT_GRP_NAME))
            if not pm.objExists(WORLD_PARENT_GRP_NAME):
                LOGGER.debug(
                    "{}No world_parent_grp named '{}' could be found. "
                    "Creating one".format(ind.nt(6), WORLD_PARENT_GRP_NAME))
                leader_items[i] = pm.createNode(
                    'transform', name=WORLD_PARENT_GRP_NAME)
                if pm.objExists('system_grp'):
                    pm.parent(WORLD_PARENT_GRP_NAME, 'system_grp')
                LOGGER.debug("{}leader_items[{}]: '{}'".format(
                    ind.nt(7), i, leader_items[i]))
            else:
                leader_items[i] = pm.PyNode(WORLD_PARENT_GRP_NAME)
        else:
            if not pm.objExists(leader_item):
                LOGGER.debug(
                    "{}leader_item {} doesn't exist".format(
                        SPACE * 2, leader_item))
                unrecognized_leader_items.append(leader_item)
    LOGGER.debug('{}leader_items checked.'.format(ind.nt(2)))
    # ---------------------------------------------------------------------

    # ask user if parent must be created under the world or ignored when
    # parent could not be found
    force_creation = 0
    if unrecognized_leader_items:
        LOGGER.debug('{}unrecognized_leader_items:'.format(ind.nt(2)))
        for item in unrecognized_leader_items:
            LOGGER.debug('{}- {}'.format(SPACE, item))
        LOGGER.error(
            '{} leader items could not be found. Do you want to ignore '
            'them or to force the creation of a leader_null under the '
            'world for them anyway?'.format(
                len(unrecognized_leader_items)))
        # Choices: Ignore / Force Creation
        if force_creation:
            raise RuntimeError('forcing creation...Not Implemented Yet.')
        else:
            raise RuntimeError(
                'Constraint_switch aborted because of missing leader_items.')


def _get_leader_short_name(leader_item):
    if leader_item == 'World':
        return leader_item.lower()
    else:
        return leader_item.shortName()


def _check_xforms(constrained_item, leader_null, indent=0):
    ind = Indent(indent)
    LOGGER.debug('{}constrained_item: {}'.format(ind.nt(), constrained_item))
    LOGGER.debug('{}leader_null: {}'.format(ind.nt(), leader_null))

    for channel in ('t', 'ro', 's'):
        kwargs = {'q': True, 'ws': True, channel: True}
        constrained_item_xforms = pm.xform(constrained_item, **kwargs)
        leader_null_xforms = pm.xform(leader_null, **kwargs)
        LOGGER.debug('{}constrained_item ({}): {}'.format(
            ind.nt(), channel, constrained_item_xforms))
        LOGGER.debug('{}leader_null ({}): {}'.format(
            ind.nt(), channel, leader_null_xforms))

        pre_message = ('{}{}'.format(ind.nt(), channel))
        message = (
            'mismatch between constrained_item \'{}\' and leader_null \'{}\''
            .format(constrained_item, leader_null)
        )
        if False in compare_list_values(
                constrained_item_xforms, leader_null_xforms):
            raise MatrixSpaceError('{} value {}'.format(pre_message, message))
        # if False in compare_list_signs(
        #         constrained_item_xforms, leader_null_xforms):
        #     raise ValueError('{} sign {}'.format(pre_message, message))


def _create_leader_duplicate(constrained_item, leader_item, indent=0):
    ind = Indent(indent)
    constrained_item_matrix = pm.xform(constrained_item, q=True, ws=True,
                                       matrix=True)
    leader_null_name = '_'.join(
        [
            constrained_item.shortName(),
            _get_leader_short_name(leader_item),
            'parent'
        ]
    )
    LOGGER.debug('{}leader_null_name: {}'.format(ind.nt(), leader_null_name))
    # leader_null = pm.createNode('transform', parent=leader_item,
    #                             n=leader_null_name)
    # constrained_item_matrix = pm.xform(
    #     constrained_item, matrix=True, q=True, ws=True)
    # pm.xform(leader_null, ws=True, matrix=constrained_item_matrix)
    leader_null = pm.duplicate(constrained_item, po=True, n=leader_null_name)[0]
    LOGGER.debug('{}leader_null: {}'.format(ind.nt(), leader_null))
    constrained_item_parent = constrained_item.getParent()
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
    LOGGER.debug('Comparing:')
    LOGGER.debug('{}leader_item: {} ({}))'.format(SPACE, leader_item,
                                                 leader_item_scale))
    LOGGER.debug('{}constrained_item: {} ({}))'.format(SPACE, constrained_item,
                                                      constrained_item_scale))
    couple = (leader_item_scale, constrained_item_scale)
    signs = compare_list_signs(*couple)
    LOGGER.debug('signs: {}'.format(signs))
    if False in signs:
        LOGGER.warning('Scales {}, {} have different signs'.format(*couple))
    values = compare_list_values(*couple)
    LOGGER.debug('values: {}'.format(values))
    if False in values:
        LOGGER.warning('Scales {}, {} have different values'.format(*couple))

    if False in signs or False in values:
        return False


def _get_valid_leader_item(
        leader_item,
        constrained_item,
        maintain_offset,
        indent=0):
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
    ind = Indent(0)
    LOGGER.debug('{}Getting valid_leader_item from {}...'.format(
        ind.nt(), leader_item))

    if leader_item != 'World':
        if not _consistent_scales(leader_item, constrained_item):
            return _create_leader_duplicate(constrained_item, leader_item)
        else:
            if maintain_offset:
                return _create_leader_duplicate(constrained_item, leader_item)
            else:
                return leader_item

    raise RuntimeError(
        'Unable to return any valid_leader_item from {}.'.format(leader_item))


def _get_valid_leader_items(leader_items, constrained_item,
                            maintain_offset=True, indent=0):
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
    ind = Indent(indent)
    LOGGER.debug('{}leader_items: {}'.format(ind.nt(1), leader_items))
    LOGGER.debug('{}constrained_item: {}'.format(ind.nt(1), constrained_item))
    LOGGER.debug('{}maintain_offset: {}'.format(ind.nt(1), maintain_offset))
    LOGGER.debug('{}indent: {}'.format(ind.nt(1), indent))

    valid_leader_items = []
    for leader_item in leader_items:
        valid_leader_items.append(_get_valid_leader_item(
            leader_item, constrained_item, maintain_offset))
    return valid_leader_items


def _create_constraint(
        constraint_type,
        leader_items,
        constrained_item,
        control_object,
        default_leader_index=0,
        enum_labels=(),
        indent=0
):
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
    LOGGER.debug('Creating Constraints...')
    # nice_constrained_items = get_nice_names(constrained_items)

    LOGGER.debug('{}constraint_type: {}'.format(ind.nt(1), constraint_type))
    LOGGER.debug('{}leader_items: {}'.format(ind.nt(1), leader_items))
    LOGGER.debug('{}constrained_item: {}'.format(ind.nt(1), constrained_item))
    LOGGER.debug('{}control_object: {}'.format(ind.nt(1), control_object))
    LOGGER.debug('{}default_leader_index: {}'.format(
        ind.nt(1), default_leader_index))
    LOGGER.debug('{}indent: {}'.format(ind.nt(1), indent))

    if enum_labels:
        leader_length = len(leader_items)
        labels_length = len(enum_labels)
        if labels_length != leader_length:
            raise IndexError(f'Expected an enum label list of the same size as '
                             f'leader_items ({leader_length}), got: '
                             f'{labels_length}.')

    # constrained_item_short = constrained_item.split('|')[-1]
    # LOGGER.debug(
    #     '{}constrained_item_short: {}'.format(
    #         SPACE * 2, constrained_item_short))

    # Create control attr on control object
    smks_core.utils.maya.attributes.add.add_attr(control_object, attr_type='separator',
                                                 ln=f'{constraint_type}_switch')
    if not enum_labels:
        enum_labels = get_nice_names(leader_items)
    else:
        enum_labels = get_nice_names(enum_labels)
    LOGGER.debug('enum_labels:')
    for name in enum_labels:
        LOGGER.debug(f'{ind.nt(1)}- {name}')
    en = ':'.join(enum_labels)
    control_attr = smks_core.utils.maya.attributes.add.add_attr(
        control_object, 'enum', f'{constraint_type}_leader', en=en,
        dv=default_leader_index)
    LOGGER.debug(f'default_leader_index: {default_leader_index}')
    LOGGER.debug(f'len(enum_labels): {len(enum_labels)}')
    LOGGER.debug(f'control_attr.get(): {control_attr.get()}')
    # pm.setAttr(control_attr, default_leader_index)
    # control_attr.set(default_leader_index)

    new_constraint = constraint.create_constraint(
        leader_items, constrained_item, constraint_type,
        maintainOffset=False)
    LOGGER.debug(f"Added constraint: {new_constraint}")

    weights_aliases = constraint.get_weight_alias_list(
        new_constraint)
    LOGGER.debug(f"weights_aliases: {weights_aliases}")

    for i, weight_alias in enumerate(weights_aliases):
        # Create network --------------------------------------
        cnd_node = pm.createNode(
            'condition',
            name='_'.join((
                constrained_item.shortName(),
                constraint_type,
                leader_items[i].shortName(),
                'switch',
                'cnd')))

        # Set Network nodes values ----------------------------
        cnd_node.firstTerm.set(i)
        cnd_node.colorIfTrueR.set(1)
        cnd_node.colorIfFalseR.set(0)

        # Connect Network input and output --------------------
        pm.connectAttr(control_attr, cnd_node.secondTerm)
        pm.connectAttr(cnd_node.outColorR, weight_alias)

    LOGGER.debug('Constraints Added.\n{}'.format('-' * 80))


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


@decorators.undoable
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
            _constraint_switch(
                constraint_type,
                leader_items,
                constrained_item,
                control_object,
                default_leader_index=default_leader_index,
                maintain_offset=maintain_offset,
                ignore_namespaces=ignore_namespaces
            )
