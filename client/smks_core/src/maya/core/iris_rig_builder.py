from maya import cmds

from smks_core.src.smks_utils.logging import LOGGER

# Local Relative Imports
from .nodes.attributes.connection_utils import connect_attributes
from .nodes.attributes.utils import set_attribute
from .nodes.builder_utils import (create_point_on_curve_info, create_joint,
                                  create_transform)
from .nodes.constraints.utils import aim_constrain_with_object_rotation
from .nodes.dag.shapes.enums import MayaShapeType
from .nodes.dg.deformers.utils import create_flare_deformer, create_lattice
from .nodes.dg.deformers.skin_clusters.utils import set_skin_weights
from .nodes.transform_utils import get_distance_between_items
from .nodes.attributes_utils import get_mult_double_attr


# region Public Functions
def iris_rig_builder(curve: str,
                     center_loc: str,
                     up_loc: str,
                     amount: int):
    """
    Args:
        curve: outer circle curve
        center_loc: a locator at the center of the curve
        up_loc: a locator at the center of the curve but offset along up axis.
        amount: amount of blades required around the circle curve.

    Returns:

    """
    step = 1.0 / amount

    msh_grp = create_transform("iris_msh_grp")

    for i in range(amount):
        _rig_iris_blade(curve, center_loc, up_loc, step, i)
# endregion


# region Private Functions
def _add_plane_thickness_attribute(plane: str) -> str:
    """
    Extrude all faces of a plane and return the extrude attribute.
    Returns:
        Extrude local translate attribute.
    """
    plane_shape = cmds.listRelatives(plane, c=True, s=True,
                                     type=MayaShapeType.MESH.value)[0]
    poly_extrude_face_node = cmds.polyExtrudeFacet(f"{plane_shape}.f[*]",
                                                   constructionHistory=True,
                                                   keepFacesTogether=True,
                                                   pvx=0, pvy=0, pvz=0,
                                                   divisions=1)[0]
    return f"{poly_extrude_face_node}.localTranslateZ"


def _add_ffd_system(plane, sub_prefix, base_width_attr, outer_loc, length):
    ffd, lattice, base = create_lattice(plane, sub_prefix, minimum_size=1)
    LOGGER.info(f"{ffd=}")
    LOGGER.info(f"{lattice=}")
    LOGGER.info(f"{base=}")

    # Tweak Lattice
    points = [f'{lattice}.pt[0][0:1][1]', f'{lattice}.pt[0][0:1][0]']
    cmds.move(0.5, 0, 0, points, relative=True, objectSpace=True,
              worldSpaceDistance=True)

    twice_base_width_attr = get_mult_double_attr(base_width_attr, 3,
                                                 core_name=sub_prefix)
    cmds.parent(lattice, base, outer_loc)
    for item in lattice, base:
        set_attribute(item, 't', (0, 0, 0))
        set_attribute(item, 'r', (0, 0, 0))
        set_attribute(item, 'sx', length)
        set_attribute(item, 'sy', 6)
        connect_attributes(twice_base_width_attr, f"{item}.sz")


def _add_skin_system(base_joint, rot_joint, plane):
    skin_cluster = cmds.skinCluster(base_joint, rot_joint, plane)[0]
    settings = (
        [0, (base_joint, 1.0)],
        [1, (rot_joint, 1.0)],
        [2, (base_joint, 1.0)],
        [3, (rot_joint, 1.0)])
    set_skin_weights(plane, skin_cluster, settings)


