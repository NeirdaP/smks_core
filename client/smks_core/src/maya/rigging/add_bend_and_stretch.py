import pymel.core as pm
from maya import cmds
from pymel.api.plugins import Transform
from pymel.core import PyNode

from smks_core.src.logging.utils import get_
from smks_core.src.logging.constants import SPACE
from smks_core.src.logging.singletons import LOGGER
from smks_core.src.linguistics.naming_conventions.sides import SideName
from smks_core.src.maya.naming_conventions.constants import \
    DEFAULT_NAMING_CONVENTION

from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.builder import create_node
from smks_core.src.maya.nodes.create import create_controller
from smks_core.src.maya.nodes.dag.hierarchy import add_null
from smks_core.src.maya.nodes.dag.shapes.nurbs_curves.presets.enums import \
    ShapePreset
# from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
# from smks_core.src.maya.nodes.builder import create_node
from smks_core.src.maya.nodes.rigging.enums import RigDagType
# from smks_core.src.python.maths.constants import AXES
# from smks_core.src.python.maths.vectors.utils import get_axis_from_vector

from smks_core.src.maya.decorators import undoable

# from smks_core.src.maya import (
#     DEFAULT_NAMING_CONVENTION)
# from smks_core.src.maya.nodes.create import create_controller
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.joints.joints import get_main_axis
from smks_core.src.maya.nodes.xforms.pymel import get_distance_between_items
from smks_core.src.maya.rigging.volume_preservation import \
    add_volume_preservation
from smks_core.src.python.maths.constants import AXES
from smks_core.src.python.maths.vectors.utils import get_axis_from_vector


# from smks_core.src.maya import get_main_axis
# from smks_core.src.maya.nodes.xforms.pymel import get_distance_between_items

# from smks_core.src.maya import (
#     add_volume_preservation)
# from smks_core.src.maya.nodes.dag.hierarchy import add_null
# from smks_core.src.maya import \
#     ShapePreset


def _get_chain_length(chain_items, indent=0):
    length = 0
    for i, item in enumerate(chain_items):
        if i:
            translate = pm.xform(item, q=True, r=True, t=True)
            LOGGER.info(f'{SPACE * (indent + 1)}translate: {translate}')
            length += translate[0]
    LOGGER.info(f'{SPACE * indent}length: {length}')
    return length


def _add_splits(chain_items: list, splits: int, chain_length: float,
                core_name: str, side: str, main_axis_name: str,
                naming_convention=DEFAULT_NAMING_CONVENTION, indent=0):
    # Get max dist from chain length
    if len(chain_items) != 2:
        raise IndexError(f'Expected a chain_items list of 2 elements, '
                         f'got {len(chain_items)}')
    LOGGER.info(f'splits: {splits}')
    segment_length = float(chain_length) / float(splits)
    LOGGER.info(f'{SPACE * indent}segment_length: {segment_length}')
    chain_root = chain_items[0]
    chain_end = chain_items[-1]
    if not chain_root:
        raise RuntimeError(f'Expected a chain_root, got {chain_root}')
    if not chain_end:
        raise RuntimeError(f'Expected a chain_end, got {chain_end}')
    split_joints = [chain_root, ]
    for split in range(splits):
        split_name = naming_convention.get_name(
                core_name=core_name, item_type=RigDagType.SKIN_JOINT,
                side=side, extra_part=str(split + 1))
        split_joint = pm.duplicate(chain_root, po=True, n=split_name)[0]
        split_joint.setParent(split_joints[-1] if split else chain_root)

        attribute = pm.PyNode(f'{split_joint}.t{main_axis_name}')
        attribute.set(segment_length)
        split_joints.append(split_joint)
    chain_end.setParent(split_joints[-1])
    split_joints.append(chain_end)
    return split_joints


