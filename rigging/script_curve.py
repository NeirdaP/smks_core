"""Script Curve."""
from smks_core.logging import LOGGER, SPACE
import maya.cmds as mc
import pymel.core as pm


def get_shape_dict_from_items(
        items, periodic=False, degree=1, worldSpace=False, ws=False):
    """
    Script Curve.

    Return a list of dictionaries to pass as arguments to recreate the same
    shape(s) as the given curve_item.
    """
    # Check if positions were given
    if not items:
        LOGGER.error("No items given")
        return None
    # --------------------------------------------------------------------------

    # Get shape's CVs -----------------------------------------------------
    LOGGER.debug('{}items:'.format(SPACE))
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE * 2, item))
    # ----------------------------------------------------------------------

    LOGGER.debug('{}periodic: {}'.format(SPACE, periodic))
    LOGGER.debug('{}degree: {}'.format(SPACE, degree))

    # Get points --------------------------------------------------
    LOGGER.debug('{}Getting max_cvs from items amount...'.format(SPACE))
    cv_amount = len(items)
    max_cvs = int(cv_amount)
    LOGGER.debug('{}max_cvs: {}'.format(SPACE, max_cvs))
    if periodic:
        LOGGER.debug(
            '{}periodic mode is on: Adding degree {} to max_cvs {}...'.format(
                SPACE * 2, degree, max_cvs))
        max_cvs = cv_amount + degree
    LOGGER.debug('{}max_cvs: {}'.format(SPACE, max_cvs))

    points = []
    xform_dict = {'q': True, 't': True}
    if worldSpace or ws:
        xform_dict['ws'] = True
    else:
        xform_dict['os'] = True
    for i in range(max_cvs):
        LOGGER.debug('{}i: {}/{}'.format(SPACE * 2, i, max_cvs))
        n = int(i)
        if i > cv_amount - 1:
            n = i - cv_amount
        LOGGER.debug('{}n: {}/{}'.format(SPACE * 2, n, max_cvs))
        item = items[n]
        points.append(pm.xform(item, **xform_dict))

        LOGGER.debug('')
    LOGGER.debug('{}points:'.format(SPACE * 2))
    for point in points:
        LOGGER.debug('{}- {}'.format(SPACE * 3, point))
    # ----------------------------------------------------------------------

    # Get knots_list --------------------------------------------------
    LOGGER.debug('{}Getting knots...'.format(SPACE))

    knot_offset = 0
    if periodic:
        knot_offset -= (degree - 1)
    LOGGER.debug('{}knot_offset: {}'.format(SPACE * 3, knot_offset))

    points_amount = len(points)
    knots_end = points_amount + (degree - 1)
    LOGGER.debug('{}knots_end: {}'.format(SPACE * 3, knots_end))

    knots = []
    for i in range(knots_end):
        if not periodic:
            if i < degree:
                k = 0
            elif i > knots_end - degree:
                pass
            else:
                k += 1
        else:
            k = i + knot_offset
        LOGGER.debug('{}k: {}'.format(SPACE * 4, k))
        knots.append(k)
    LOGGER.debug('{}knots:'.format(SPACE * 3))
    for knot in knots:
        LOGGER.debug('{}- {}'.format(SPACE * 4, knot))
    # ---------------------------------------------------------------------

    shape_dict = {str('degree'): degree, str('periodic'): periodic,
                  str('point'): points, str('knot'): knots}

    return shape_dict


def get_curve_script(curve_item, store_shape_name=False, suffix='scripted',
                     return_transform_name=False):
    """
    Script Curve.

    Return a list of dictionaries to pass as arguments to recreate the same
    shape(s) as the given curve_item.
    :param curve_item: nurbsCurve transform node
    :type curve_item: pm.nt.Transform
    :param store_shape_name: True for storing the shape name as well
    :type store_shape_name: bool
    :param suffix: optional curve item suffix
    :type suffix: str
    :param return_transform_name: set to True to return a dict with
    transforms name as the key. Defaults to False.
    :type return_transform_name: bool
    :return:
    :rtype:
    :raises:
        ValueError: if given curve_item does not exist.
    """
    if not pm.objExists(curve_item):
        raise ValueError("Expected a curve_item, got '{curve_item}'.")

    # Get curve_item shapes
    # shapes = mc.listRelatives(curve_item, shapes=True, fullPath=True)
    shapes = curve_item.getShapes(type='nurbsCurve')

    if not shapes:
        raise RuntimeError(f"Given curve_item '{curve_item}' has no shape of "
                           f"type 'nurbsCurve'")
    LOGGER.debug('shapes:')
    for shape in shapes:
        LOGGER.debug(f'{SPACE}- {shape}')
    # --------------------------------------------------------------------------

    shape_dicts = []
    for shape in shapes:
        LOGGER.info(f'shape: {shape}')
        # Get shape's CVs -----------------------------------------------------
        LOGGER.debug(f'{SPACE * 2}Get shape_cvs...')
        shape_cvs = pm.ls(f'{shape}.cv[*]', sn=True, fl=True)
        LOGGER.debug(f'{SPACE * 3}shape_cvs:')
        for shape_cv in shape_cvs:
            LOGGER.debug(f'{SPACE * 4}- {shape_cv}')
        # ----------------------------------------------------------------------

        # Get shape's form ----------------------------------------------------
        LOGGER.debug(f'{SPACE * 2}Get periodic state...')
        form = pm.getAttr(f'{shape}.form')
        LOGGER.debug(f'{SPACE * 3}form: {form}')

        periodic = True if form else False
        LOGGER.debug(f'{SPACE * 3}periodic: {periodic}')
        # ----------------------------------------------------------------------

        # Get shape's degree --------------------------------------------------
        LOGGER.debug(f'{SPACE * 2}Get degree...')
        # degree = shape.d.get()
        degree = pm.getAttr(f'{shape}.degree')
        LOGGER.debug(f'{SPACE * 3}degree: {degree}')
        # ----------------------------------------------------------------------

        shape_dict = get_shape_dict_from_items(shape_cvs, periodic=periodic,
                                               degree=degree)

        # Build name ----------------------------------------------------------
        if store_shape_name:
            shape_dict[str('name')] = f'{shape}_{suffix}'
        shape_dict['overrideColor'] = shape.overrideColor.get()
        # ----------------------------------------------------------------------

        shape_dicts.append(shape_dict)

    if return_transform_name:
        return {curve_item.nodeName(): shape_dicts}
    else:
        return shape_dicts


