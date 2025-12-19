# Maya
from maya import cmds

# Pymel
from pymel.core import PyNode

# Core - Utils
from smks_core.src.smks_utils.logging.utils import get_
from smks_core.src.smks_utils.logging import LOGGER

# Core - Maya
from smks_core.src.maya.core.nodes.attributes.attribute_types import DoubleAttr
from smks_core.src.maya.core.nodes.attributes.connection_utils import connect_attributes
from smks_core.src.maya.rigging.utils import add_cancel_null

# Core - Pymel
from smks_core.src.pymel.core.nodes.attributes.utils import add_model_attribute


def _parent_and_scale_constrain_items(*items: str):
    cmds.parentConstraint(*items, mo=True)
    cmds.scaleConstraint(*items)


def _constrain_facial_null():
    LOGGER.info('Constraining facial null...')
    _parent_and_scale_constrain_items('head_1_anim',
                                      'head_1_anim_constraint_null')


def _constrain_riveted_anims():
    """
    """
    LOGGER.info('Constraining riveted anims...')
    parent_settings = {
        # Police Badge
        'police_badge_1_null_rivet_geo_rivet': 'police_badge_1_null',
        # Belt
        'belt_front_rivet': 'belt_front_1_null',
        'belt_back_rivet': 'belt_back_1_null',
        'l_belt_rivet': 'l_belt_1_null',
        'r_belt_rivet': 'r_belt_1_null',

        'jacket_button4_rivet': 'jacket_button4_1_null',
        'jacket_button3_rivet': 'jacket_button3_1_null',
        'jacket_button2_rivet': 'jacket_button2_1_null',
        'jacket_button1_rivet': 'jacket_button1_1_null',
        'l_jacket_pocket_button_rivet': 'l_jacket_pocket_button_1_null',
        'r_jacket_pocket_button_rivet': 'r_jacket_pocket_button_1_null',
    }

    for rivet, null in parent_settings.items():
        LOGGER.info(f'{get_(1)}Parent Constraining rivet>null: {rivet} > '
                    f'{null}')
        cmds.parentConstraint(rivet, null, mo=True)

    point_settings = {
        # Lips
        'l_upperlip_out_1_null': 'l_upperlip_out_rivet',
        'l_upperlip_mid_1_null': 'l_upperlip_mid_rivet',
        'l_upperlip_in_1_null': 'l_upperlip_in_rivet',
        'r_upperlip_out_1_null': 'r_upperlip_out_rivet',
        'r_upperlip_mid_1_null': 'r_upperlip_mid_rivet',
        'r_upperlip_in_1_null': 'r_upperlip_in_rivet',
        'l_lowerlip_in_1_null': 'l_lowerlip_in_rivet',
        'l_lowerlip_mid_1_null': 'l_lowerlip_mid_rivet',
        'l_lowerlip_out_1_null': 'l_lowerlip_out_rivet',
        'r_lowerlip_in_1_null': 'r_lowerlip_in_rivet',
        'r_lowerlip_mid_1_null': 'r_lowerlip_mid_rivet',
        'r_lowerlip_out_1_null': 'r_lowerlip_out_rivet',
        # Corners
        'l_corner_1_null': 'l_corner_rivet',
        'l_corner_null': 'l_corner_rivet',
        'r_corner_1_null': 'r_corner_rivet',
        'r_corner_null': 'r_corner_rivet',
        # Mustache
        'l_mustache_corner_1_null': 'l_mustache_corner_rivet',
        'l_mustache_up_1_null': 'l_mustache_up_rivet',
        'l_mustache_down_1_null': 'l_mustache_down_rivet',
        'mustache_up_1_null': 'mustache_up_rivet',
        'mustache_down_1_null': 'mustache_down_rivet',
        'r_mustache_corner_1_null': 'r_mustache_corner_rivet',
        'r_mustache_up_1_null': 'r_mustache_up_rivet',
        'r_mustache_down_1_null': 'r_mustache_down_rivet',
    }
    for null, rivet in point_settings.items():
        LOGGER.info(f'{get_(1)}Parent Constraining rivet>null: {rivet} > '
                    f'{null}')
        cmds.pointConstraint(rivet, null, mo=True)
        anims = [_ for _ in cmds.listRelatives(null, c=True, type='transform')
                 if not cmds.ls(_, type='constraint')]
        if not len(anims) == 1:
            raise RuntimeError(f'Expected exactly one transform child, got: '
                               f'{anims}')
        anim = PyNode(anims[0])
        add_cancel_null(anim)


