"""Curve Tools."""
import os
import copy
import logging
import maya.cmds as mc
from supa.tools.lib.py_tools.maya import shapes as maya_shapes
from supa.tools.lib.py_tools import supa_json
from . import shapes_lib_manager, script_curve, update_item_shape

print('rigging.curve_tools module imported.')

SPACE = ' ' * 4


class CurveTools(object):
    def __init__(self):
        super(CurveTools, self).__init__()

    def undoable(func):
        """
        Decorator that allows undoing in a single row after using these
        functions.
        """
        def inner(*args, **kwargs):
            logging.debug(
                "Applying 'undoable' decorator to func: {}...".format(
                    func.__name__))
            mc.undoInfo(openChunk=True)
            try:
                func(*args, **kwargs)
            finally:
                mc.undoInfo(closeChunk=True)
        inner.__name__ = func.__name__
        inner.__doc__ = func.__doc__
        return inner

    @undoable
    def copy_cv_position(curves):
        """
        Copy cv position.

        From source curve to cvs of dest curve, applying a
        base_offset calculated from the distance between each curve's cv[0].
        """
        message = (
            'Please select two curves with the same amount of CV points '
            'first.')
        if len(curves) != 2:
            logging.error(message)
            return False

        src_crv, dest_crv = curves
        logging.debug('src_crv: {}'.format(src_crv))
        logging.debug('dest_crv: {}'.format(dest_crv))

        src_cvs = mc.ls('{}.cv[*]'.format(src_crv), flatten=True)
        dest_cvs = mc.ls('{}.cv[*]'.format(dest_crv), flatten=True)

        if len(src_cvs) != len(dest_cvs):
            logging.error(message)
            return False

        mc.undoInfo(openChunk=True)
        try:
            base_offset = None
            for src_cv, dest_cv in zip(src_cvs, dest_cvs):
                logging.debug('{}src_cv: {}'.format(SPACE, src_cv))
                logging.debug('{}dest_cv: {}'.format(SPACE, dest_cv))

                logging.debug(
                    '{}Calculating source_position from src_cv...'.format(
                        SPACE * 2))
                source_position = mc.xform(src_cv, q=True, os=True, t=True)
                logging.debug(
                    '{}source_position: {}'.format(SPACE * 2, source_position))
                if base_offset is None:
                    logging.debug('{}Calculating base_offset...'.format(
                        SPACE * 3))
                    dest_position = mc.xform(
                        dest_cv, q=True, os=True, t=True)
                    base_offset = []
                    for s_pos, d_pos in zip(source_position, dest_position):
                        base_offset.append(d_pos - s_pos)
                    logging.debug(
                        '{}base_offset: {}'.format(SPACE * 4, base_offset))
                mc.xform(
                    dest_cv,
                    os=True,
                    t=[src + o for src, o in zip(
                        source_position, base_offset)])
        finally:
            mc.undoInfo(closeChunk=True)

    @staticmethod
    @undoable
    def curve_from_vertices(
            transform_ref=None, components_selection=None,
            delete_original_shapes=False, scale=(1, 1.1, 1.1)):
        scale = (1, ) * 3
        """old: shape_from_vertices."""
        logging.info('transform_ref: {}'.format(transform_ref))
        if not transform_ref:
            raise RuntimeError('Please provide a transform ref.')
        if not mc.objExists(transform_ref):
            raise RuntimeError(
                "Given transform_ref '{}' does not exist.".format(
                    transform_ref))

        logging.debug('components_selection:')
        for component in components_selection:
            logging.debug('{}- {}'.format(SPACE, component))

        vertices = components_selection
        auto_convert_to_vertices = 0

        if auto_convert_to_vertices:
            logging.debug('Converting component selection to vertices...')
            vertices = mc.polyListComponentConversion(
                components_selection,
                fe=True, fv=True, fuv=True, ff=True, tv=True)

            logging.debug('vertices:')
            for vertex in vertices:
                print '{}- {}'.format(SPACE, vertex)

        logging.debug('Getting vertices position...')
        vertices_position = []
        vtx = 0
        for vertex in vertices:
            logging.debug('{}- {}'.format(SPACE, vertex))
            vertex_position = mc.xform(vertex, q=True, ws=True, t=True)
            logging.debug("{}vertex_position: {}".format(
                SPACE, vertex_position))
            vertices_position.append(vertex_position)
            vtx += 1

        logging.debug('vertices_position: ')
        for vp in vertices_position:
            logging.debug('{}- {}'.format(SPACE, vp))

        create_curve = 1
        if create_curve:
            new_crv = mc.curve(p=vertices_position, d=1, name='curve_tmp')
            new_crv = mc.parent(new_crv, transform_ref, r=True)
            new_crv_transform = new_crv[0]

        create_locators = 0
        for i in range(0, len(vertices_position)):
            print "i: {}".format(i)
            print 'vertices_position: {}'.format(vertices_position)

            position = vertices_position[i]
            print "position: {}".format(position)

            if create_locators:
                null = mc.group(em=True, n="null_tmp_{}".format(i))
                mc.xform(null, ws=True, t=vertices_position[i])

            if create_curve:
                curve_point = '{}.cv[{}]'.format(new_crv_transform, i)
                print "curve_point: {}".format(curve_point)
                mc.xform(curve_point, ws=True, t=position)

        # Get Existing ref shapes
        ref_shapes = mc.listRelatives(transform_ref, shapes=True)
        color_index = 0
        for ref_shape in ref_shapes:
            color_index = mc.getAttr('{}.overrideColor'.format(ref_shape))
            logging.debug("{}color_index: {}".format(SPACE, color_index))
            if delete_original_shapes:
                logging.debug("{}Deletting '{}'...".format(
                    SPACE * 2, ref_shape))
                mc.delete(ref_shape)

        mc.scale(
            scale[0], scale[1], scale[2],
            '{}.cv[*]'.format(new_crv_transform), relative=True)

        new_crv_shapes = mc.listRelatives(new_crv_transform, shapes=True)
        for shape in new_crv_shapes:

            logging.debug("{}Setting overrideEnabled to 1...".format(SPACE))
            mc.setAttr('{}.overrideEnabled'.format(shape), 1)

            logging.debug(
                "{}Applying index '{}' to shape '{}'...".format(
                    SPACE, color_index, shape))
            mc.setAttr('{}.overrideColor'.format(shape), color_index)

            mc.parent(shape, transform_ref, r=True, s=True)

    @classmethod
    def create_curve_from_transforms(
            cls, transforms, name='curve_from_transforms#'):
        """Create and return a curve generated from given transforms."""
        curve_script = script_curve.get_curve_script_from_items(transforms)
        return cls.build_curve(curve_script, name=name)

    @staticmethod
    def set_lib_curve_direction(transform, direction):
        """Set lib curve direction."""
        logging.info('direction: {}'.format(direction))
        rotation_dict = shapes_lib_manager.get('ROTATION_DICT')
        logging.info('rotation_dict: {}'.format(rotation_dict))
        maya_shapes.rotate_shapes(
            item=transform,
            rotation=rotation_dict.get(tuple(direction), (0, 0, 0)))

    @classmethod
    def build_curve(
            cls,
            curve_script={},
            direction=(0, 1, 0),
            scale=(1, 1, 1),
            name='',
            suffix='scripted#'):
        """Build curve."""
        mc.undoInfo(openChunk=True)
        root_transform = ''
        try:
            logging.debug('{}direction: {}'.format(SPACE, direction))

            if not curve_script:
                logging.error('Please provide a curve_script.')

            logging.debug(
                '{}curve_script: {} ({})'
                .format(SPACE, curve_script, type(curve_script)))

            for item_name, shape_dicts in curve_script.iteritems():
                logging.debug('{}item_name: {}'.format(SPACE * 2, item_name))
                logging.debug(
                    '{}shape_dicts: {} (type: {})'
                    .format(SPACE * 2, shape_dicts, type(shape_dicts)))
                if not shape_dicts:
                    logging.debug(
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
                root_transform = mc.createNode('transform', name=root_name)
                logging.debug(
                    '{}root_transform: {}'.format(SPACE * 2, root_transform))
                for shape_dict in shape_dicts:
                    # Create new curve from script
                    # pprint.pprint(shape_dict)
                    logging.debug(
                        '{}shape_dict: {}'.format(SPACE * 3, shape_dict))
                    fresh_dict = copy.deepcopy(shape_dict)
                    logging.debug('Removing overrideColor Index from dict...')
                    removed_index = fresh_dict.pop('overrideColor', None)
                    logging.debug(
                        '{}Removed index: {}'.format(SPACE, removed_index))

                    # Mirror --------------------------------------------------
                    if scale != (1, 1, 1):
                        points = fresh_dict.get('point')
                        logging.debug(
                            '{}points: {}'.format(SPACE * 4, points))
                        scaled_points = []
                        for point in points:
                            x, y, z = point
                            sx, sy, sz = scale
                            scaled_values = [x * sx, y * sy, z * sz]
                            scaled_points.append(scaled_values)
                        logging.debug('{}scaled_points: {}'.format(
                            SPACE * 4, scaled_points))

                        fresh_dict['point'] = scaled_points
                        logging.debug(
                            '{}Updated shape dict with scaled points.'
                            .format(SPACE * 3))
                        logging.debug(
                            '{}fresh_dict: {}'.format(SPACE * 4, fresh_dict))
                    # -------------------------------------------------------------
                    logging.debug('mc.curve(**{})'.format(fresh_dict))

                    transform = mc.curve(**fresh_dict)
                    if name:
                        logging.debug(
                            "A 'name' argument has been provided ('{}')."
                            .format(SPACE * 4, name))
                        logging.debug(
                            "Renaming transform ('{}'), into name ('{}')"
                            .format(SPACE * 4, transform, name))
                        transform = mc.rename(transform, name)
                    logging.debug("transform: '{}'".format(transform))

                    if direction != (0, 0, 0):
                        logging.debug('Applying curve direction...')
                        cls.set_lib_curve_direction(
                            transform, direction)
                    else:
                        logging.debug('No direction provided')

                    # Parent transform's shape(s) to root_transform
                    # Get shapes
                    shapes = mc.listRelatives(
                        transform, shapes=True, fullPath=True)
                    plural = ''
                    shapes_amount = len(shapes)
                    if shapes_amount > 1:
                        plural = 's'
                    logging.debug(
                        '{}{} shape{} found...'
                        .format(SPACE * 5, shapes_amount, plural))
                    if shapes:
                        if removed_index is not None:
                            for shape in shapes:
                                logging.debug(
                                    'setting shape overrideColor to {}...'
                                    .format(removed_index))
                                settings = (
                                    ('overrideEnabled', 1),
                                    ('overrideColor', removed_index)
                                )
                                for attr, value in settings:
                                    try:
                                        logging.debug(
                                            'Setting attr {} to value {}...'
                                            .format(attr, value))
                                        mc.setAttr(
                                            '.'.join([shape, attr]), value)
                                    except Exception as e:
                                        logging.warning(
                                            'Exception: {}'.format(e))
                        logging.debug(
                            '{}Parenting shapes ({}) to matching_name ({})...'
                            .format(SPACE * 6, shapes, root_transform))
                        mc.parent(shapes, root_transform, s=True, r=True)
                        mc.delete(transform)
        finally:
            mc.undoInfo(closeChunk=True)

        return root_transform

    @undoable
    def export_curve_scripts(
            items,
            destination_file_path=None,
            progress_callback=None):
        """Export Curve Scripts."""
        curve_scripts_dict = script_curve.get_curve_scripts(items)

        # Verify that destination_file_path is not empty
        if not destination_file_path:
            raise RuntimeError(
                "Can't export animation to an empty location.")

        # Check if destination_file_path already exists
        override = 1
        if os.path.isfile(destination_file_path):
            if override:
                mc.warning(
                    "destination_file_path '{}' already exists."
                    "\nOverriding it..."
                    .format(destination_file_path))
            else:
                raise RuntimeError(
                    "destination_file_path '{}' already exists."
                    "\nSaving aborted."
                    .format(destination_file_path))

        # Get items to save
        if not items:
            raise RuntimeError(
                "No item given to export curve scripts from.")

        # get_items_anim_data #################################################
        if progress_callback:
            # 1: get_items_anim_data
            logging.debug(
                'progress_callback: {}'.format(progress_callback))
            progress_callback(
                maximum=10000,
                progress=0,
                label_text='Getting items animation data...')

        logging.debug('curve_scripts_dict: {}'.format(curve_scripts_dict))

        # Write file ##########################################################
        if progress_callback:
            # 2: file
            progress_callback(
                maximum=10000,
                progress=9000,
                label_text='Writing file...')
        if supa_json.write_file(
                curve_scripts_dict,
                destination_file_path,
                progress_callback=progress_callback):
            logging.debug('Succesfully Exported Animation Data.')
            logging.debug(destination_file_path)
            return True
        else:
            return False

    @staticmethod
    @undoable
    def import_curve_scripts(
            cls,
            items,
            source_file_path=None,
            progress_callback=None):
        """Import curve scripts."""
        # Verify that source_file_path is not empty
        if not source_file_path:
            raise RuntimeError(
                "Given path is empty.")

        # Check if source_file_path exists
        if not os.path.isfile(source_file_path):
            raise RuntimeError(
                "source_file_path '{}' doesn't exist."
                .format(source_file_path))

        shape_data = supa_json.get_dict_from_file(source_file_path)
        # pprint.pprint(shape_data)
        found_shape_data = 0
        for item in items:
            # item_short_name = item.split('|')[-1]
            shape_dicts = shape_data.get(item, None)
            logging.debug('shape_dicts: {}'.format(shape_dicts))
            if shape_dicts:
                found_shape_data += 1
                # shape_amount = len(shape_dicts)
                ref_shape_item = cls.build_curve(
                    curve_script={item: shape_dicts},
                    direction=(0, 0, 0),
                    name=item,
                    suffix='import#')

                logging.debug('ref_shape_item: {}'.format(ref_shape_item))
                update_item_shape.add_shape_to_item(
                    item,
                    ref_shape_item,
                    replace_shape=True,
                    scale=(1, 1, 1),
                    smart_resize=False)

                logging.debug(
                    "Deleting ref_shape_item '{}'...".format(ref_shape_item))
                mc.delete(ref_shape_item)
            else:
                logging.info('{}Unable to find item: {}'.format(SPACE, item))

        logging.info(
            'Found {}/{} shape data.'.format(found_shape_data, len(items)))
