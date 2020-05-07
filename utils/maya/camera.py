import maya.cmds as cmds


def create_template_camera(targets):
    """
    Make a camera which look at the targets
    :param targets: list of maya objects
    :return: camera_transform, camera_shape
    """

    cameras = cmds.camera()
    camera = cameras[0]
    box = cmds.exactWorldBoundingBox(targets)
    if not box:
        raise RuntimeError("Cannot find any object in the scene !")
    cmds.setAttr("%s.translateX" % camera, box[0] * 0.75)
    cmds.setAttr("%s.translateY" % camera, box[4] * 1.5)
    cmds.setAttr("%s.translateZ" % camera, box[2] * 0.75)
    cmds.viewLookAt(camera, pos=((box[0] + box[3]) * 0.5, 1 + (box[1] + box[4]) * 0.5, (box[2] + box[5]) * 0.5))
    panels = cmds.getPanel(visiblePanels=True)
    for model_panel in cmds.getPanel(type='modelPanel'):
        if model_panel in panels:
            panel = model_panel
            break
    cmds.modelPanel(panel, edit=True, camera=camera)
    return cameras


def create_rigged_camera(name):
    """
    Make a camera which look at the targets
    :param name: name of the camera to create
    :return: camera_transform, camera_shape
    """

    ratio = cmds.getAttr("defaultResolution.deviceAspectRatio")

    cameras = cmds.camera(aspectRatio=ratio, focalLength=50,
                          nearClipPlane=0.001, farClipPlane=10000, farFocusDistance=30.2354,
                          orthographicWidth=30, displayResolution=True, centerOfInterest=47.41)
    camera = cameras[0]
    cmds.setAttr("%s.translateX" % camera, -7)
    cmds.setAttr("%s.translateY" % camera, 10)
    cmds.setAttr("%s.translateZ" % camera, 7)
    cmds.viewLookAt(camera, pos=(0, 5, 0))
    cameras[0] = cmds.rename(cameras[0], name)  # rename here because camera() add an id at the end of the name
    return cameras
