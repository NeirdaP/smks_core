import maya.api.OpenMaya as om


def is_tagged_as_controller(node_name: str):
    # Get the MObject for the node
    selection_list = om.MSelectionList()
    selection_list.add(node_name)
    m_object = selection_list.getDependNode(0)

    # Use MFnDependencyNode to check for connections to a controller tag
    fn_node = om.MFnDependencyNode(m_object)

    # Controllers are connected via the "message" attribute
    # to the "controllerObject" attribute of a controller tag node.
    msg_plug = fn_node.findPlug("message", False)

    if msg_plug.isConnected:
        destinations = msg_plug.destinations()
        for dest in destinations:
            if dest.node().hasFn(om.MFn.kControllerTag):
                return True
    return False
