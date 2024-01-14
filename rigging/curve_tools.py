"""Curve Tools."""
import os
import copy
from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
import pymel.core as pm

from smks_core.rigging.script_curve import get_curve_scripts
from smks_core.utils.maya import decorators, shapes as maya_shapes
from smks_core.utils.maya.attributes import add_attr
from smks_core.utils.maya.axes import AXES
from smks_core.utils.python import json_tools
from smks_core.rigging import shapes_lib
from smks_core.rigging import script_curve
from smks_core.rigging import update_item_shape


@decorators.undoable
def curve_from_vertices(
        transform_ref=None, components_selection=None,
        delete_original_shapes=False, scale=(1, 1.1, 1.1)):
    scale = (1, ) * 3
    """old: shape_from_vertices."""
    LOGGER.debug('transform_ref: {}'.format(transform_ref))
    if not transform_ref:
        raise RuntimeError('Please provide a transform ref.')
    if not mc.objExists(transform_ref):
        raise RuntimeError("Given transform_ref '{}' does not exist.".format(
            transform_ref))

    LOGGER.debug('components_selection:')
    for component in components_selection:
        LOGGER.debug('{}- {}'.format(SPACE, component))

    vertices = components_selection
    auto_convert_to_vertices = 0

    if auto_convert_to_vertices:
        LOGGER.debug('Converting component selection to vertices...')
        vertices = mc.polyListComponentConversion(
            components_selection,
            fe=True, fv=True, fuv=True, ff=True, tv=True)

        LOGGER.debug('vertices:')
        for vertex in vertices:
            LOGGER.info('{}- {}'.format(SPACE, vertex))

    LOGGER.debug('Getting vertices position...')
    vertices_position = []
    vtx = 0
    for vertex in vertices:
        LOGGER.debug('{}- {}'.format(SPACE, vertex))
        vertex_position = mc.xform(vertex, q=True, ws=True, t=True)
        LOGGER.debug("{}vertex_position: {}".format(
            SPACE, vertex_position))
        vertices_position.append(vertex_position)
        vtx += 1

    LOGGER.debug('vertices_position: ')
    for vp in vertices_position:
        LOGGER.debug('{}- {}'.format(SPACE, vp))

    create_curve = 1
    if create_curve:
        new_crv = mc.curve(p=vertices_position, d=1, name='curve_tmp')
        new_crv = mc.parent(new_crv, transform_ref, r=True)
        new_crv_transform = new_crv[0]

    create_locators = 0
    for i in range(0, len(vertices_position)):
        LOGGER.info("i: {}".format(i))
        LOGGER.info('vertices_position: {}'.format(vertices_position))

        position = vertices_position[i]
        LOGGER.info("position: {}".format(position))

        if create_locators:
            null = mc.group(em=True, n="null_tmp_{}".format(i))
            mc.xform(null, ws=True, t=vertices_position[i])

        if create_curve:
            curve_point = '{}.cv[{}]'.format(new_crv_transform, i)
            LOGGER.info("curve_point: {}".format(curve_point))
            mc.xform(curve_point, ws=True, t=position)

    # Get Existing ref shapes
    ref_shapes = mc.listRelatives(transform_ref, shapes=True)
    color_index = 0
    for ref_shape in ref_shapes:
        color_index = mc.getAttr('{}.overrideColor'.format(ref_shape))
        LOGGER.debug("{}color_index: {}".format(SPACE, color_index))
        if delete_original_shapes:
            LOGGER.debug("{}Deletting '{}'...".format(
                SPACE * 2, ref_shape))
            mc.delete(ref_shape)

    mc.scale(
        scale[0], scale[1], scale[2],
        '{}.cv[*]'.format(new_crv_transform), relative=True)

    new_crv_shapes = mc.listRelatives(new_crv_transform, shapes=True)
    for shape in new_crv_shapes:

        LOGGER.debug("{}Setting overrideEnabled to 1...".format(SPACE))
        mc.setAttr('{}.overrideEnabled'.format(shape), 1)

        LOGGER.debug(
            "{}Applying index '{}' to shape '{}'...".format(
                SPACE, color_index, shape))
        mc.setAttr('{}.overrideColor'.format(shape), color_index)

        mc.parent(shape, transform_ref, r=True, s=True)


def create_curve_from_transforms(transforms, name='curve_from_transforms#'):
    """Create and return a curve generated from given transforms."""
    curve_script = script_curve.get_curve_script_from_items(transforms)
    return build_curve(curve_script, name=name)