def get_curve_script_from_items(
        items,
        suffix='scripted',
        degree=1,
        periodic=False,
        store_shape_name=False):
    """
    Get Curve Script From Items.

    Return a list of dictionaries to pass as arguments to recreate the same
    shape(s) as the given curve_item.
    """
    # Check if given curve_item exists
    for item in items:
        if not pm.objExists(item):
            LOGGER.error("Given item '{}' does not exist".format(item))
            return None
    # --------------------------------------------------------------------------

    LOGGER.debug('items:')
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
    shape_dict = get_shape_dict_from_items(
        items, periodic=periodic, degree=degree, ws=True)

    # Build name ----------------------------------------------------------
    name = '_'.join((items[0], suffix))
    if store_shape_name:
        shape_dict[str('name')] = name
    # ----------------------------------------------------------------------

    return {name: [shape_dict, ]}


def get_curve_dict_from_transforms(transforms, periodic=False):
    """
    Get a dict with point coordinates and right amount of knots to create a
    new Maya nurbsCurve.
    :param transforms: transforms to build curve from (1 transform per curve
    point)
    :type transforms: list
    :param periodic: True for closed curve, False for open curve (default is
    False).
    :type periodic: bool
    :return: Maya curve creation dict based on given guides and
    self.periodic state
    :rtype: dict
    """
    curve_dict = {}
    # wrap xform output into a tuple to be able to run set in the entire
    # list afterwards
    curve_points = [tuple(pm.xform(transform, q=True, ws=True, t=True))
                    for transform in transforms]
    if periodic:
        different_coordinates = set(curve_points)
        different_coordinates_amount = len(different_coordinates)
        if different_coordinates_amount < 2:
            raise ValueError(
                'Expected at least two different point coordinates for '
                'periodicity, got {}'.format(different_coordinates_amount))
        # append first curve point again for periodicity
        curve_points.append(curve_points[0])
        curve_dict['k'] = [i for i in range(len(curve_points))]
    curve_dict['p'] = curve_points

    return curve_dict


def get_curve_scripts(items):
    """Get Curve Scripts from Items."""
    LOGGER.debug('Getting curve scripts from items...')
    curve_scripts = {}
    for item in items:
        LOGGER.debug('{}- {}'.format(SPACE, item))
        curve_script = get_curve_script(item, return_transform_name=True)
        LOGGER.debug('{}curve_script: {}'.format(SPACE * 2, curve_script))
        curve_scripts.update(curve_script)

    LOGGER.debug('curve_scripts: {}'.format(curve_scripts))
    return curve_scripts


def generate_test_curves():
    """Create test curves."""
    # This command creates a curve with five control vertices,
    # with a knot vector. Notice that there must be
    # (number of CVs + degree - 1) knots and that the knot
    # vector must be non-decreasing.
    mc.curve(
        p=[(0, 0, 0), (3, 5, 6), (5, 6, 7), (9, 9, 9), (12, 10, 2)],
        k=[0, 0, 0, 1, 2, 2, 2])

    # This command creates a closed (or "periodic") curve with
    # four distinct CVs. You must specify a knot vector when the
    # "-per" flag is used. Notice that the first "degree" points
    # are the same as the last "degree" points (ie. the first three
    # points are the same as the last three points). Notice also
    # that the knot spacing between the first "degree" knots must
    # be the same as the spacing between the last "degree" knots
    # (ie. the space between the 1st and 2nd knots is the same as
    # the space between the 7th and 8th knots, and the space between
    # the 2nd and 3rd knots is the same as the space between the
    # 8th and 9th knots). There must be space between the first
    # "degree" knots, unlike the previous example, where the first
    # "degree" knots are the same.
    mc.curve(
        per=True,
        p=[
            (0, 0, 0), (3, 5, 6), (5, 6, 7), (9, 9, 9), (0, 0, 0), (3, 5, 6),
            (5, 6, 7)],
        k=[-2, -1, 0, 1, 2, 3, 4, 5, 6]
    )
