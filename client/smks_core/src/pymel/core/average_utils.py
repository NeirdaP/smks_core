from maya import cmds

# Core - Utils
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.average_utils import (
    AXES, average_base_jnt)

# Local Relative Imports
from .nodes.attributes.utils import (add_attr, add_separator,
                                     create_rotate_master_axis_switch,
                                     create_translate_master_axis_switch)


def create_system_grp(system):
    logger = LOGGER.getLogger("smks_core.rigging")
    logger.setLevel(LOGGER.INFO)

    system_grp_name = '_'.join((system.base_name, 'avg', 'system', 'grp'))
    system_grp = cmds.group(em=True, n=system_grp_name)

    add_separator(system_grp, 'rotation_settings')
    rotation_factor_attrs = add_attr(system_grp, attr_type='double3',
                                     ln='rotation_factor',
                                     dv=(0.5, 0.5, 0.5), children=AXES)
    rotation_factor_attr = rotation_factor_attrs[0]

    rot_axis_switch_attrs = create_rotate_master_axis_switch(system_grp,
                                                             system.main_item)
    master_axis_switch_attr, master_axis_switch_output_attr = (
        rot_axis_switch_attrs)

    add_attr(system_grp, attr_type='separator', ln='translation_settings')

    translate_axis_switch_attrs = create_translate_master_axis_switch(
        system_grp, system.main_item)
    translate_switch_attr, translate_output_attr = translate_axis_switch_attrs

    average_base_jnt(system, master_axis_switch_output_attr,
                     rotation_factor_attr)

    system.rot_master_axis_switch_attr = master_axis_switch_attr
    system.rot_master_axis_switch_output_attr = master_axis_switch_output_attr

    system.translate_master_axis_switch_attr = translate_switch_attr
    system.translate_master_axis_switch_output_attr = translate_output_attr

    logger.debug(f'system_grp: {system_grp}')
    return system_grp