def _get_stretch_attr(
        squash_leader_attr: str,
        chain_length: float,
        core_name: str,
        side: SideName,
        naming_convention=DEFAULT_NAMING_CONVENTION) -> str:
    remap_value = create_node(MayaDgType.REMAP_VALUE,
                              core_name=core_name,
                              side=side,
                              extra_part='squash_and_stretch',
                              naming_convention=naming_convention)

    cmds.setAttr(f'{remap_value}.inputMin', -chain_length)
    cmds.setAttr(f'{remap_value}.inputMax', chain_length)
    cmds.setAttr(f'{remap_value}.outputMin', 0)
    cmds.setAttr(f'{remap_value}.outputMax', 2)  # this is a Max Scale Value

    cmds.connectAttr(squash_leader_attr, f'{remap_value}.inputValue')
    return f'{remap_value}.outValue'


def _get_mult_name(channel, core_name, side,
                   naming_convention=DEFAULT_NAMING_CONVENTION):
    particle = f'bend_{channel}'
    if channel == 'x':
        particle = 'twist'
    return naming_convention.get_name(core_name,
                                      MayaDgType.MULT_DOUBLE_LINEAR,
                                      side=side,
                                      extra_part=f'{particle}_ratio')


def _create_ratio_nodes(controller: Transform, null: Transform, core_name,
                        side, main_axis_name: str,
                        naming_convention=DEFAULT_NAMING_CONVENTION):
    ratio_nodes = {}
    args = (null, MayaAttributeType.DOUBLE)

    for channel in AXES:
        # name = _get_mult_name(channel, core_name, side, naming_convention)
        # node_type = MayaDgType.MULT_DOUBLE_LINEAR
        # ratio_mult = pm.createNode(node_type, name=name)
        ratio_mult = create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                 core_name=core_name,
                                 side=side,
                                 extra_part='ratio',
                                 naming_convention=naming_convention)

        controller_name = controller.name()
        if channel.lower() == main_axis_name.lower():
            twist_ratio_attr = add_attr(*args,
                                        ln=f'rotate_{channel}_to_twist_ratio',
                                        dv=1)
            twist = f'r{channel}'
            connections = (f'{controller_name}.{twist}', twist_ratio_attr)
            ratio_nodes[twist] = ratio_mult
        else:
            bend_ratio_attr = add_attr(*args,
                                       ln=f'translate_{channel}_to_rot_ratio',
                                       dv=1)
            trans = f't{channel}'
            connections = (f'{controller_name}.{trans}', bend_ratio_attr)
            ratio_nodes[trans] = ratio_mult
        for i, source in enumerate(connections):
            source_name = str(source)
            dest = f'{ratio_mult}.input{i + 1}'
            LOGGER.info(f'Connecting {source_name} --> {dest}...')
            cmds.connectAttr(source_name, dest)
    return ratio_nodes


def _create_controller(chain_length, chain_main_axis, core_name, side=None,
                       naming_convention=DEFAULT_NAMING_CONVENTION,):
    scale_value = chain_length ** 0.5
    LOGGER.info(f'{get_(1)}scale_value: {scale_value}')

    # controller_name = '{}_bend_and_stretch_anim'.format(base_name)
    # LOGGER.info(
    #     '{}controller_name: {}'.format(SPACE * indent, controller_name))

    # controller = create.preset_curve(
    #     shape_preset='Arrow4',
    #     # transform_type=DEFAULT_TRANSFORM_TYPE,
    #     shape_direction=chain_main_axis,
    #     scale=(scale_value,) * 3,
    #     name=controller_name)
    controller = create_controller(core_name=core_name,
                                   naming_convention=naming_convention,
                                   side=side, extra_part='bend_and_stretch',
                                   scale=(scale_value,) * 3,
                                   shape_direction=chain_main_axis,
                                   shape_preset=ShapePreset.ARROW4)
    return controller

def _get_leader_xform(axis: str, main_axis_name: str) -> str:
    """
    Args:
        axis:
        main_axis_name:

    Returns:
        r (rotation) if axis is the main_axis or t (translation).
    """
    if axis.lower() == main_axis_name.lower():
        return 'r'
    else:
        return 't'

