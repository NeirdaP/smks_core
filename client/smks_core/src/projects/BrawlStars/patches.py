# Maya
from maya import cmds

# Pymel
import pymel.core as pm

# Core - Logging
from smks_core.src.smks_utils.logging.constants import SPACE
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.decorators import undoable
from smks_core.src.maya.naming_conventions.constants import (
    DEFAULT_NAMING_CONVENTION)

# Core - Maya - Nodes
from smks_core.src.maya.core.nodes.constraints.utils import remove_constraints
from smks_core.src.maya.core.nodes.dag.utils import set_dag_nod_shape_color
from smks_core.src.pymel.core.utils import (create_controller,
                                            get_dimensions)
from smks_core.src.pymel.core.nodes.dag.dag_node_utils import dag_node
from smks_core.src.pymel.core.nodes.dg.utils import dg_node
from smks_core.src.pymel.core.deformer_utils import add_non_linear
from smks_core.src.maya.core.nodes.dg.deformers.non_linears.get import (
    get_deformer_from_handle)
from smks_core.src.maya.core.nodes.dag.shapes.enums import MayaShapeType
from smks_core.src.pymel.core.nodes.dag.xforms.joints import set_draw_style
from smks_core.src.maya.core.nodes.rigging_enums import RigDagType
from smks_core.src.maya.core.nodes.dag.transforms.enums import MayaXform
from smks_core.src.maya.core.nodes.dg import MayaDgType
# Core - Maya - Rigging
from smks_core.src.pymel.core.rivet_utils import create_rivet
from smks_core.src.pymel.core.squash_rig_builder import create_squash
from smks_core.src.maya.rigging.volume_preservation import (
    get_stretch_ratio_attr, add_volume_preservation)

# Core - Projects
from smks_core.src.projects.BrawlStars.hook import side


def insert_child_null(item, name, transform_ref=None):
    """
    Create and return a scale_null which is child or given face_anim_root_name
    """
    # head_controller = 'head'
    item_homonyms = cmds.ls(item)
    if not item_homonyms:
        LOGGER.error('No item named {} could be found.'.format(item))
    elif len(item_homonyms) > 1:
        LOGGER.error('More than 1 item named {} has been found'.format(item))
    else:
        item = item_homonyms[0]
        children = cmds.listRelatives(item, c=True)
        child_null = dag_node(name, transform_type=MayaXform.TRANSFORM)

        cmds.parent(child_null, item, r=True)
        if transform_ref:
            pm.xform(child_null, ws=True, t=pm.xform(
                transform_ref, q=True, ws=True, t=True))
        cmds.parent(children, child_null)
    return child_null


def resize_character():
    # Resize Character to scale 10
    super_root_name = 'superROOT'
    LOGGER.info('Looking for {}...'.format(super_root_name))
    if not cmds.objExists(super_root_name):
        LOGGER.error('no {} item could be found'.format(super_root_name))
    else:
        LOGGER.info('Resizing character to scale 10...')
        super_root = super_root_name
        cmds.setAttr('{}.globalScale'.format(super_root), 10)


def lamp_patch():
    super_root = pm.PyNode('superROOT')
    anim_nulls = pm.ls('face_center_loc', 'face_up_loc', '*anim_null*')
    for anim_null in anim_nulls:
        curve_null = None
        for child in pm.listRelatives(anim_null, type='transform', c=True):
            if 'curve_null' in str(child):
                curve_null = child
        # if curve_null is None:
        #     LOGGER.warning('No curve_null could be found for {}.'.format(
        #         anim_null))
        for channel in 'trs':
            md = dg_node(MayaDgType.MULTIPLY_DIVIDE,
                         f'{anim_null}_{channel}_md')
            if channel == 's':
                md.input1.set(1, 1, 1)
            else:
                md.input1.set(
                    pm.xform(anim_null, q=True, r=True, **{
                        't': channel == 't',
                        'ro': channel == 'r',
                        's': channel == 's'}))
            for axis in 'XYZ':
                pm.connectAttr(
                    super_root.globalScale, '{}.input2{}'.format(md, axis))
            if channel == 's' and curve_null:
                pm.connectAttr(md.output, '{}.{}'.format(curve_null, channel))
            else:
                pm.connectAttr(md.output, '{}.{}'.format(anim_null, channel))


