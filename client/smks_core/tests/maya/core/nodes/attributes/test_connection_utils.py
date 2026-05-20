from maya import cmds

from smks_core.src.maya.core.nodes.attributes.connection_utils import (
    connect_attr)
from smks_core.src.pymel.core.nodes.attributes.utils import connect_attributes


def test_connect_attributes(maya_test_scene):
    """test maya pymel connect attribute function"""
    source_attr = "persp.translateX"
    destination_attr = "persp.translateY"
    connect_attributes(source_attr, destination_attr)
    incoming_connections = cmds.listConnections(destination_attr, s=True, p=True)
    assert source_attr in incoming_connections


def test_connect_attr(maya_test_scene):
    """test maya api 2.0 connect attribute function"""
    source_attr = "persp.translateX"
    destination_attr = "persp.translateY"
    connect_attr(source_attr, destination_attr)
    incoming_connections = cmds.listConnections(destination_attr, s=True, p=True)
    assert source_attr in incoming_connections
