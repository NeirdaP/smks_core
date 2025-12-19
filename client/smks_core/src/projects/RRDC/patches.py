from maya import cmds

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.core.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.core.nodes.transform_utils import (
    set_transform_rotate_order, set_rotate_orders_display)
from smks_core.src.pymel.core.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.core.nodes.builder_utils import (create_node,
                                                         multiply_double_attributes)
from smks_core.src.maya.core.nodes.dag.hierarchy import parent_dag_nodes
from smks_core.src.pymel.core.nodes.dag.shapes.utils import scale_shapes
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.attributes.enums import RotateOrder
from smks_core.src.smks_utils.maths import AXES, Vector3


@undoable
def patch_controllers():
    position_anim_name = 'position_anim'
    traj_anim_name = 'traj_anim'
    root_fly_name = 'root_FLY'

    min_v = 0.001

    _rename_controllers({'WORLD': position_anim_name,
                         'c_WALK': traj_anim_name})

    _set_rotate_orders({position_anim_name: RotateOrder.XZY,
                        traj_anim_name: RotateOrder.XZY})

    global_scale_null = _create_global_scale_null(traj_anim_name)
    parent_dag_nodes(root_fly_name, global_scale_null)

    scale_factor_attr = _add_scale_factor_attr(position_anim_name, min_v)
    global_scale_attr = _add_global_scale_attr(position_anim_name, min_v)
    _connect_scales(scale_factor_attr, global_scale_attr, global_scale_null)
    _scale_controllers_shapes([position_anim_name, traj_anim_name], 10)


def _rename_controllers(rename_dict: dict[str, str]):
    for old_name, new_name in rename_dict.items():
        assert cmds.objExists(old_name)
        cmds.rename(old_name, new_name)
        assert cmds.objExists(new_name)


def _set_rotate_orders(ro_table: dict[str, RotateOrder]):
    for controller_name, rotate_order in ro_table.items():
        set_transform_rotate_order(controller_name, rotate_order)
    set_rotate_orders_display(tuple(ro_table.keys()))


def _add_scale_factor_attr(position_anim_name, min_v) -> str:
    attr = add_model_attribute(position_anim_name, DoubleAttr('scale_factor',
                                                              min_v,
                                                              dv=10.0,
                                                              keyable=False,
                                                              channel_box=True,
                                                              lock=True))
    return f'{attr}'


def _add_global_scale_attr(position_anim_name, min_v) -> str:
    attr = add_model_attribute(position_anim_name, DoubleAttr('globalScale',
                                                              min_v,
                                                              dv=1.0,
                                                              keyable=True))
    return f'{attr}'

def _create_global_scale_null(traj_anim_name: str) -> str:
    global_scale_null_name = 'global_scale_null'
    global_scale_null = create_node(RigDagType.NULL, core_name='global_scale',
                                    extra_part='', parent=traj_anim_name)

    assert global_scale_null == global_scale_null_name, (
        f'Expected a global_scale_null named \'{global_scale_null_name}\', '
        f'got: {global_scale_null}.')
    return global_scale_null


def _connect_scales(scale_factor_attr: str,
                    global_scale_attr: str,
                    global_scale_null: str):
    output_attr, mdl_node = multiply_double_attributes(
            scale_factor_attr, global_scale_attr, extra_part='global_scale')
    for axis in AXES:
        cmds.connectAttr(output_attr, f'{global_scale_null}.s{axis}')


def _scale_controllers_shapes(controllers: list[str], factor: float):
    for controller in controllers:
        scale_shapes(controller, Vector3(factor, factor, factor))
