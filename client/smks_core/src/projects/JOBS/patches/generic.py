# Standard Libraries
import os
from pathlib import Path

# Maya
from maya import cmds
from maya.internal.common.ae.matrix_fields import IDENTITY

# Pymel
from pymel import core as pm

# Core
from smks_core.src.smks_utils.logging import LOGGER
from smks_core.src.smks_utils.files import get_latest_file_path_from_directory

# Core - Pipe
from smks_core.src.pipe.enums import FilExtension

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.constants import XFORM_ATTRIBUTES
from smks_core.src.maya.core.nodes.attributes.lock_utils import lock_attributes
from smks_core.src.maya.rigging.reset_attributes import store_reset_data

# Core - Projects
from smks_core.src.projects.JOBS.patches.config import POSITION_ANIM

# Core - Pymel
from smks_core.src.pymel.core.nodes.dag.xforms.utils import set_limits
from smks_core.src.pymel.core.nodes.attributes.utils import set_enum_dv


try:
    from pymonk.src.controllers.view_controllers import pymonk_view_controller
except Exception as e:
    LOGGER.error(str(e))
    pymonk_view_controller = None


def constrain_facial(namespace=None, core_name='facial_anim_grp'):
    if namespace is None:
        namespace = ''
    facial_main = f'{namespace}{core_name}'
    LOGGER.info('running constrain_facial...')
    cmds.xform(facial_main, ws=True, m=IDENTITY)
    args = ('head_1_anim', facial_main)
    kwargs = {'mo': True}
    pm.parentConstraint(*args, **kwargs)
    pm.scaleConstraint(*args, **kwargs)


def connect_global_scale_into_item_scales(item):
    global_scale_grp = pm.PyNode('global_scale_grp')
    global_scale_grp.sy.connect(item.sx)
    global_scale_grp.sy.connect(item.sy)
    global_scale_grp.sy.connect(item.sz)


def patch_jaw():
    LOGGER.info('Running patch_jaw...')
    nulls = pm.ls('tongue_1_null', 'lowerteeth_1_null')
    LOGGER.info(f'nulls: {nulls}')
    rivets = pm.ls('jaw_rivet')
    LOGGER.info(f'rivets: {rivets}')
    assert len(nulls) == 2, f'Expected 2 nulls, got: {nulls}.'
    assert len(rivets) == 1, f'Expected exactly 1 rivet, got: {rivets}.'
    rivet = rivets[0]
    connect_global_scale_into_item_scales(rivet)
    for null in nulls:
        LOGGER.info(f'parentConstraining: {rivet} -> {null}')
        pm.parentConstraint(rivet, null, mo=True)
        pm.scaleConstraint(rivet, null)

def patch_rivet(name):
    LOGGER.info('Running patch_upper_teeth...')
    nulls = pm.ls(f'{name}_1_null')
    LOGGER.info(f'nulls: {nulls}')
    rivets = pm.ls(f'{name}_rivet')
    LOGGER.info(f'rivets: {rivets}')
    assert len(nulls) == 1, f'Expected exactly 1 null, got: {nulls}.'
    assert len(rivets) == 1, f'Expected exactly 1 rivet, got: {rivets}.'
    null = nulls[0]
    rivet = rivets[0]
    LOGGER.info(f'parentConstraining: {rivet} -> {null}')
    connect_global_scale_into_item_scales(rivet)
    pm.parentConstraint(rivet, null, mo=True)
    pm.scaleConstraint(rivet, null)


def patch_upper_teeth():
    patch_rivet('upperteeth')


def patch_mustache():
    patch_rivet('mustache')


def patch_bracelet():
    LOGGER.info('Running patch_bracelet...')
    nulls = pm.ls(f'accessory015_1_null')
    LOGGER.info(f'nulls: {nulls}')
    rivets = pm.ls(f'r_bracelet_rivet')
    LOGGER.info(f'rivets: {rivets}')
    assert len(nulls) == 1, f'Expected exactly 1 null, got: {nulls}.'
    assert len(rivets) == 1, f'Expected exactly 1 rivet, got: {rivets}.'
    null = nulls[0]
    rivet = rivets[0]
    LOGGER.info(f'parentConstraining: {rivet} -> {null}')
    connect_global_scale_into_item_scales(rivet)
    pm.parentConstraint(rivet, null, mo=True)
    pm.scaleConstraint(rivet, null)

