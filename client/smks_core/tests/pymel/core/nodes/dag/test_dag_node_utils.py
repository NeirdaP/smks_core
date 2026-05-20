# ─────────────────────────────────────────────────────────────
# Standard library
import pytest

# ─────────────────────────────────────────────────────────────
# Maya / DCC
from maya import cmds
import pymel.core as pm

# ─────────────────────────────────────────────────────────────
# Project (Core)
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.pymel.core.nodes.dag import dag_node

# ─────────────────────────────────────────────────────────────
# Test fixtures
from smks_core.tests.conftest import maya_test_scene



@pytest.mark.parametrize("transform_type", list(MayaXform))
def test_dag_node_creates_expected_name(maya_test_scene, transform_type):
    expected_name = "test_name"
    new_dag_node = dag_node(expected_name, transform_type=transform_type)
    assert new_dag_node.transform == expected_name


@pytest.mark.parametrize("transform_type", list(MayaXform))
def test_dag_node_creates_expected_type(maya_test_scene, transform_type: MayaXform):
    new_dag_node = dag_node("test_name", transform_type=transform_type)
    assert pm.objectType(new_dag_node.transform) == transform_type.value


@pytest.mark.parametrize("transform_type", list(MayaXform))
def test_dag_node_creates_expected_name_in_dry_mode(maya_test_scene,
                                                    transform_type):
    expected_name = "test_name"
    new_dag_node = dag_node(expected_name, transform_type=transform_type,
                            dry=True)

    assert new_dag_node.transform == expected_name


@pytest.mark.parametrize("transform_type", list(MayaXform))
def test_dag_node_does_not_create_nodes_in_dry_mode(maya_test_scene,
                                                    transform_type):
    expected_name = "test_name"
    new_dag_node = dag_node(expected_name, transform_type=transform_type,
                            dry=True)
    assert not cmds.ls(new_dag_node.transform)