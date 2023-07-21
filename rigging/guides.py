import smks_core.utils.maya.attributes.add
from smks_core.logging import LOGGER, SPACE
import pymel.core as pm
from smks_core.utils.maya import attributes, constraint, decorators, display
from smks_core.utils.maya.xforms import get_chain_length
from smks_core.utils.maya import TRANSFORM_TYPES
from smks_core.utils.maya.shaders import assign_lambert
from . import create
from .create.shape import create_shape


def create_guide(name, increment, segments, size=1.0):
    scale = [size, ] * 3
    guide = create.guide(
        scale=scale
    )
    shader = assign_lambert(guide, 'root_guide_lambert')
    LOGGER.info('shader: {}'.format(shader))

    locator_shape = create_shape('locator', transform=guide, scale=scale)
    LOGGER.info('locator_shape: {}'.format(locator_shape))

    return guide


def get_aim_null(
        root_guide, tip_guide, guide_up,
        aim_axis=(1, 0, 0), up_axis=(0, 1, 0)):
    """
    Return a null that is positioned on the root_guide and aims at the tip
    guide according to aim and up axes.
    """
    aim_null_name = root_guide.replace('_guide', '_aim_null')
    aim_null = pm.createNode('transform', n=aim_null_name)
    pm.aimConstraint(
        tip_guide, aim_null, w=1, aimVector=aim_axis,
        upVector=up_axis, worldUpType='object',
        worldUpObject=guide_up, mo=False)
    # matrix = pm.xform(root_guide, q=True, ws=True, matrix=True)
    # pm.xform(aim_null, ws=True, matrix=matrix)
    pm.parent(aim_null, root_guide, r=True)
    return aim_null


def set_inbetween(aim_null, guide, i, items, guides, smart_offset=False):
    """Turn given guide into an in-between guide."""
    length = get_chain_length(items)
    root_guide = guides[items[0]]
    tip_guide = guides[items[-1]]
    segments_amount = len(items) - 1
    display.set_color(guide, 'light blue')
    pt_const = pm.pointConstraint(root_guide, tip_guide, guide, mo=False)[0]
    LOGGER.info('{}pt_const: {}'.format(SPACE * 3, pt_const))

    guide = pm.parent(guide, aim_null)[0]

    # Rig Slide
    if smart_offset:
        # Try to find to best offset to fit item's original position
        root_dist = get_chain_length(items[:i + 1])
        LOGGER.info('{}root_dist: {}'.format(SPACE * 4, root_dist))

        tip_dist = get_chain_length(items[i:])
        LOGGER.info('{}tip_dist: {}'.format(SPACE * 4, tip_dist))

        if (root_dist + tip_dist) > length:
            raise RuntimeError(
                'segment distances sum is longer than total length')
        root_ratio = root_dist / length
        # tip_ratio = tip_dist / length
    else:
        # default even offset
        root_ratio = i * (1.0 / segments_amount)
        # tip_ratio = (segments_amount - i) * (1.0 / segments_amount)

    slide_attr = smks_core.utils.maya.attributes.add.add_attr(
        guide,
        attr_type='double', ln='slide', min_value=0,
        max_value=10, dv=root_ratio * 10)

    slide_pma = pm.createNode(
        'plusMinusAverage', n='{}_slide_pma'.format(guide))
    pm.setAttr('{}.operation'.format(slide_pma), 2)
    pm.setAttr('{}.input1D[0]'.format(slide_pma), 10)
    pm.connectAttr(slide_attr, '{}.input1D[1]'.format(slide_pma))
    slide_out_attr = '{}.output1D'.format(slide_pma)

    weight_aliases = pm.pointConstraint(pt_const, q=True, wal=True)
    LOGGER.info('{}weight_aliases:'.format(SPACE * 4))
    for alias, attr in zip(weight_aliases, [slide_out_attr, slide_attr]):
        LOGGER.info('{}- {}: {}'.format(SPACE * 5, alias, attr))
        pm.connectAttr(attr, '{}.{}'.format(pt_const, alias))

    # Rig Offsets
    # pm.connectAttr(slide_out_attr, '{}.tx'.format(guide))

    for attr_name, axis in (['offset', 'Y'], ['break_offset', 'Z']):
        offset_attr = smks_core.utils.maya.attributes.add.add_attr(
            guide, attr_type='double', ln=attr_name)
        attr = '{}.offset{}'.format(pt_const, axis)
        pm.connectAttr(offset_attr, attr)
        pm.setAttr(attr, lock=True)


