import maya.cmds
import maya.mel
import traceback
import re

from smks_core.src.pipe.constants import MSH_GRP


# ============================================
#
# Load Vray Plugin
#
# ============================================
def loadVray(*args):
    print('-->loadVray')
    try:
        maya.cmds.loadPlugin('vrayformaya.mll', quiet=True)
        maya.cmds.setAttr(
            'defaultRenderGlobals.currentRenderer', "vray", type="string")
        maya.mel.eval('vrayCreateVRaySettingsNode();')
        print('//-->Done, Vray loaded')
    except Exception:
        traceback.print_exc()
        print('Error on vray loading')


# ============================================
#
# Initialize Vray
#
# ============================================
def initialize():
    # bashMode = True
    if maya.cmds.objExists('vraySettings'):  # vray settings exist
        if maya.cmds.getAttr(
                'defaultRenderGlobals.currentRenderer') == "vray":
            # vray is the engine
            print('Vray is the current renderer')
        else:  # vray is not the engine
            print('Vray is not the current renderer, loading vray...')
            loadVray()
    else:  # vray setting not exist
        if maya.cmds.getAttr('defaultRenderGlobals.currentRenderer') == "vray":
            # but we have the vray engine
            print(
                'Vray is the current renderer but no vraySettings exists, '
                'loading vray...')
            loadVray()
        else:  # we have another engine
            print('Vray is not loaded, loading vray...')
            loadVray()


# Official naming declaration
transfer_ctrl_name = 'transfer_ctrl'
cgfxshader = 'facial_cgfxShader'


# Create a polyCube translated on Y axis at -1000
# With netmarboule plugin attributes and "smks_" prefix to be baked
def create_transfer_ctrl(transfer_ctrl_name):
    # Create the polycube
    transfer_ctrl, create_node = maya.cmds.polyCube(n=transfer_ctrl_name)
    maya.cmds.setAttr('.'.join((transfer_ctrl, 'translateY')), -1000)

    if False:
        asset_name = get_scene_info('asset')
        set_name = '{}_BKSN'.format(asset_name)
        maya.cmds.sets(transfer_ctrl, addElement=set_name)
    else:
        maya.cmds.parent(transfer_ctrl, MSH_GRP)
    return transfer_ctrl


def add_smks_attributes(attr, attr_type):
    if not maya.cmds.objExists('%s.%s' % (transfer_ctrl_name, attr)):
        # Create specific attribute based on type from netmarboule dict
        if 'bodyTexture' in attr:
            maya.cmds.addAttr(
                transfer_ctrl_name, ln=attr, usedAsColor=True,
                attributeType='float3')
            maya.cmds.addAttr(
                transfer_ctrl_name, ln=attr + 'R', attributeType='float',
                parent=attr)
            maya.cmds.addAttr(
                transfer_ctrl_name, ln=attr + 'G', attributeType='float',
                parent=attr)
            maya.cmds.addAttr(
                transfer_ctrl_name, ln=attr + 'B', attributeType='float',
                parent=attr)
            maya.cmds.setAttr(
                '%s.%s' % (transfer_ctrl_name, attr), e=True, keyable=True)
            maya.cmds.setAttr(
                '%s.%s' % (transfer_ctrl_name, attr + 'R'), e=True,
                keyable=True)
            maya.cmds.setAttr(
                '%s.%s' % (transfer_ctrl_name, attr + 'G'), e=True,
                keyable=True)
            maya.cmds.setAttr(
                '%s.%s' % (transfer_ctrl_name, attr + 'B'), e=True,
                keyable=True)
        elif 'spriteSheetFile' in attr:
            maya.cmds.addAttr(transfer_ctrl_name, ln=attr, dt='string')
            maya.cmds.setAttr(
                '%s.%s' % (transfer_ctrl_name, attr), e=True, keyable=True)
        else:
            if attr_type == 'long':
                maya.cmds.addAttr(transfer_ctrl_name, ln=attr, at='long')
                maya.cmds.setAttr(
                    '%s.%s' % (transfer_ctrl_name, attr), e=True, keyable=True)
            else:
                maya.cmds.addAttr(transfer_ctrl_name, ln=attr, at='double')
                maya.cmds.setAttr(
                    '%s.%s' % (transfer_ctrl_name, attr), e=True, keyable=True)


