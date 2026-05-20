# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds

from smks_core.src.maya.core.nodes.dag.shapes.nurbs_curves.presets import \
    ShapePreset
# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.pymel.core.nodes.dag.dag_node_utils import (dag_node,
                                                               create_shape)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform


def test_create_shape_dry_does_not_create_nodes(maya_test_scene):
    maya_default_nodes = cmds.ls()
    create_shape(MayaShapeType.NURBS_CURVE,
                 'fake_transform',
                 dry=True)
    scene_nodes = cmds.ls()
    unexpected_nodes = [_ for _ in scene_nodes if _ not in maya_default_nodes]
    assert not unexpected_nodes, ('Expected create_shape() function not to '
                                  'create any node in dry mode.')


def test_dag_node_dry_does_not_create_nodes(maya_test_scene):
    maya_default_nodes = cmds.ls()
    dag_node(name='test_transform',
             transform_type=MayaXform.TRANSFORM,
             dry=True)
    scene_nodes = cmds.ls()
    unexpected_nodes = [_ for _ in scene_nodes if _ not in maya_default_nodes]
    assert not unexpected_nodes, ('Expected create_shape() function not to '
                                  'create any node in dry mode.')


def test_dag_node_with_rig_dag_type_dry_does_not_create_nodes(maya_test_scene):
    maya_default_nodes = cmds.ls()
    dag_node(name='test_transform',
             rig_dag_type=RigDagType.GUIDE,
             shape_preset=ShapePreset.SPHERE,
             dry=True)
    scene_nodes = cmds.ls()
    unexpected_nodes = [_ for _ in scene_nodes if _ not in maya_default_nodes]
    assert not unexpected_nodes, ('Expected create_shape() function not to '
                                  'create any node in dry mode.')