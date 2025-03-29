"""Curve Tools."""
from typing import List

from maya import cmds
import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, NurbsCurve

from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.utils import build_curve

from smks_core.src.maya.rigging.script_curve import (
    get_curve_script_from_items)
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.python.maths.constants import AXES


@undoable
def curve_from_vertices(transform_ref=None, components_selection=None,
                        delete_original_shapes=False, scale=(1, 1.1, 1.1)):
    """old: shape_from_vertices."""
    scale = (1, ) * 3

    if not transform_ref:
        raise RuntimeError('Please provide a transform ref.')
    if not cmds.objExists(transform_ref):
        raise RuntimeError("Given transform_ref '{}' does not exist.".format(
            transform_ref))

    vertices = components_selection
    auto_convert_to_vertices = 0

    if auto_convert_to_vertices:
        vertices = cmds.polyListComponentConversion(
            components_selection,
            fe=True, fv=True, fuv=True, ff=True, tv=True)

    vertices_position = []
    vtx = 0
    for vertex in vertices:
        vertex_position = cmds.xform(vertex, q=True, ws=True, t=True)
        vertices_position.append(vertex_position)
        vtx += 1

    create_curve = 1
    if create_curve:
        new_crv = cmds.curve(p=vertices_position, d=1, name='curve_tmp')
        new_crv = cmds.parent(new_crv, transform_ref, r=True)
        new_crv_transform = new_crv[0]

    create_locators = 0
    for i, position in enumerate(vertices_position):
        if create_locators:
            null = cmds.group(em=True, n="null_tmp_{}".format(i))
            cmds.xform(null, ws=True, t=position)

        if create_curve:
            curve_point = f'{new_crv_transform}.cv[{i}]'
            cmds.xform(curve_point, ws=True, t=position)

    # Get Existing ref shapes
    ref_shapes = cmds.listRelatives(transform_ref, shapes=True)
    color_index = 0
    for ref_shape in ref_shapes:
        color_index = cmds.getAttr(f'{ref_shape}.overrideColor')
        if delete_original_shapes:
            cmds.delete(ref_shape)

    cmds.scale(scale[0], scale[1], scale[2], f'{new_crv_transform}.cv[*]',
             relative=True)

    new_crv_shapes = cmds.listRelatives(new_crv_transform, shapes=True)
    for shape in new_crv_shapes:
        cmds.setAttr(f'{shape}.overrideEnabled', 1)
        cmds.setAttr(f'{shape}.overrideColor', color_index)
        cmds.parent(shape, transform_ref, r=True, s=True)


def create_curve_from_transforms(
        transforms: List[pm.nt.Transform],
        name: str='curve_from_transforms#') -> Transform:
    """Create and return a curve generated from given transforms."""
    curve_script = get_curve_script_from_items(transforms)
    return build_curve(curve_script, name=name)


@undoable
def copy_cv_position(curves):
    """
    Copy cv position.

    From source curve to cvs of dest curve, applying a
    base_offset calculated from the distance between each curve's cv[0].
    """
    message = (
        'Please select two curves with the same amount of CV points.')
    if len(curves) != 2:
        raise RuntimeError(message)

    src_crv, dest_crv = curves

    src_cvs = cmds.ls('{}.cv[*]'.format(src_crv), flatten=True)
    dest_cvs = cmds.ls('{}.cv[*]'.format(dest_crv), flatten=True)

    if len(src_cvs) != len(dest_cvs):
        raise RuntimeError(message)

    base_offset = None
    for src_cv, dest_cv in zip(src_cvs, dest_cvs):
        source_position = cmds.xform(src_cv, q=True, os=True, t=True)
        if base_offset is None:
            dest_position = cmds.xform(
                dest_cv, q=True, os=True, t=True)
            base_offset = []
            for s_pos, d_pos in zip(source_position, dest_position):
                base_offset.append(d_pos - s_pos)
        cmds.xform(dest_cv, os=True,
                   t=[src + o for src, o in zip(source_position, base_offset)])


def add_shape_scale_factor_attribute(shape: NurbsCurve) -> Attribute:
    """
    Add a scale_factor attribute on given shape that will multiply the
    coordinates of every shape points
    Args:
        shape: nurbsCurve shape to be multiplied

    Returns:
        new shape_factor attribute
    """
    attr = 'scale'
    children_attrs = [f'{attr}{axis.upper()}' for axis in AXES]
    scale_factor_attr = add_attr(shape, MayaAttributeType.DOUBLE3, attr,
                                 children=children_attrs, dv=1)
    all_points = [point.get() for point in shape.controlPoints]
    for i, point in enumerate(shape.controlPoints):
        point_coordinates = all_points[i]
        all_points.append(point_coordinates)
        md = dg_node(MayaDgType.MULTIPLY_DIVIDE,f'{shape}_pt{i}_scale_md')
        md.input1.set(point_coordinates)
        pm.connectAttr(scale_factor_attr, md.input2)
        pm.connectAttr(md.output, point)
    return scale_factor_attr


def copy_curve_shape(source_shape: NurbsCurve,
                     destination_shape: NurbsCurve):
    """
    Duplicate source shape on destination shape (destination_shape initial
    form is then lost) by connecting briefly the source.local attribute,
    into the destination.create attribute.
    Args:
        source_shape: source shape that should be duplicated.
        destination_shape: destination shape to be modified to look just
        like the source shape
    """
    pm.connectAttr(source_shape.local, destination_shape.create)
    pm.refresh()
    pm.disconnectAttr(source_shape.local, destination_shape.create)
