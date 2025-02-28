"""Curve Tools."""
import os
import copy
from typing import List, Dict, Any

from maya import cmds
import pymel.core as pm
from pymel.core import Attribute
from pymel.core.nodetypes import Transform, NurbsCurve

from smks_core.src.logging import LOGGER, SPACE
from smks_core.src.maya.decorators import undoable
from smks_core.src.maya.nodes.attributes.enums import MayaAttributeType
from smks_core.src.maya.nodes.dg.dg_create import dg_node
from smks_core.src.maya.nodes.dg.enums import MayaDgType
from smks_core.src.maya.nodes.xforms.enums import MayaXform

from smks_core.src.maya.rigging.script_curve import (get_curve_scripts,
                                                     get_curve_script_from_items)
from smks_core.src.maya.nodes.attributes.add import add_attr
from smks_core.src.python.maths.vectors.utils import get_scaled_positions
from smks_core.src.python.maths.constants import AXES

from smks_core.src.maya.rigging.update_item_shape import add_nurbs_shape_to_item
from smks_core.src.maya.nodes.dag.create import set_lib_curve_direction, dag_node
from smks_core.src.python import json_tools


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
def build_curve(curve_script: Dict[str, List[Dict[str, Any]]],
                direction=(0, 1, 0), scale=(1, 1, 1), name=None, suffix=None):
    """Build curve."""
    assert curve_script, f"Expected a curve_script, got: {curve_script}."

    if name is None:
        name = ''

    if suffix is None:
        suffix = 'scripted#'

    root_transform = None

    for item_name, shape_dicts in curve_script.items():
        if not shape_dicts:
            continue

        # Create Root Transform
        root_name = str(item_name)
        if name:
            root_name = str(name)

        if suffix:
            root_name = f'{root_name}_{suffix}'
        root_transform = dag_node(root_name,
                                  transform_type=MayaXform.TRANSFORM)
        for _shape_dict in shape_dicts:

            fresh_dict = copy.deepcopy(_shape_dict)
            removed_index = fresh_dict.pop('overrideColor', None)
            removed_line_width = fresh_dict.pop('lineWidth', 'bob')
            assert removed_line_width != 'bob', (f'Expected a lineWidth from '
                                                 f'fresh_dict, got: '
                                                 f'{removed_line_width}.')

            # Mirror --------------------------------------------------
            if scale != (1, 1, 1):
                positions =  fresh_dict['point']
                fresh_dict['point'] = get_scaled_positions(positions, scale)
            # -------------------------------------------------------------
            transform = pm.curve(**fresh_dict)
            if name:
                transform = pm.rename(transform, name)

            if direction != (0, 0, 0):
                set_lib_curve_direction(transform, direction)

            # Parent transform's shape(s) to root_transform
            shapes = transform.getShapes()
            if shapes:
                if removed_index is not None:
                    for shape in shapes:
                        LOGGER.info(f'- shape: {shape}')
                        shape.overrideEnabled.set(1)
                        shape.overrideColor.set(removed_index)
                        shape.lineWidth.set(removed_line_width)
                        LOGGER.info(f'shape.lineWidth.get(): '
                                    f'{shape.lineWidth.get()}')
                pm.parent(shapes, root_transform, s=True, r=True)
                for shape in root_transform.getShapes():
                    LOGGER.info(f'- shape (after parent): {shape}')
                    LOGGER.info(f'shape.lineWidth.get(): '
                                f'{shape.lineWidth.get()}')
                pm.delete(transform)

    return root_transform


@undoable
def export_curve_scripts(items, destination_file_path=None,
                         progress_callback=None):
    """Export Curve Scripts."""
    curve_scripts_dict = get_curve_scripts(items)

    # Verify that destination_file_path is not empty
    if not destination_file_path:
        raise RuntimeError(
            "Can't export animation to an empty location.")

    # Check if destination_file_path already exists
    override = 1
    if os.path.isfile(destination_file_path):
        message = "destination_file_path '{}' already exists.".format(
            destination_file_path)
        if override:
            cmds.warning(message + "\nOverriding it...")
        else:
            raise RuntimeError(message + "\nSaving aborted.".format(
                destination_file_path))

    # Get items to save
    if not items:
        raise RuntimeError(
            "No item given to export curve scripts from.")

    # get_items_anim_data #################################################
    if progress_callback:
        # 1: get_items_anim_data
        LOGGER.debug(
            'progress_callback: {}'.format(progress_callback))
        progress_callback(
            maximum=10000,
            progress=0,
            label_text='Getting items animation data...')

    LOGGER.debug('curve_scripts_dict: {}'.format(curve_scripts_dict))

    # Write file ##########################################################
    if progress_callback:
        # 2: file
        progress_callback(
            maximum=10000,
            progress=9000,
            label_text='Writing file...')
    if json_tools.write_json_file(
            curve_scripts_dict,
            destination_file_path,
            progress_callback=progress_callback):
        LOGGER.debug('Succesfully Exported Animation Data.')
        LOGGER.debug(destination_file_path)
        return True
    else:
        return False


@undoable
def import_curve_scripts(items, source_file_path=None, progress_callback=None):
    """Import curve scripts."""
    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError("Given path is empty.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError("source_file_path '{}' doesn't exist.".format(
            source_file_path))

    shape_data = json_tools.get_json_content(source_file_path)
    # pprint.pprint(shape_data)
    found_shape_data = 0
    for item in items:
        # item_short_name = item.split('|')[-1]
        shape_dicts = shape_data.get(item.nodeName(), None)
        LOGGER.info('shape_dicts: {}'.format(shape_dicts))
        if shape_dicts:
            found_shape_data += 1
            # shape_amount = len(shape_dicts)
            ref_shape_item = build_curve(
                curve_script={item: shape_dicts},
                direction=(0, 0, 0),
                name=item,
                suffix='import#')

            LOGGER.debug('ref_shape_item: {}'.format(ref_shape_item))
            add_nurbs_shape_to_item(item, ref_shape_item, replace_shape=True,
                                    scale=(1, 1, 1), smart_resize=False)

            LOGGER.debug(f"Deleting ref_shape_item '{ref_shape_item}'...")
            pm.delete(ref_shape_item)
        else:
            LOGGER.debug('{}Unable to find item: {}'.format(SPACE, item))

    LOGGER.debug(
        'Found {}/{} shape data.'.format(found_shape_data, len(items)))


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