def create_squash_controller(height,
                             naming_convention=DEFAULT_NAMING_CONVENTION):
    squash_anim = create_controller('Sphere', name='body_squash', suffix=None,
                                    direction=(0, 1, 0),
                                    scale=(height * .5,) * 3,
                                    naming_convention=naming_convention)
    for shape in squash_anim.getShapes():
        pm.select('{}.cv[*]'.format(shape), r=True)
        pm.move((0, height * .5, 0), r=True, os=True, wd=True)
        pm.select(clear=True)
    LOGGER.info('squash_anim: {}'.format(squash_anim))
    return squash_anim


def create_body_squash(geometries):
    """
    Create a body squash non-linear deformer on given geoetries, place it at
    the center of the grid and return its handle
    """
    width, height, depth = get_dimensions(geometries)
    squash_anim = create_squash_controller(height)

    body_squash_handle = add_non_linear(geometries, 'squash',
                                        name='body_squash',
                                        controller=squash_anim, custom_name='',
                                        remove_list=[])
    pm.xform(body_squash_handle, ws=True, t=[0, 0, 0])
    pm.parent(body_squash_handle, squash_anim)
    set_dag_nod_shape_color(squash_anim, 'orange')
    LOGGER.info('body_squash_handle: {}'.format(body_squash_handle))

    body_squash = get_deformer_from_handle(body_squash_handle)
    LOGGER.info('body_squash: {}'.format(body_squash))
    squash_anim.lowBound.set(0)
    squash_anim.highBound.set(2)

    # pm.deformer(body_squash, e=True, g=squash_anim)
    shapes = cmds.listRelatives(str(squash_anim), s=True)
    for shape in shapes:
        LOGGER.info('shape: {}'.format(shape))
        cmds.deformer('body_squash', e=True, g=shape)

    return squash_anim


def create_head_squash(rest_length, head_jnt='head_s'):
    head_jnt = pm.PyNode(head_jnt)
    head_squash_anim_null = create_squash(
        head_jnt, scale=[rest_length, ] * 3)
    pm.showHidden(head_jnt, above=True)
    set_draw_style(cmds.ls(type='joint'), 2)
    return head_squash_anim_null


def create_facial_squash(edges, squash_null, squash_system_grp,
                         test_sphere=False,
                         naming_convention=DEFAULT_NAMING_CONVENTION):
    """Create a facial squash system base on distance between rivets"""
    curves = []
    LOGGER.info('Creating curves from edges...')
    base_name = 'head_squash'
    for i, edge in enumerate(edges):
        curve, curve_node = pm.polyToCurve(
            edge, form=2, degree=1, conformToSmoothMeshPreview=1,
            n=naming_convention.compute_name(f'{base_name}_{i + 1}',
                                             MayaShapeType.NURBS_CURVE))
        curves.append(curve)
    LOGGER.info(f'{SPACE}curves: {curves}')

    loft, loft_node = pm.loft(curves, n=naming_convention.compute_name(
        base_name, MayaDgType.LOFT))
    LOGGER.info(f'{SPACE}loft: {loft}')
    LOGGER.info(f'{SPACE}loft_node: {loft_node}')

    loft_shape = loft.getShapes()[0]
    LOGGER.info(f'{SPACE}loft_shape: {loft_shape}')

    cfsi = dg_node(MayaDgType.CURVE_FROM_SURFACE_ISO, f'{base_name}_cfsi')
    cfsi.isoparmValue.set(0.5)
    pm.connectAttr(loft_shape.worldSpace[0], cfsi.inputSurface)

    curve_info = dg_node(MayaDgType.CURVE_INFO, f'{base_name}_ci')
    pm.connectAttr(cfsi.outputCurve, curve_info.inputCurve)

    # rest_value = curve_info.arcLength.get()
    stretch_ratio_attr = get_stretch_ratio_attr(
            input_attr=curve_info.arcLength, base_name=base_name,
            global_scale_attr=pm.PyNode('superROOT.globalScale'))

    mass_comp_attr = add_volume_preservation(
            stretch_ratio_attr=stretch_ratio_attr, core_name=base_name,
            side=side)
    LOGGER.info('{}mass_comp_attr: {}'.format(SPACE, mass_comp_attr))

    pm.parent(curves, loft, squash_system_grp)
    if test_sphere:
        sphere, sphere_node = pm.sphere(
                n=naming_convention.compute_name(f'{base_name}_test_sphere',
                                                 MayaShapeType.NURBS_SURFACE))
        pm.connectAttr(stretch_ratio_attr, sphere.scaleX)
        pm.connectAttr(mass_comp_attr, sphere.scaleY)
        pm.connectAttr(stretch_ratio_attr, sphere.scaleZ)

        pm.xform(sphere, ws=True,
                 t=[pm.xform(edges[0], q=True, ws=True, t=True)[1],
                    pm.xform(edges[0], q=True, ws=True, t=True)[1], 0])
        pm.parent(sphere, squash_system_grp)
        LOGGER.info(f'{SPACE}sphere: {sphere}')

    pm.connectAttr(stretch_ratio_attr, squash_null.scaleX)
    pm.connectAttr(mass_comp_attr, squash_null.scaleY)
    pm.connectAttr(stretch_ratio_attr, squash_null.scaleZ)

    return curve_info.arcLength.get()