def set_lib_curve_direction(transform, direction):
    """Set lib curve direction."""
    LOGGER.debug('direction: {}'.format(direction))
    rotation_dict = shapes_lib.get('ROTATION_DICT')
    LOGGER.debug('rotation_dict: {}'.format(rotation_dict))
    maya_shapes.rotate_shapes(
        item=transform,
        rotation=rotation_dict.get(tuple(direction), (0, 0, 0)))


@decorators.undoable
def build_curve(
        curve_script,
        direction=(0, 1, 0),
        scale=(1, 1, 1),
        name='',
        suffix='scripted#'):
    """Build curve."""
    if not curve_script:
        raise RuntimeError("Please provide a curve_script")

    root_transform = ''
    LOGGER.debug('{}direction: {}'.format(SPACE, direction))
    LOGGER.debug(
        '{}curve_script: {} ({})'
        .format(SPACE, curve_script, type(curve_script)))

    for item_name, shape_dicts in curve_script.items():
        LOGGER.debug('{}item_name: {}'.format(SPACE * 2, item_name))
        LOGGER.debug(
            '{}shape_dicts: {} (type: {})'
            .format(SPACE * 2, shape_dicts, type(shape_dicts)))
        if not shape_dicts:
            LOGGER.debug(
                "{}Item '{}' has no shape dict associated and will be "
                "ignored."
                .format(SPACE * 3, item_name))
            continue

        # Create Root Transform
        root_name = str(item_name)
        if name:
            root_name = str(name)

        if suffix:
            root_name = '_'.join((root_name, suffix))
        root_transform = pm.createNode('transform', name=root_name)
        LOGGER.debug(
            '{}root_transform: {}'.format(SPACE * 2, root_transform))
        for shape_dict in shape_dicts:
            # Create new curve from script
            # pprint.pprint(shape_dict)
            LOGGER.debug(
                '{}shape_dict: {}'.format(SPACE * 3, shape_dict))
            fresh_dict = copy.deepcopy(shape_dict)
            LOGGER.debug('Removing overrideColor Index from dict...')
            removed_index = fresh_dict.pop('overrideColor', None)
            LOGGER.debug(
                '{}Removed index: {}'.format(SPACE, removed_index))

            # Mirror --------------------------------------------------
            if scale != (1, 1, 1):
                points = fresh_dict.get('point')
                LOGGER.debug(
                    '{}points: {}'.format(SPACE * 4, points))
                scaled_points = []
                for point in points:
                    x, y, z = point
                    sx, sy, sz = scale
                    scaled_values = [x * sx, y * sy, z * sz]
                    scaled_points.append(scaled_values)
                LOGGER.debug('{}scaled_points: {}'.format(
                    SPACE * 4, scaled_points))

                fresh_dict['point'] = scaled_points
                LOGGER.debug(
                    '{}Updated shape dict with scaled points.'
                    .format(SPACE * 3))
                LOGGER.debug(
                    '{}fresh_dict: {}'.format(SPACE * 4, fresh_dict))
            # -------------------------------------------------------------
            LOGGER.debug('pm.curve(**{})'.format(fresh_dict))

            transform = pm.curve(**fresh_dict)
            if name:
                LOGGER.debug(
                    "A 'name' argument has been provided ('{}')."
                    .format(SPACE * 4, name))
                LOGGER.debug(
                    "Renaming transform ('{}'), into name ('{}')"
                    .format(SPACE * 4, transform, name))
                transform = pm.rename(transform, name)
            LOGGER.debug("transform: '{}'".format(transform))

            if direction != (0, 0, 0):
                LOGGER.debug('Applying curve direction...')
                set_lib_curve_direction(
                    transform, direction)
            else:
                LOGGER.debug('No direction provided')

            # Parent transform's shape(s) to root_transform
            # Get shapes
            # shapes = mc.listRelatives(
            #     transform, shapes=True, fullPath=True)
            shapes = transform.getShapes()
            LOGGER.debug('{}{} shape{} found...'.format(
                SPACE * 5, len(shapes), 's' * (len(shapes) > 1)))
            if shapes:
                if removed_index is not None:
                    for shape in shapes:
                        LOGGER.debug(
                            'setting shape overrideColor to {}...'
                            .format(removed_index))

                        shape.overrideEnabled.set(1)
                        shape.overrideColor.set(removed_index)

                        # for attr, value in settings:
                        #     try:
                        #         LOGGER.debug(
                        #             'Setting attr {} to value {}...'
                        #             .format(attr, value))
                        #         mc.setAttr(
                        #             '.'.join([shape.name(), attr]), value)
                        #     except Exception as e:
                        #         LOGGER.warning(
                        #             'Exception: {}'.format(e))
                LOGGER.debug(
                    '{}Parenting shapes ({}) to matching_name ({})...'
                    .format(SPACE * 6, shapes, root_transform))
                pm.parent(shapes, root_transform, s=True, r=True)
                pm.delete(transform)

    return root_transform