def _rig_iris_blade(curve: str,
                    center_loc: str,
                    up_loc: str,
                    step: float,
                    index: int,
                    prefix: str="blade"):

    # derive data from arguments
        # attributes
    tip_width_attr = f"{curve}.tip_width"
    base_width_attr = f"{curve}.base_width"
    thickness_attr = f"{curve}.thickness"
    overlap_angle_attr = f"{curve}.overlap_angle"
    open_attr = f"{curve}.open"
    angle_attr = f"{curve}.angle"
    length_atr = f"{curve}.length"
        # naming prefixes
    sub_prefix = f"{prefix}_{index}"
    variant_prefix = f"{sub_prefix}_outer"

    # create locator

    # outer_loc = create_locator(variant_prefix, parent="iris_system_grp")
    # rot_locator = create_locator(f"{sub_prefix}_rotation",
    #                              parent=base_joint)

    base_joint = create_joint(variant_prefix, parent="iris_system_grp")
    rot_joint = create_joint(f"{sub_prefix}_rotation", parent=base_joint)

    # attach locator to curve
    poci = create_point_on_curve_info(variant_prefix)
    connect_attributes(f"{curve}.worldSpace[0]", f"{poci}.inputCurve")
    connect_attributes(f"{poci}.position", f"{base_joint}.translate")
    value = step * index
    set_attribute(poci, "turnOnPercentage", True)
    set_attribute(poci, "parameter", value)

    length = get_distance_between_items(base_joint, center_loc)

    aim_constrain_with_object_rotation(center_loc, base_joint, up_loc)

    # Plane
    plane, plane_node = cmds.polyPlane(subdivisionsX=1, subdivisionsY=1,
                                       name=f"{sub_prefix}_msh")

    # Flare
    flare, flare_handle = create_flare_deformer(plane, sub_prefix)
    cmds.select(clear=True)
    cmds.parent(flare_handle, plane, rot_joint)

    # Ffd
    # _add_ffd_system(plane, sub_prefix, base_width_attr, outer_loc, length)

    set_attribute(plane, 't', (length * 0.5, 0, 0.5))
    set_attribute(plane, 'r', (0, 0, 0))
    # set_attribute(plane, 's', (length, 1, 1))  # better to keep homothety
    set_attribute(plane_node, "width", length)
    set_attribute(plane, 's', (1, 1, 1))
    set_attribute(flare_handle, 't', (length * 0.5, 0, 0))
    set_attribute(flare_handle, 'r', (0, 0, 90))
    set_attribute(flare_handle, 's', (0.5, length * 0.5, 1))

    cmds.select(clear=True)
    cmds.parent(plane, "iris_msh_grp")
    cmds.select(clear=True)
    cmds.parent(flare_handle, "iris_system_grp")

    _add_skin_system(base_joint, rot_joint, plane)

    plane_thickness = _add_plane_thickness_attribute(plane)

    # Connect
    connect_attributes(tip_width_attr, f"{flare}.startFlareZ")
    connect_attributes(base_width_attr, f"{flare}.endFlareZ")
    connect_attributes(thickness_attr, plane_thickness)
    connect_attributes(overlap_angle_attr, f"{rot_joint}.rx")
    connect_attributes(open_attr, f"{rot_joint}.ry")
    connect_attributes(angle_attr, f"{rot_joint}.rz")
    connect_attributes(length_atr, f"{rot_joint}.sx")


# def _drive_plane_position(plane: str):
#     """
#     Drive plane position
#     Args:
#         plane:
#
#     Returns:
#
#     """
#     # pma = create_node(MayaDgType.PLUS_MINUS_AVERAGE,
#     #                   f"{variant_prefix}Shape", parent=locator)
#     # connect_attributes(inner_loc_shape.worldPosition[0],
#     #                    f"{pma}.input3D[0]")
#     # connect_attributes(outer_loc_shape.worldPosition[0], f"{pma}.input3D[1]")
#     # connect_attributes(f"{pma}.output3D", f"{plane}.translate")
#
#     connect_attributes(dist_attr, f"{plane}.translateX")


# def _rig_plane_length(inner_loc_shape, outer_loc_shape, plane_node,
# sub_prefix):
#     dist_attr = get_distance_between_locators_attribute(inner_loc_shape,
#                                                         outer_loc_shape,
#                                                         sub_prefix)
#     # connect_attributes(dist_attr, f"{plane_node}.width")
#     connect_attributes(dist_attr, f"{plane_node}.sx")


# def _rig_plane_matrix(plane_matrix_attr, plane):
#     connect_attributes(plane_matrix_attr, f"{plane}.offsetParentMatrix")
#     for channel in 'tr':
#         set_attribute(plane, channel, (0, 0, 0))

# endregion