def connect_shd_attrs(cgfx_shd, vray_plug, transfer_ctrl_name, prefix=False):
    cgfx_attrs = maya.cmds.listAttr(cgfx_shd)
    vray_attrs = None
    if vray_plug:
        vray_attrs = maya.cmds.listAttr(vray_plug)

    # print '\n\ncgfx_attrs = \n%s' % '\n'.join(cgfx_attrs)
    # print '\n\nvray_attrs = \n%s' % '\n'.join(vray_attrs)

    # automatically extract the name of the sprites from the
    # cgfx shader.
    sprite_names = []
    for attr in cgfx_attrs:
        m = re.match(string=attr, pattern=r'\AuIndex_(\w+)\Z')
        if m:
            sprite_names.append(m.group(1))
    sprite_names = [n for n in set(sprite_names)]

    print('\n\nsprites = \n%s' % '\n'.join(sprite_names))

    #  connect cgfx attributes to the VRay attributes
    cube_dict = {
        'uCenterWPositionX': 'cubeCenterWPositionX',
        'uCenterWPositionY': 'cubeCenterWPositionY',
        'uCenterWPositionZ': 'cubeCenterWPositionZ',

        'uUpWPositionX': 'cubeUpWPositionX',
        'uUpWPositionY': 'cubeUpWPositionY',
        'uUpWPositionZ': 'cubeUpWPositionZ',

        'uFrontWPositionX': 'cubeFrontWPositionX',
        'uFrontWPositionY': 'cubeFrontWPositionY',
        'uFrontWPositionZ': 'cubeFrontWPositionZ'}
    for k, v in cube_dict.items():
        src = k
        dst = v
        if src in cgfx_attrs and dst in vray_attrs:
            if prefix:
                attr_type = maya.cmds.getAttr(
                    '%s.%s' % (cgfx_shd, src), type=True)
                add_smks_attributes('smks_%s' % (dst), attr_type)
                maya.cmds.connectAttr(
                    '%s.%s' % (cgfx_shd, src), '%s.smks_%s' %
                    (transfer_ctrl_name, dst))
                print('%s -> smks_%s' % (src, dst))
            else:
                src = 'smks_%s' % (dst)
                maya.cmds.connectAttr(
                    '%s.%s' % (transfer_ctrl_name, src), '%s.%s' %
                    (vray_plug, dst))
                print('%s -> %s' % (src, dst))

    for sprite in sprite_names:
        src = 'uIndex_%s' % sprite
        dst = '%s_index' % sprite
        if src in cgfx_attrs and dst in vray_attrs:
            if prefix:
                attr_type = maya.cmds.getAttr(
                    '%s.%s' % (cgfx_shd, src), type=True)
                add_smks_attributes('smks_%s' % (dst), attr_type)
                maya.cmds.connectAttr(
                    '%s.%s' % (cgfx_shd, src), '%s.smks_%s' %
                    (transfer_ctrl_name, dst))
                print('%s -> smks_%s' % (src, dst))
            else:
                src = 'smks_%s' % (dst)
                maya.cmds.connectAttr(
                    '%s.%s' % (transfer_ctrl_name, src), '%s.%s' %
                    (vray_plug, dst))
                print('%s -> %s' % (src, dst))

        for c in ['X', 'Y', 'Z']:
            src = 'uFrontWPosition_%s%s' % (sprite, c)
            dst = '%s_frontWPosition%s' % (sprite, c)
            if src in cgfx_attrs and dst in vray_attrs:
                if prefix:
                    attr_type = maya.cmds.getAttr(
                        '%s.%s' % (cgfx_shd, src), type=True)
                    add_smks_attributes('smks_%s' % (dst), attr_type)
                    maya.cmds.connectAttr(
                        '%s.%s' % (cgfx_shd, src), '%s.smks_%s' %
                        (transfer_ctrl_name, dst))
                    print('%s -> smks_%s' % (src, dst))
                else:
                    src = 'smks_%s' % (dst)
                    maya.cmds.connectAttr(
                        '%s.%s' % (transfer_ctrl_name, src), '%s.%s' %
                        (vray_plug, dst))
                    print('%s -> %s' % (src, dst))

            src = 'uMapping_%s%s' % (sprite, c)
            dst = '%s_mapping%s' % (sprite, c)
            if src in cgfx_attrs and dst in vray_attrs:
                if prefix:
                    attr_type = maya.cmds.getAttr(
                        '%s.%s' % (cgfx_shd, src), type=True)
                    add_smks_attributes('smks_%s' % (dst), attr_type)
                    maya.cmds.connectAttr(
                        '%s.%s' % (cgfx_shd, src), '%s.smks_%s' %
                        (transfer_ctrl_name, dst))
                    print('%s -> smks_%s' % (src, dst))
                else:
                    src = 'smks_%s' % (dst)
                    maya.cmds.connectAttr(
                        '%s.%s' % (transfer_ctrl_name, src),
                        '%s.%s' % (vray_plug, dst))
                    print('%s -> %s' % (src, dst))


def setup_shd():
    cmd = 'vrayCreateNodeFromDll("tmp_netmarboule_tex", "texture", "Krema", 0)'
    tex = maya.mel.eval(cmd)
    create_transfer_ctrl(transfer_ctrl_name)
    connect_shd_attrs(cgfxshader, tex, transfer_ctrl_name, prefix=True)
    maya.cmds.delete(tex)
