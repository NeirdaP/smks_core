from maya import cmds


def create_uv_pin(geometry: str, u=0.5, v=0.5, loc_name: str='uvPin_loc'):
    """
    UNTESTED
    Creates a uvPin node and attaches a locator to the given mesh at UV (u,v).
    mesh_shape: shape node of a mesh or surface
    u, v: UV coordinates to pin to
    loc_name: base name for the locator
    """
    # Create a locator to be driven
    loc = cmds.spaceLocator(name=loc_name)[0]

    # Create the uvPin node
    uv_node = cmds.createNode("uvPin", name=f"{loc_name}_uvPin")

    # Set UV coordinates on the pin
    cmds.setAttr(f"{uv_node}.coordinateU", u)
    cmds.setAttr(f"{uv_node}.coordinateV", v)

    # Connect the deformed mesh into the pin (worldSpace[0] is usually ok)
    cmds.connectAttr(f"{geometry}.worldMesh[0]",
                     f"{uv_node}.deformedGeometry", force=True)

    # Connect the output matrix of the pin to the locator transform
    cmds.connectAttr(f"{uv_node}.outputMatrix", f"{loc}.parentMatrix",
                     force=True)

    # Optionally, if you want translate/rotate:
    cmds.connectAttr(f"{uv_node}.outputTranslate", f"{loc}.translate",
                     force=True)
    # You might also want rotate depending on your rig setup

    return loc, uv_node


def createUVPin(name=None, components=[0]):
    """
    This function creates uvPin-constrained Locators on specified objects and components
    object is provided by the kwarg name (string)
    components are provided by kwarg components (mesh objects (list): [int], nurbsSurface objects (list of lists): [[int,int]])
    """

    # check if there already is a shape origin node
    shapeOrig = None
    shapes = cmds.listRelatives(name, c=True, s=True)

    if len(shapes) > 1:
        for s in shapes:
            io = cmds.getAttr("{0}.intermediateObject".format(s))
            if io == 1:
                shapeOrig = s
            else:
                shape = s  # check if the shapes are the right type
    typ = cmds.objectType(shapes[0])
    print(typ)

    # defining attriubtes based on objectType
    if typ == "mesh":
        componentPrefix = ".vtx"
        cAttr = ".inMesh"
        cAttr2 = ".worldMesh[0]"
        cAttr3 = ".outMesh"
    elif typ == "nurbsSurface":
        componentPrefix = ".cv"
        cAttr = ".create"
        cAttr2 = ".worldSpace[0]"
        cAttr3 = ".local"
        if components == [0]:
            components = [[0, 0]]

    else:
        cmds.error(
            "object provided needs to be Mesh or Nurbssurface")  # create shape origin if there isn't one
    if shapeOrig == None:
        shape = shapes[0]
        dup = cmds.duplicate(shape)
        shapeOrig = cmds.listRelatives(dup, c=True, s=True)
        cmds.parent(shapeOrig, name, s=True, r=True)
        cmds.delete(dup)
        shapeOrig = cmds.rename(shapeOrig, "{0}Orig".format(shape))
        # check if inMesh attr has connection
        inConn = cmds.listConnections("{0}{1}".format(shape, cAttr), p=True,
                                    c=True, d=True)
        if inConn != None:
            cmds.connectAttr(inConn[1], "{0}{1}".format(shapeOrig, cAttr))

        cmds.connectAttr("{0}{1}".format(shapeOrig, cAttr2),
                       "{0}{1}".format(shape, cAttr), f=True)
        cmds.setAttr("{0}.intermediateObject".format(shapeOrig), 1)
    # create uvPin Node

    pin = cmds.createNode("uvPin", name="{0}_uvPin".format(name))

    cmds.connectAttr("{0}{1}".format(shape, cAttr2),
                   "{0}.deformedGeometry".format(pin))
    cmds.connectAttr("{0}{1}".format(shapeOrig, cAttr3),
                   "{0}.originalGeometry".format(pin))

    # create temporary readout node
    if cmds.objectType(shape) == "mesh":
        readout = cmds.createNode("closestPointOnMesh")
        cmds.connectAttr("{0}.worldMesh[0]".format(shape),
                       "{0}.inMesh".format(readout))

    elif cmds.objectType(shape) == "nurbsSurface":
        readout = cmds.createNode("closestPointOnSurface")
        cmds.connectAttr("{0}.worldSpace[0]".format(shape),
                       "{0}.inputSurface".format(readout))

    # create output locators
    for c in range(0, len(components)):

        if typ == "mesh":
            pos = cmds.xform(
                "{0}{1}[{2}]".format(name, componentPrefix, components[c]),
                q=True, t=True, ws=True)
        else:
            pos = cmds.xform("{0}{1}[{2}][{3}]".format(name, componentPrefix,
                                                     components[c][0],
                                                     components[c][1]), q=True,
                           t=True, ws=True)
        cmds.setAttr("{0}.inPosition".format(readout), pos[0], pos[1], pos[2])
        u = cmds.getAttr("{0}.parameterU".format(readout))
        v = cmds.getAttr("{0}.parameterV".format(readout))

        loc = cmds.spaceLocator(n="{0}_pinLoc_{1}".format(name, c))[0]

        cmds.setAttr("{0}.coordinate[{1}]".format(pin, c), u, v)
        cmds.connectAttr("{0}.outputMatrix[{1}]".format(pin, c),
                       "{0}.offsetParentMatrix".format(loc))

    cmds.delete(readout)


createUVPin(name="hi_body", components=[0])