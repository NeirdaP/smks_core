from . import get_asset_name
from . import get_asset_mod_locator
import maya.cmds as cmds
import debug_lib as dg


def add_attribute(item, new_attr_name):

    debug = 0

    LOGGER.info(1, debug, 'Adding Attribute on %s...' % (item,) )
    # Create New Custom Attribute
    new_attr = item+'.'+new_attr_name
    LOGGER.info(1, debug, "New Attribute's name: %s" % (new_attr_name,) )
    if not cmds.objExists(new_attr):
        cmds.addAttr(item, ln=new_attr_name, at="double", min=0.001, dv=1)
        if cmds.objExists(new_attr):
            cmds.setAttr(new_attr, e=True, keyable=True);
            LOGGER.info(3, debug, 'Added: %s...' % (new_attr,) )
            return new_attr

    else:
        LOGGER.info(2, debug, 'Error: new_attr %s already exists' % (new_attr,) )
        return None

def compute_global_scale():

    debug = 1

    ### Remove Anim Curves ###
    LOGGER.info(1, debug, 'Computing Global Scale...' )



    cmds.select(clear=True)
    hypotheticCtrls = ['walk_ctrl', 'c_traj_anim']
    master_scale_attr = ''
    scaleCtrl = ''
    for ctrl in hypotheticCtrls:
        LOGGER.info(2, debug, "Looking for ctrl '%s'..." % (ctrl,) )
        if cmds.objExists(ctrl):
            LOGGER.info(3, debug, 'Found ctrl: %s' % (ctrl,) )
            scaleCtrl = ctrl
            LOGGER.info(3, debug, 'scaleCtrl exists' )
            master_scale_attr = scaleCtrl+'.masterScale'


    LOGGER.info(1, debug, 'Looking for master_scale_attr...')
    if not cmds.objExists(master_scale_attr):
        LOGGER.info(2, debug, 'No master_scale_attr found')
        return

    LOGGER.info(1, debug, 'Found master_scale_attr: %s' % (master_scale_attr,) )

    LOGGER.info(1, debug, "Getting master_scale_attr's value...")
    master_scale_value = cmds.getAttr(master_scale_attr)
    LOGGER.info(1, debug, 'master_scale_value: %d' % (master_scale_value,) )


    smks_default_master_scale_name = "smks_defaultMasterScale"
    smks_default_master_scale_attr = add_attribute(scaleCtrl, smks_default_master_scale_name)   # Create a smks_defaultMasterScale
    if smks_default_master_scale_attr:
        cmds.setAttr(smks_default_master_scale_attr, master_scale_value, lock=True);        # Locking smks_default_master_scale_attr

    smks_anim_scale_name = "smks_animScale"
    smks_anim_scale_attr = add_attribute(scaleCtrl, smks_anim_scale_name)   # Create a smks_animScale

    print("smks_anim_scale_attr: {}".format(smks_anim_scale_attr))

    if cmds.objExists(smks_anim_scale_attr):
        # Create multDoubleLinear node
        scale_md_name = smks_default_master_scale_name+'_md'
        scale_md = cmds.createNode('multDoubleLinear', n=scale_md_name)
        LOGGER.info(1, debug, 'scale_md: %s' % (scale_md,) )

        cmds.connectAttr( smks_default_master_scale_attr, scale_md+'.input1');  # Connecting smks_default_master_scale_attr     into mult's input 1
        cmds.connectAttr( smks_anim_scale_attr, scale_md+'.input2');            # Connecting smks_anim_scale_attr           into mult's input 2
        cmds.connectAttr( scale_md+'.output', master_scale_attr);               # Connecting mult's Output          into master_scale_attr
        cmds.setAttr(master_scale_attr, lock=True);                             # Locking master_scale_attr

    asset_name = get_asset_name.get_asset_name()
    asset_mod_locator = get_asset_mod_locator.get_asset_mod_locator()


    LOGGER.info(1, debug, 'Checking if asset_name is an exception...')
    if asset_name in ('araignee_noire', 'araignee_noire_electrique', 'araignee_noire_mouillee'):
        LOGGER.info(2, debug, 'Exception detected on asset: %s' % (asset_name,) )
        cmds.setAttr(smks_anim_scale_attr, 0.74);                                   # Set a specific value for araignee_noire


    LOGGER.info(1, debug, 'asset_mod_locator: %s' % (asset_mod_locator,) )

    if not cmds.objExists(asset_mod_locator):
        LOGGER.info(2, debug, '%s Error: Unable to find asset_mod_locator (%s)' % (asset_mod_locator,) )
        return

    smks_render_scale_name = 'smks_render_scale'                                        # ( WIP: scale attribute Used by The Yard | Name is temporary)
    the_yard_shading_scale_name = 'ShadingScale'
    the_yard_shading_scale_attr = '%s.%s' % (asset_mod_locator, the_yard_shading_scale_name)
    smks_render_scale = '%s.%s' % (asset_mod_locator, the_yard_shading_scale_name)      # Create a smks_render_scale

    LOGGER.info(1, debug, "Looking for '%s' attribute on asset_mod_locator '%s'..." % (the_yard_shading_scale_name, asset_mod_locator) )
    if cmds.objExists(the_yard_shading_scale_attr) == 0:
        LOGGER.info(2, debug, "No '%s' attribute found on asset_mod_locator '%s'. Adding it..." % (the_yard_shading_scale_name, asset_mod_locator) )
        add_attribute(asset_mod_locator, the_yard_shading_scale_name)
    if cmds.objExists(smks_render_scale) == 0:
        LOGGER.info(2, debug, "No '%s' attribute found on asset_mod_locator '%s'. Adding it..." % (smks_render_scale_name, asset_mod_locator) )
        add_attribute(asset_mod_locator, smks_render_scale_name)

    LOGGER.info(1, debug, "Using '%s' attribute..." % (the_yard_shading_scale_attr,) )

    try:

        cmds.connectAttr( smks_anim_scale_attr, smks_render_scale);                         # Connecting smks_anim_scale_attr attribute into smks_render_scale

        LOGGER.info(2, debug, "Connecting '%s' attribute to '%s'..." % (smks_render_scale, the_yard_shading_scale_attr,) )
        cmds.connectAttr( smks_render_scale, the_yard_shading_scale_attr);                       # Connecting smks_render_scale attribute into the_yard_shading_scale
    except:
        pass

    cmds.setAttr(the_yard_shading_scale_attr, lock=True);                                    # Locking master_scale_attr
    cmds.setAttr(smks_render_scale, lock=True);                                             # Locking smks_render_scale

    LOGGER.info(1, debug, 'Global Scale Computed.\n')
