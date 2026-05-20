import traceback

from maya import cmds
from pymel import core as pm
from pymel.core import PyNode

from smks_core.src.maya.core.decorators import undoable
from smks_core.src.pymel.core.nodes.constraint_utils import \
    get_incoming_constraints
from smks_core.src.maya.core.nodes.transform_utils import (set_world_matrix,
                                                           get_world_matrix)

from smks_core.src.pymel.core.nodes.dag.blendshape_utils import \
    add_input_blendshape


def connect_blendshapes():
    """
    Connect blendshapes with a bs_geo suffix into their corresponding _msh
    suffix geometries.
    :return:
    """
    try:
        bs_geos = pm.ls(sl=True)
        if not bs_geos:
            bs_geos = pm.ls('*_bs_geo')
        for bs_geo in bs_geos:
            msh_name = bs_geo.nodeName().replace('_bs_geo', '_msh')
            meshes = pm.ls(msh_name, r=True)
            assert len(meshes) == 1, f'Expected only one msh, found: {meshes}'
            msh = meshes[0]
            print(f'{bs_geo} -> {msh}')
            add_input_blendshape(bs_geo, msh, front_of_chain=True,
                                 prefix='', topology_check=True,
                                 naming_convention=None,
                                 blendshape_weight=1)
    except Exception:
        traceback.print_exc()


@undoable
def patch_dog_controllers():

    shape_offsets = [('l_ear_chain_anim_?Shape.cv[*]', (0, 8.070506, 0)),
                     ('r_ear_chain_anim_?Shape.cv[*]', (0, -8.070506, 0)),
                     ('tail_chain_anim_?Shape.cv[*]', (0, 10.097053, 0))]
    for shape_cvs, offset in shape_offsets:
        cmds.select(shape_cvs, r=True)
        cmds.move(*offset, r=True, os=True, wd=True)
        cmds.select(cl=True)

def postit_visibility():
    """
    from maya_tools.src.lib.py_tools.projects.JOBS.patches.shared import postit_visibility
    postit_visibility()
    Returns:

    """
    for shape in pm.ls('pr_postIt004_postIt*_mshShapeDeformed'):
        pm.select(f'{shape}.e[0]', f'{shape}.e[3:5]', f'{shape}.e[7:8]',
                  f'{shape}.e[10:11]', r=True)
        shape_xform = shape.getParent()
        crv_xform_name, node = pm.polyToCurve(form=2, degree=1,
                                              conformToSmoothMeshPreview=1,
                                              n=f'{shape_xform}_anim')
        crv_xform = pm.PyNode(crv_xform_name)
        crv_xform.getShape().lineWidth.set(2.5)
        print(crv_xform)
        pm.xform(cpc=True)
        pm.addAttr(crv_xform, at='bool', ln='geometry_visibility',
                   k=True, dv=True)

        print(shape_xform)
        pm.connectAttr(f'{crv_xform}.geometry_visibility', shape_xform.v)


def create_null_parent(node: PyNode, matrix_ref: PyNode=None,
                       extra_part=None):
    if extra_part is None:
        extra_part = ''

    if matrix_ref is None:
        matrix_ref = node
    matrix = get_world_matrix(matrix_ref)
    orig_null = pm.createNode('transform', n=f'{node}{extra_part}_null',
                                   parent=node.getParent())
    set_world_matrix(orig_null, matrix)
    pm.parent(node, orig_null)
    return orig_null


def  patch_serviette_serveur001():
    serviette_anim_null = pm.PyNode('servietteserveur001_main_1_null')
    serviette_skin_null = pm.PyNode('servietteserveur001_main_0_fk_fk_chain_connected_null')
    l_bend_skin = pm.PyNode('l_arm_bend2_follower_1_skin')
    r_bend_skin = pm.PyNode('r_arm_bend2_follower_1_skin')

    orig_null = create_null_parent(serviette_anim_null, extra_part='_orig')
    constraint_null = create_null_parent(orig_null, matrix_ref=l_bend_skin)

    serviette_anim_null.t.connect(serviette_skin_null.t)
    serviette_anim_null.r.connect(serviette_skin_null.r)
    serviette_anim_null.s.connect(serviette_skin_null.s)

    constraints = get_incoming_constraints(serviette_anim_null)
    pm.delete(constraints)