def _place_and_constrain_split_guides(self):
    """
    Create slide, bend and break attributes for each split guide and
    place them with pointConstraint, and orient them with aimConstraint.
    (DEPRECATED)
    """
    raise DeprecationWarning('This function should not be used.')
    guide_kwargs = dict(self.guide_kwargs)
    for i, split in enumerate(splits):
        split_number = i + 2
        slide_attribute = add_attr(split, 'double', 'slide')
        bend_attribute = add_attr(split, 'double', 'bend')
        break_attribute = add_attr(split, 'double', 'break')
        constrained_null = self._create_node(
            RigElements.NULL,
            extra_part='{}_constrained'.format(split_number))
        offset_null = self._create_node(
            RigElements.NULL, extra_part='{}_offset'.format(split_number))
        pm.parent(offset_null, constrained_null)

        LOGGER.info('Applying constraint from {} & {} on {}'.format(
            base_guide, tip_guide, constrained_null))
        constraint = pm.pointConstraint(
            base_guide, tip_guide, constrained_null)
        pm.connectAttr(bend_attribute, offset_null.tz)
        pm.connectAttr(break_attribute, offset_null.ty)
        pm.parentConstraint(offset_null, split)
        slide_offset_adl = self._create_node(
            'addDoubleLinear', extra_part='{}_slide_offset'.format(
                split_number))
        slide_normalize_mdl = self._create_node(
            'multDoubleLinear', extra_part='{}_slide_normalize'.format(
                split_number))
        slide_reverse = self._create_node(
            'reverse', extra_part='{}_slide_reverse'.format(split_number))
        constraint_weights = get_weight_alias_list(constraint)
        LOGGER.info('constraint_weights: {}'.format(constraint_weights))
        if len(constraint_weights) != 2:
            raise RuntimeError('Expected a 2 weights constraint, '
                               'got {}'.format(len(constraint_weights)))

        # offset value by 10
        pm.connectAttr(slide_attribute, slide_offset_adl.input1)
        slide_offset_adl.input2.set(10)

        # multiply value for normalization
        pm.connectAttr(slide_offset_adl.output, slide_normalize_mdl.input1)
        slide_normalize_mdl.input2.set(0.05)
        pm.connectAttr(slide_normalize_mdl.output, slide_reverse.inputX)

        # connect into constraint weights
        pm.connectAttr(slide_reverse.outputX, constraint_weights[0])
        pm.connectAttr(slide_normalize_mdl.output, constraint_weights[1])