def patch_accessory007(core_name: str='_accessory007_cuff_', sides='lr'):
    LOGGER.info('Running patch_accessory007...')
    for side in sides:
        rivet = pm.ls(f'{side}{core_name}rivet')[0]
        LOGGER.info(f'rivet: {rivet}')
        null = f'{side}{core_name}main_1_null'
        LOGGER.info(f'null: {null}')
        connect_global_scale_into_item_scales(rivet)
        args = (rivet, null)
        LOGGER.info(f'constraining {args}...')
        pm.parentConstraint(*args, mo=True)
        pm.scaleConstraint(*args, mo=True)

def patch_accessory021():
    LOGGER.info('Running patch_accessory021...')
    rivet = pm.ls("accessory021_rivet")[0]
    LOGGER.info(f'rivet: {rivet}')
    null = "accessory021_1_null"
    LOGGER.info(f'null: {null}')
    connect_global_scale_into_item_scales(rivet)
    LOGGER.info(f'parentConstraining: {rivet} -> {null}')
    pm.parentConstraint(rivet, null, mo=True)
    pm.scaleConstraint(rivet, null)

def patch_serviette_serveur():
    LOGGER.info('Running patch_serviette_serveur...')
    parent = "l_arm_bend2_follower_1_skin"
    LOGGER.info(f'parent: {parent}')
    null = "servietteserveur001_main_1_null"
    LOGGER.info(f'null: {null}')
    LOGGER.info(f'parentConstraining: {parent} -> {null}')
    pm.parentConstraint(parent, null, mo=True)
    pm.scaleConstraint(parent, null)


def patch_shirt_offset():
    LOGGER.info('Running patch_shirt_offset...')
    grps = pm.ls('facial:shirt_skin_offset_anim_grp')
    chests = pm.ls('chest_1_anim')
    assert len(grps) == 1, f'Expected exactly 1 grp, got: {grps}.'
    assert len(chests) == 1, f'Expected exactly 1 chest, got: {chests}.'
    grp = grps[0]
    chest = chests[0]
    LOGGER.info(f'parenting: {grp} -> {chest}')
    pm.parent(grp, chest)


def unlock_rig_root_grp():
    pm.lockNode('rig_root_grp', l=False)


def auto_animate():
    directory_path = os.path.join('M:', os.path.sep, 'KABARET_PROJECTS',
                                  'JOBS', 'ASSETS', 'CHARS', 'generic02',
                                  'sources', 'Rig', 'calisthenics')
    file_path = get_latest_file_path_from_directory(directory_path,
                                                    FilExtension.DKANIM)
    LOGGER.info(f'file_path: {file_path}')
    import_dk_anim(file_path)


def patch_dvs(dv_dict):
    LOGGER.info('Setting default_values...')
    for name, limb in dv_dict.items():
        LOGGER.info(f'- name: {name}, limb: {limb}')
        for side in 'lr':
            LOGGER.info(f'- side: {side}')
            set_enum_dv(f'{side}_{name}_anim.parent_leader', search=limb)


def limit_ik_limbs():
    settings = (('hand_clavicle', 'r', ((), (0, 0), (0, 0))),
                # ('hip', 'r', ((), (0, 0), ()))
                )
    for limb_type, channel, limb_settings in settings:
        for side in 'lr':
            # item = f'{side}_{limb_type}_1_ik'
            item = f'{side}_{limb_type}_ik_connected_null'
            set_limits(item, channel, limb_settings)


def patch_eyes(facial_eye_anim_grp_name='eye_anim_grp'):
    for side in 'lr':
        eye_anim = pm.PyNode(f'{side}_eye_1_anim')
        facial_eye_anim_grp = f'facial:{side}_{facial_eye_anim_grp_name}'

        # duplicate = pm.duplicate(eye_anim, po=True)[0]
        # pm.parentConstraint(duplicate, facial_eye_anim_grp, mo=True)
        # pm.scaleConstraint(duplicate, facial_eye_anim_grp, mo=True)

        pm.parent(facial_eye_anim_grp, eye_anim)

        xform_attrs = list(XFORM_ATTRIBUTES)
        lock_attributes([f'{eye_anim}.{a}' for a in xform_attrs], lock=True)

        # lock_attributes([f'{duplicate}.{a}' for a in xform_attrs], lock=True)

        for shape in eye_anim.getShapes():
            # eye_anim.visibility.set(lock=False)
            shape.visibility.set(False)