def _get_follower_axis(axis, main_axis_name, i) -> str:
    if not axis.lower() == main_axis_name.lower():
        follower_axis = AXES[(i + 1) % 3]  # cycle through axes to
        if follower_axis.lower() == main_axis_name.lower():
            follower_axis = AXES[(i + 2) % 3]  # cycle again
        return follower_axis
    else:
        return axis


def _connect_chain_items(chain_items: list, chain_length: float,
                         main_axis_name: str,
                         controller: PyNode, null: PyNode, core_name: str,
                         side,
                         mass_compensation,
                         naming_convention=DEFAULT_NAMING_CONVENTION):
    # Squash Set Range
    squash_attr = f'{controller.nodeName()}.t{main_axis_name.lower()}'
    stretch_attr = _get_stretch_attr(squash_leader_attr=squash_attr,
                                     chain_length=chain_length,
                                     core_name=core_name, side=side,
                                     naming_convention=naming_convention)
    LOGGER.info(f'stretch_attr: {stretch_attr}')

    # Translate to Rotate Ratio Nodes
    ratio_nodes = _create_ratio_nodes(controller, null, core_name, side,
                                      main_axis_name, naming_convention)

    mass_comp_blend = None
    if mass_compensation:
        # base_name = naming_convention.get_name(core_name, side=side)
        mass_comp_output = add_volume_preservation(
            stretch_ratio_attr=stretch_attr,
            core_name=core_name,
            side=side,
            naming_convention=naming_convention
        )
        LOGGER.info(f'mass_comp_output: {mass_comp_output}')

        mass_comb_blend_attr = add_attr(controller, MayaAttributeType.DOUBLE,
                'mass_conservation', dv=1, min_value=0, max_value=1)
        # node_type = MayaDgType.BLEND_COLORS
        # name = naming_convention.get_name(core_name, side=side,
        #                                   item_type=node_type)
        # mass_comp_blend = pm.createNode(node_type, name=name)
        mass_comp_blend = create_node(MayaDgType.BLEND_COLORS,
                                      core_name=core_name,
                                      side=side,
                                      extra_part='volume_preservation',
                                      naming_convention=naming_convention)
        cmds.connectAttr(f'{mass_comb_blend_attr}',
                         f'{mass_comp_blend}.blender')
        cmds.connectAttr(mass_comp_output, f'{mass_comp_blend}.color1R')
        cmds.setAttr(f'{mass_comp_blend}.color2R', 1)

    for item in chain_items:
        LOGGER.info(f'{get_(1)}- {item}')
        item_short = item.split('|')[-1]
        LOGGER.info(f'{get_(2)}item_short: {item_short}')

        # Connect translates to rotate
        for i, axis in enumerate(AXES):
            leader_xform = _get_leader_xform(axis, main_axis_name)
            leader_channel = f'{leader_xform}{axis}'

            follower_axis = _get_follower_axis(axis, main_axis_name, i)
            follower_channel = f'r{follower_axis}'

            sign = 1  # TODO - might have to change to -1 in some cases

            LOGGER.info(f'Getting ratio_mult from leader_channel: {leader_channel}')
            ratio_mult = ratio_nodes.get(leader_channel)
            LOGGER.info(f'ratio_mult: {ratio_mult}')
            leader_attr = f'{ratio_mult}.output'

            if sign < 0:
                # Reverse leader_attr value if necessary
                core_name = f'{item_short}_{follower_channel}'
                # mult_name = naming_convention.get_name(
                #         core_name, MayaDgType.MULTIPLY_DIVIDE,
                #         side=side, extra_part='reverse')
                # LOGGER.info(f'mult_name: {mult_name}')
                # reverse_mult = pm.createNode(
                #         MayaDgType.MULT_DOUBLE_LINEAR, name=mult_name)
                reverse_mult = create_node(MayaDgType.MULT_DOUBLE_LINEAR,
                                           core_name=core_name,
                                           side=side,
                                           extra_part='reverse',
                                           naming_convention=naming_convention)
                LOGGER.info(f'{get_(1)}reverse_mult: {reverse_mult}')
                # leader_attr.connect(reverse_mult.input1)
                cmds.connectAttr(leader_attr, f'{reverse_mult}.input1')
                cmds.setAttr(f'{reverse_mult}.input2', sign)
                leader_attr = f'{reverse_mult}.output'

            cmds.connectAttr(leader_attr, f'{item.name()}.{follower_channel}')

        # Connections
        stretch_destination = f'{item.name()}.s{main_axis_name.lower()}'
        LOGGER.info(f'Connecting {stretch_attr} --> {stretch_destination}...')
        cmds.connectAttr(stretch_attr, stretch_destination)
        if mass_comp_blend:
            for axis_name in AXES:
                if main_axis_name.lower() != axis_name.lower():
                    cmds.connectAttr(f'{mass_comp_blend}.output.outputR',
                                     f'{item}.s{axis_name.lower()}')


