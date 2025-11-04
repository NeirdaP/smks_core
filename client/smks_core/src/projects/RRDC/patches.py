from maya import cmds

from smks_core.src.maya.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.nodes.attributes.utils import add_model_attribute
from smks_core.src.maya.nodes.builder import create_node
from smks_core.src.maya.nodes.dag.hierarchy import parent_dag_nodes
from smks_core.src.maya.nodes.dag.shapes.utils import scale_shapes
from smks_core.src.maya.nodes.rigging.enums import RigDagType
from smks_core.src.maya.nodes.utils import multiply_double_attributes
from smks_core.src.smks_utils.maths import AXES, Vector3


def patch_controllers():
    world_controller_name = 'WORLD'
    walk_controller_name = 'c_WALK'
    root_fly_name = 'root_FLY'

    min_v = 0.001

    scale_factor_attr = add_model_attribute(world_controller_name,
                                            DoubleAttr('scale_factor',
                                                       min_v,
                                                       dv=10.0,
                                                       keyable=False,
                                                       channel_box=True,
                                                       lock=True))
    global_scale_attr = add_model_attribute(world_controller_name,
                                            DoubleAttr('globalScale',
                                                       min_v, dv=1.0,
                                                       keyable=True))

    output_attr, mdl_node = multiply_double_attributes(
            f'{scale_factor_attr}', f'{global_scale_attr}',
            extra_part='global_scale')

    global_scale_null = create_node(RigDagType.NULL,
                                    core_name='global_scale',
                                    extra_part='',
                                    parent=walk_controller_name)

    assert global_scale_null == 'global_scale_null', (
        f'Expected a global_scale_null named \'global_scale_null\', '
        f'got: {global_scale_null}')

    print(f'{global_scale_null=}')
    print(f'{root_fly_name=}')
    # cmds.parent(root_fly_name, global_scale_null)
    parent_dag_nodes(root_fly_name, global_scale_null)
    for axis in AXES:
        cmds.connectAttr(output_attr, f'{global_scale_null}.s{axis}')

    for controller in [world_controller_name, walk_controller_name]:
        scale_shapes(controller, Vector3(10, 10, 10))