def patch_rig_compound_grp():
    """
    Connect position_anim.geometry_visibility attribute into
    rig_compound_grp.visibility attribute.
    """
    position_anim = pm.PyNode(POSITION_ANIM)
    rig_compound_grp = pm.PyNode('rig_compound_grp')
    position_anim.geometry_visibility.connect(rig_compound_grp.v)


def import_dk_anim(file_path: Path):
    LOGGER.info(f'importing dk anim data from file path: {file_path}...')
    import pymel.core as pm
    dk_anim_source_path = get_dk_anim_path()
    pm.mel.source(dk_anim_source_path)
    pm.mel.dkAnimErwin()  # run the interface to initialize global variables

    all_asset_controllers = pm.ls('*_anim', type='transform')
    pm.select(all_asset_controllers, r=True)

    explicit_node_path = False
    # maya_path = file_path.replace('\\', '/')
    pm.mel.dk_animRead_progress(file_path, explicit_node_path)
    LOGGER.info(f'dkAnim data imported.')


def get_dk_anim_path():
    import os
    from maya_tools.src.tools.concrete.anim import _dk_anim_tool
    path = _dk_anim_tool.__file__
    print(path)
    dirname = os.path.dirname(path)
    print(f'dirname: {dirname}')
    mel_path = os.path.join(dirname, 'dkAnimErwin.mel')
    return mel_path.replace('\\', '/')


def set_paws_to_ik():
    settings = {'clavicle_switch_anim': ('ik', 1), }
    for core_name, reset_data in settings.items():
        for side in 'lr':
            switch_anim = f'{side}_{core_name}'
            LOGGER.info(f'reset_data: {reset_data}')
            attr, value = reset_data
            store_reset_data(switch_anim, {attr: value})
            cmds.setAttr(f'{switch_anim}.{attr}', value)

def unlock_lineup_size():
    LOGGER.info('Unlocking lineup size...')
    pm.setAttr(f'position_anim.lineupSize', lock=False)

def patch_generic(namespace='facial:'):
    LOGGER.info('Running patch_generic...')
    constrain_facial(namespace=namespace)
    patch_jaw()
    patch_upper_teeth()
    patch_mustache()
    patch_bracelet()
    patch_accessory007()
    patch_accessory021()
    patch_serviette_serveur()
    patch_shirt_offset()
    unlock_rig_root_grp()
    unlock_lineup_size()
    dv_dict = {'arm_pv': 'fly',
               'hand_ik': 'fly',
               'leg_pv': 'foot',
               'foot_ik': 'traj'}
    patch_dvs(dv_dict)
    # limit_ik_limbs()
    patch_eyes()
    patch_rig_compound_grp()
    auto_animate()
    LOGGER.info('patch_generic done.')


def patch_dog001(namespace='facial:'):
    LOGGER.info('Running patch_dog001...')
    constrain_facial(namespace=namespace)
    LOGGER.info('constrain_facial done')
    patch_jaw()
    LOGGER.info('patch_jaw done')
    patch_upper_teeth()
    LOGGER.info('patch_upper_teeth done')
    unlock_rig_root_grp()
    LOGGER.info('unlock_rig_root_grp done')
    dv_dict = {'arm_pv': 'traj',
               'hand_ik': 'traj',
               'leg_pv': 'traj',
               'foot_ik': 'traj'}
    patch_dvs(dv_dict)
    LOGGER.info('patch_dvs done')
    set_paws_to_ik()
    LOGGER.info('set_paws_to_ik done')
    patch_eyes(facial_eye_anim_grp_name='eye_center_anim_null')
    LOGGER.info('patch_eyes done')


if pymonk_view_controller and __name__ == pymonk_view_controller.__name__:
    LOGGER.info('__name__ == pymonk_view_controller.__name__')
    LOGGER.info('Executing run function...')
    LOGGER.info(f'patch_generic: {patch_generic}')
    patch_generic()