@undoable
def add_bend_and_stretch(chain_items, splits=5, base_name='', create_proxy=True,
                         mass_compensation=True,
                         naming_convention=DEFAULT_NAMING_CONVENTION):

    # Checks
    if not chain_items:
        raise RuntimeError('Please provide a joint chain')
    if splits and len(chain_items) != 2:
        raise RuntimeError(
            'splits argument can only be used when providing a base/tip joint '
            'chain. Only 2 joints are allowed.')
    if splits < 0:
        raise RuntimeError(
            'split must be a strictly positive integer (1, 2, 3, ...')

    # Get Base Name
    if not base_name:
        # base_name = chain_items[0].split('|')[-1]
        base_name = chain_items[0].nodeName()
    LOGGER.info('base_name: {}'.format(base_name))

    # Get Chain Length
    LOGGER.info('Getting Chain Length...')
    # chain_length = _get_chain_length(chain_items, indent=2)
    base_jnt, tip_jnt = chain_items
    chain_length = get_distance_between_items(base_jnt, tip_jnt)
    LOGGER.info('{}chain_length: {}\n'.format(SPACE, chain_length))

    # Get Chain Main Axis
    LOGGER.info('Getting Chain Primary Axis...')
    chain_main_axis = get_main_axis(*chain_items)
    LOGGER.info(f'{get_(1)}chain_main_axis: {chain_main_axis}\n')
    main_axis_name = get_axis_from_vector(chain_main_axis)
    LOGGER.info(f'{get_(1)}main_axis_name: {main_axis_name}\n')

    core_name = naming_convention.get_core_name(base_name)
    side = naming_convention.get_side_from_name(base_name)

    # Perform splits if required
    if splits:
        LOGGER.info(f'Splitting chain into {splits} splits...')
        chain_items = _add_splits(chain_items, splits, chain_length, core_name,
                                  side, main_axis_name,
                                  naming_convention=naming_convention,
                                  indent=2)
        LOGGER.info(f'chain_items: {chain_items}\n')

    # Create controller
    LOGGER.info('Creating controller...')
    controller = _create_controller(chain_length, chain_main_axis,
                                    core_name=core_name, side=side)
    LOGGER.info(f'{get_(1)}controller: {controller}\n')

    # Create null
    LOGGER.info("Creating controller's null...")
    null = add_null(controller)
    matrix = pm.xform(chain_items[-1], q=True, ws=True, matrix=True)
    pm.xform(null, ws=True, matrix=matrix)

    # Connect chain items
    LOGGER.info('Connecting chain_items...')
    _connect_chain_items(chain_items, chain_length, main_axis_name,
                         controller, null, core_name, side, mass_compensation,
                         naming_convention)

    # if create_proxy:
    #     LOGGER.info('Creating Skin Proxy...')
    #
    #     skin_proxy_builder = SkinProxyBuilder(chain_items[0])
    #     skin_proxy_builder.pre_inter = 0
    #     skin_proxy_builder.post_inter = 0
    #     skin_proxy_builder.name = base_name
    #     chain_items[0].aim_vector.set(chain_main_axis)
    #     skin_proxy_builder.build()
    pm.select(controller, r=True)