@undoable
def squash_patch(geometries, edges, face_root='face_anim_root',
                 anim_root='ROOT', apply_patch=True,
                 naming_convention=DEFAULT_NAMING_CONVENTION):
    LOGGER.info('Applying Squash patch...')
    squash_system_grp = dag_node(
            naming_convention.compute_name('squash_system', RigDagType.GROUP),
            transform_type=MayaXform.TRANSFORM)

    head_rivet = create_rivet(edges, name='head')
    pm.parent(head_rivet, squash_system_grp)

    squash_anim = create_body_squash(geometries)
    face_squash_null = insert_child_null(
        face_root, 'face_squash_null', transform_ref=head_rivet)
    face_squash_null = pm.PyNode(face_squash_null)
    rest_length = create_facial_squash(edges, face_squash_null,
                                       squash_system_grp, test_sphere=True,
                                       naming_convention=naming_convention)
    remove_constraints(face_root)
    pm.parentConstraint(head_rivet, face_root, mo=True)

    pm.parent(squash_anim, anim_root)

    create_head_squash(rest_length)
    pm.parent(squash_system_grp, 'root')
    squash_system_grp.visibility.set(False)

    if apply_patch:
        squash_scale_patch()


@undoable
def squash_scale_patch(
        stretch_ratio_attr='head_squash_mass_comp_md.output.outputX',
        mass_comp_attr='head_squash_inv_sqrt_md.output.outputX',
        squash_null='face_squash_null',
        squash_pivot_null='head_squash_pivot_null',
        head_rivet='head_rivet',
        head_ctrl='head',
        head_squash_null='head_squash_null',
        face_anim_root='face_anim_root',
        naming_convention=DEFAULT_NAMING_CONVENTION):

    LOGGER.info('Running squash_scale_patch...')
    stretch_ratio_attr = pm.PyNode(stretch_ratio_attr)
    mass_comp_attr = pm.PyNode(mass_comp_attr)
    squash_null = pm.PyNode(squash_null)
    squash_pivot_null = pm.PyNode(squash_pivot_null)
    head_rivet = pm.PyNode(head_rivet)
    head_ctrl = pm.PyNode(head_ctrl)
    head_squash_null = pm.PyNode(head_squash_null)
    face_anim_root = pm.PyNode(face_anim_root)

    # # Create squash_scale_md
    # squash_scale_md = pm.createNode(
    #     'multiplyDivide', n=naming_convention.get_name(
    #         'squash_scale', 'multiplyDivide'))
    # squash_scale_md.operation.set(1)
    # pm.connectAttr(stretch_ratio_attr, squash_scale_md.input1X)
    # pm.connectAttr(mass_comp_attr, squash_scale_md.input1Y)
    # pm.connectAttr(stretch_ratio_attr, squash_scale_md.input1Z)
    # pm.connectAttr(squash_pivot_null.s, squash_scale_md.input2)
    # pm.connectAttr(squash_scale_md.output, squash_null.scale)

    # Add pointConstraint
    pm.pointConstraint(head_rivet, squash_null)

    # Add sub_squash_null
    sub_squash_null = pm.duplicate(
        squash_null, po=True, n='face_sub_squash_null')[0]
    pm.parent(pm.listRelatives(squash_null, c=True, s=False), sub_squash_null)
    pm.parent(sub_squash_null, squash_null)

    pm.connectAttr(squash_pivot_null.s, sub_squash_null.s)

    # Break connections
    # joints = [
    #     'head_s',
    #     'ponytail_01_s',
    #     'ponytail_02_s',
    #     'ponytail_03_s',
    #     'hair_01_s1',
    # ]
    # for joint in joints:
    #     connections.break_connections('{}.s'.format(joint), silent=True)

    # Remove old constraint on face_anim_root
    pm.delete(pm.listRelatives(face_anim_root, type='constraint'))

    # Create appropriate constraints
    pm.parentConstraint(head_ctrl, head_squash_null, mo=True)
    pm.parentConstraint(head_ctrl, face_anim_root, mo=True)

    LOGGER.info('Squash Scale Patch completed.')