@decorators.undoable
def export_curve_scripts(
        items,
        destination_file_path=None,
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
            mc.warning(message + "\nOverriding it...")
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
    if json_tools.write_file(
            curve_scripts_dict,
            destination_file_path,
            progress_callback=progress_callback):
        LOGGER.debug('Succesfully Exported Animation Data.')
        LOGGER.debug(destination_file_path)
        return True
    else:
        return False


@decorators.undoable
def import_curve_scripts(items, source_file_path=None, progress_callback=None):
    """Import curve scripts."""
    # Verify that source_file_path is not empty
    if not source_file_path:
        raise RuntimeError("Given path is empty.")

    # Check if source_file_path exists
    if not os.path.isfile(source_file_path):
        raise RuntimeError("source_file_path '{}' doesn't exist.".format(
            source_file_path))

    shape_data = json_tools.get_dict_from_file(source_file_path)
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
            update_item_shape.add_shape_to_item(
                item,
                ref_shape_item,
                replace_shape=True,
                scale=(1, 1, 1),
                smart_resize=False)

            LOGGER.debug(
                "Deleting ref_shape_item '{}'...".format(ref_shape_item))
            pm.delete(ref_shape_item)
        else:
            LOGGER.debug('{}Unable to find item: {}'.format(SPACE, item))

    LOGGER.debug(
        'Found {}/{} shape data.'.format(found_shape_data, len(items)))


@decorators.undoable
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
    LOGGER.debug('src_crv: {}'.format(src_crv))
    LOGGER.debug('dest_crv: {}'.format(dest_crv))

    src_cvs = mc.ls('{}.cv[*]'.format(src_crv), flatten=True)
    dest_cvs = mc.ls('{}.cv[*]'.format(dest_crv), flatten=True)

    if len(src_cvs) != len(dest_cvs):
        raise RuntimeError(message)

    base_offset = None
    for src_cv, dest_cv in zip(src_cvs, dest_cvs):
        LOGGER.debug('{}src_cv: {}'.format(SPACE, src_cv))
        LOGGER.debug('{}dest_cv: {}'.format(SPACE, dest_cv))

        LOGGER.debug(
            '{}Calculating source_position from src_cv...'.format(
                SPACE * 2))
        source_position = mc.xform(src_cv, q=True, os=True, t=True)
        LOGGER.debug(
            '{}source_position: {}'.format(SPACE * 2, source_position))
        if base_offset is None:
            LOGGER.debug('{}Calculating base_offset...'.format(
                SPACE * 3))
            dest_position = mc.xform(
                dest_cv, q=True, os=True, t=True)
            base_offset = []
            for s_pos, d_pos in zip(source_position, dest_position):
                base_offset.append(d_pos - s_pos)
            LOGGER.debug(
                '{}base_offset: {}'.format(SPACE * 4, base_offset))
        mc.xform(
            dest_cv,
            os=True,
            t=[src + o for src, o in zip(
                source_position, base_offset)])


def add_shape_scale_factor_attribute(shape):
    """
    Add a scale_factor attribute on given shape that will multiply the
    coordinates of every shape points
    :param shape: nurbsCurve shape to be multiplied
    :type shape: NurbsCurve
    :return: new shape_factor attribute
    :rtype: pm.Attribute
    """
    attr = 'scale'
    children_attrs = [f'{attr}{axis.upper()}' for axis in AXES]
    scale_factor_attr = add_attr(shape, attr_type='double3', ln=attr,
                                 children=children_attrs, dv=1)
    all_points = [point.get() for point in shape.controlPoints]
    for i, point in enumerate(shape.controlPoints):
        point_coordinates = all_points[i]
        LOGGER.info(f'point {i}: {point_coordinates}')
        all_points.append(point_coordinates)
        md = pm.createNode('multiplyDivide', n=f'{shape}_pt{i}_scale_md')
        md.input1.set(point_coordinates)
        pm.connectAttr(scale_factor_attr, md.input2)
        pm.connectAttr(md.output, point)
    return scale_factor_attr


def copy_curve_shape(source_shape, destination_shape):
    """
    Duplicate source shape on destination shape (destination_shape initial
    form is then lost) by connecting briefly the source.local attribute,
    into the destination.create attribute.
    :param source_shape: source shape you want to duplicate
    :type source_shape: pm.nt.NurbsCurve
    :param destination_shape: destination shape to be modified to look just
    like the source shape
    :type destination_shape: pm.nt.NurbsCurve
    """
    pm.connectAttr(source_shape.local, destination_shape.create)
    pm.refresh()
    pm.disconnectAttr(source_shape.local, destination_shape.create)