def _set_lod():
    lod1 = ['nose*_anim',]
    lod2 = ['skull_*_1_anim',
            '?_cheek*_anim',
            '?_cheekbone_*_anim',
            '?_uppereyelid_crease_*_anim',
            '?_dark*circle_*_anim',
            '?_*lip_*_1_anim',
            '?_corner_1_anim',
            '*mustache*anim',
            '?_*_bend?_*_tangent_anim',
            ]
    lod3 = ['?_nostril*_anim',
            '?_shoulder_badge*_anim',
            '*belt*_anim',
            ]

    for i, anims in enumerate([lod1, lod2, lod3]):
        level = i + 1
        if not anims:
            continue


        shapes = cmds.listRelatives(anims, s=True)
        if not shapes:
            continue

        LOGGER.info(f'Setting Level of detail: {level} on {len(shapes)}...')
        for shape in shapes:
            cmds.connectAttr(
                    f'level_of_detail_grp.level_of_detail_{level}',
                    f'{shape}.lodVisibility', f=True)


def _disconnect_inv_scale():
    """
    Disconnect some joint inverse scale connexions to propagate scale properly.
    """
    tuples = [
        ('nose_1_skin', 'l_nostril_1_skin'),
        ('nose_1_skin', 'r_nostril_1_skin'),
        # ('head_1_skin', 'jaw_fix_skin'),  # deprecated
        # ('head_1_skin', 'jaw_1_skin'),
        ('squint_1_skin', 'l_eye_socket_1_skin'),
        ('squint_1_skin', 'r_eye_socket_1_skin'),
        ('l_eye_socket_1_skin', 'l_uppereyelid_1_skin'),
        ('r_eye_socket_1_skin', 'r_uppereyelid_1_skin'),
        ('l_eye_socket_1_skin', 'l_lowereyelid_1_skin'),
        ('r_eye_socket_1_skin', 'r_lowereyelid_1_skin'),
    ]
    for source, dest in tuples:
        source_attr = f'{source}.scale'
        dest_attr = f'{dest}.inverseScale'
        LOGGER.info(f'Disconnecting: {source_attr} -/ /-> {dest_attr}')
        cmds.disconnectAttr(source_attr, dest_attr)


def _connect_lips_transform_nulls():
    """
    Connect
    ('l_upperlip_in_0_fk_orig_leader_null', 'l_upperlip_in_0_fk_orig_null'),
    ('r_upperlip_in_0_fk_orig_leader_null', 'r_upperlip_in_0_fk_orig_null'),
    ('l_lowerlip_in_0_fk_orig_leader_null', 'l_lowerlip_in_0_fk_orig_null'),
    ('r_lowerlip_in_0_fk_orig_leader_null', 'r_lowerlip_in_0_fk_orig_null'),

    Returns:
    """
    for side in 'lr':
        for lip in ('upper', 'lower'):
            radical = 'lip_in_0_fk_orig_'
            leader_null = f'{side}_{lip}{radical}leader_null'
            null = f'{side}_{lip}{radical}null'
            for channel in 'trs':
                source_attr = f'{leader_null}.{channel}'
                dest_attr = f'{null}.{channel}'
                LOGGER.info(f'Connecting: {source_attr} --> {dest_attr}')
                cmds.connectAttr(source_attr, dest_attr)


def _connect_lips_attributes():
    for lip in ('upp', 'low'):
        anim = f'{lip}erlip_1_anim'
        roll_attr_model = DoubleAttr('roll', min_value=-10, max_value=10, dv=0,
                                     keyable=True)
        attr = add_model_attribute(anim, roll_attr_model)
        connect_attributes(attr, f'{lip}erlip_ctrl.roll')

        puff_attr_model = DoubleAttr('puff', min_value=-10, max_value=10, dv=0,
                                     keyable=True)
        attr = add_model_attribute(anim, puff_attr_model)
        connect_attributes(attr, f'{lip}erlip_ctrl.puff')


def _fix_spine_pelvis_connection():
    """
    To clean in Builder
    Returns:
    """
    cmds.parent('spine_0_null', 'cog_1_anim')
    cmds.select(clear=True)
    cmds.delete('spine_bend_belt_null_parentConstraint1')
    cmds.refresh()
    cmds.parentConstraint('pelvis_1_anim',  'spine_bend_belt_null', mo=True)


def fix_jaw_squash():
    """Unused"""
    cmds.parent('jaw_1_skin', 'jaw_fix_skin')
    cmds.select(clear=True)
    cmds.delete('jaw_1_skin_parentConstraint1')
    cmds.parentConstraint('jaw_1_anim', 'jaw_fix_skin', mo=False)


def fix_pin_elbow():
    """
    Function that fixes the wrong connection of shoulder instead of hand_ik,
    to calculate the pin distance of the forearm and thus the scale of the
    ik forearm joint.
    To run manually until it's fixed in the Rig Builders
    """
    for side in 'lr':
        cmds.connectAttr(f'{side}_hand_ik_anim.worldMatrix[0]',
                         f'{side}_arm_length1_dist.inMatrix1', f=True)


def patch_beau():
    LOGGER.info('Running patch_beau()...')
    _constrain_facial_null()
    _constrain_riveted_anims()
    _fix_spine_pelvis_connection()
    _set_lod()
    _disconnect_inv_scale()
    # _connect_lips_transform_nulls()
    _connect_lips_attributes()