# @decorators.undoable
def guide_items(
        items,
        aim_axis=(1, 0, 0), up_axis=(0, 1, 0), radius=1.0,
        aim_target=None, smart_offset=False):
    """Create guides for given items."""

    LOGGER.info('aim_axis: {}'.format(aim_axis))
    LOGGER.info('up_axis: {}'.format(up_axis))
    if not items:
        raise RuntimeError('no jnts to guide provided.')

    if len(items) == 1:
        length = radius = 10
    else:
        length = get_chain_length(items)
    LOGGER.info('length: {}'.format(length))

    nulls = {}
    guides = {}
    guide_ups = {}
    for i, item in enumerate(items):
        radius_attr = '{}.radius'.format(item)
        if pm.objExists(radius_attr):
            radius = pm.getAttr(radius_attr) * .5
        null = pm.createNode('transform', n='{}_guide_null'.format(item))
        guide, guide_sphere_node = pm.sphere(
            r=radius, n='{}_guide'.format(item))
        guide = pm.parent(guide, null)[0]
        display.set_color(guide, 'green')
        if i == 0:
            guide_up, guide_up_sphere_node = pm.sphere(
                r=radius * 0.25, n='{}_guide_up'.format(item))
            guide_up = pm.parent(guide_up, guide)[0]
            display.set_color(guide_up, 'orange')
            up_offset = [_ * length for _ in up_axis]
            pm.setAttr('{}.t'.format(guide_up), *up_offset)
            # Share the same up for entire limbs
            for sub_item in items:
                guide_ups[sub_item] = guide_up
        # if nulls:
        #     null = pm.parent(null, nulls[-1])[0]

        matrix = pm.xform(item, q=True, ws=True, matrix=True)
        pm.xform(null, ws=True, matrix=matrix)
        pm.pointConstraint(guide, item, mo=False)[0]
        nulls[item] = null
        guides[item] = guide

    # Parent Guides
    LOGGER.info('Parenting guides...')
    for item in items:
        LOGGER.info('{}- {}'.format(SPACE, item))
        relatives = pm.listRelatives(item, p=True)
        parent = relatives[0] if relatives else None
        LOGGER.info('{}parent: {}'.format(SPACE * 2, parent))
        relatives = pm.listRelatives(item, c=True, type='transform')
        LOGGER.info('{}relatives: {}'.format(SPACE * 2, relatives))
        if relatives:
            children = [
                _ for _ in relatives
                if pm.objectType(_) in TRANSFORM_TYPES]
            LOGGER.info('{}children: {}'.format(SPACE * 2, children))
        if parent in items:
            guide_parent = pm.parent(nulls.get(item), nulls.get(parent))
            LOGGER.info('{}guide_parent: {}'.format(
                SPACE * 2, guide_parent))
        if children:
            if aim_target in children:
                raise RuntimeError(
                    'Please specify an aim_target that is not a direct'
                    ' to of item.')
            if len(children) == 1:
                child = children[0]
                child_guide = guides.get(child)
                if child_guide:
                    item_aim_target = child_guide
                else:
                    if aim_target:
                        item_aim_target = aim_target
                    else:
                        raise RuntimeError(
                            'Need either a single child or an aim target'
                            ' to perform aimConstraint and guide item {} '
                            'appropriately'.format(item))
                LOGGER.info('Getting guide up for {}'.format(child))
                guide_up = guide_ups.get(item)
                LOGGER.info('{}guide_up: {}'.format(SPACE, guide_up))
                pm.aimConstraint(
                    item_aim_target, item, w=1, aimVector=aim_axis,
                    upVector=up_axis, worldUpType='object',
                    worldUpObject=guide_up, mo=False)
            else:
                raise RuntimeError(
                    'More than one child has been found. Please specify an'
                    'aim_target')
        else:
            if aim_target:
                pm.aimConstraint(
                    aim_target, item, w=1, aimVector=aim_axis,
                    upVector=up_axis, worldUpType='object',
                    worldUpObject=guide_up, mo=False)

    # Constrain items
    LOGGER.info('Constraining items...')
    root_guide = guides[items[0]]
    tip_guide = guides[items[-1]]
    aim_null = None
    for i, item in enumerate(items):
        LOGGER.info('{}- {}'.format(SPACE, item))
        guide = guides.get(item)
        LOGGER.info('{}guide: {}'.format(SPACE * 2, guide))
        if guide not in (root_guide, tip_guide):
            if not aim_null:
                aim_null = get_aim_null(
                    root_guide, tip_guide, guide_up,
                    aim_axis=aim_axis, up_axis=up_axis)
            # set guide as an in between guide
            set_inbetween(
                aim_null, guide, i, items, guides,
                smart_offset=smart_offset)

    LOGGER.info('guides: {}'.format(guides))
    LOGGER.info('guide_ups: {}'.format(guide_ups))
    result = [guides, guide_ups]
    LOGGER.info('result: {}'.format(result))
    return result


@decorators.undoable
def guide_item(item, aim_target, aim_axis=(1, 0, 0), up_axis=(0, 1, 0)):
    guide_items(
        [item], aim_target=aim_target, aim_axis=aim_axis, up_axis=up_axis)


@decorators.undoable
def unguide_items(items):
    # Release items from guide constraints and reset their rotations
    for item in items:
        constraint.remove_constraints(item)

    for item in items:
        pm.makeIdentity(item, apply=True, t=False, r=True, s=False)
