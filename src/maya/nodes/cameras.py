import maya.OpenMaya as om
from maya import cmds


def get_scene_image_planes(shape_only=False):
    image_plane_shapes = cmds.ls(type='imagePlane')
    if shape_only:
        return image_plane_shapes
    else:
        image_plane_transforms = []
        for shape in image_plane_shapes:
            transform = cmds.listRelatives(shape, parent=True)[0]
            image_plane_transforms.append(transform)
        return image_plane_transforms


def get_scene_cameras(shape_only=False):
    camera_shapes = cmds.ls(type='camera')
    if shape_only:
        return camera_shapes
    else:
        camera_transforms = []
        for shape in camera_shapes:
            transform = cmds.listRelatives(shape, parent=True)[0]
            camera_transforms.append(transform)
        return camera_transforms


def create_camera_rig() -> str:
    """
    Creates a simple camera rig to allow curve wise animation methods
    as well as optional aim targeting
    Returns:

    """
    root = cmds.createNode('transform', name='cam_root_grp')

    # Create position controller
    position_anim = ''

    # Create orientation controller
    orientation_anim = ''

    # create aim target
    aim_anim = ''

    # Create ainConstraint switch

    # parent camera to orientation anim

    return root


def create_default_camera(name):
    """
    Make a camera which look at the targets
    Args:
        name: name of the camera to create

    Returns:
        camera_transform, camera_shape
    """
    from maya import cmds
    ratio = cmds.getAttr("defaultResolution.deviceAspectRatio")

    cameras = cmds.camera(
        aspectRatio=ratio, focalLength=50,
        nearClipPlane=0.001, farClipPlane=10000, farFocusDistance=30.2354,
        orthographicWidth=30, displayResolution=True, centerOfInterest=47.41)

    # rename here because camera() add an id at the end of the name
    cameras[0] = cmds.rename(cameras[0], name)
    return cameras


def worldSpaceToScreenSpace(camera, worldPoint):
    # get current resolution
    resWidth = cmds.getAttr('defaultResolution.width')
    resHeight = cmds.getAttr('defaultResolution.height')

    # get the dagPath to the camera shape node to get the world inverse matrix
    selList = om.MSelectionList()
    selList.add(camera)
    dagPath = om.MDagPath()
    selList.getDagPath(0, dagPath)
    dagPath.extendToShape()
    camInvMtx = dagPath.inclusiveMatrix().inverse()

    # use a camera function set to get projection matrix, convert the MFloatMatrix
    # into a MMatrix for multiplication compatibility
    fnCam = om.MFnCamera(dagPath)
    mFloatMtx = fnCam.projectionMatrix()
    projMtx = om.MMatrix(mFloatMtx.matrix)

    # multiply all together and do the normalisation
    mPoint = om.MPoint(worldPoint[0], worldPoint[1],
                       worldPoint[2]) * camInvMtx * projMtx;
    x = (mPoint[0] / mPoint[3] / 2 + .5) * resWidth
    y = (mPoint[1] / mPoint[3] / 2 + .5) * resHeight

    return [x, y]
