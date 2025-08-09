import toolPrint
from . import get_asset_mod_locator
from . import get_shapes_from_asset_loc

def get_root_anim():
    import maya.cmds as cmds

    balise = toolPrint.toolPrint('GET_ROOT_ANIM')

    root_anim_name = 'c_root_anim'
    print('%s root_anim_name: %s ' % (balise, root_anim_name))

    if cmds.objExists(root_anim_name):
        return root_anim_name
    else:
        print("%s doesn't exist" % root_anim_name)
        return ''



def constrain_c_asset_loc_by_root():
    import maya.cmds as cmds

    # detect c_asset_loc
    print("Looking for asset_loc...")
    asset_loc = get_asset_mod_locator.get_asset_mod_locator()
    print("asset_loc: %s" % asset_loc)

    if not cmds.objExists(asset_loc):
        print("Error: asset_loc %s doesn't exist in current scene" % asset_loc)

    # detect root_anim
    print("Looking for root_anim...")
    root_anim = get_root_anim()
    print("root_anim: %s" % root_anim)

    if not cmds.objExists(root_anim):
        print("Error: root_anim %s doesn't exist in current scene" % root_anim)

    # add a parent constraint with maintain offset
    cmds.parentConstraint(root_anim, asset_loc, mo=True)

    print("Looking for mod_shapes...")
    mod_shapes = get_shapes_from_asset_loc.get_shapes_from_asset_loc()
    
    print("Getting mod_transforms from mod_shapes...")
    mod_transforms = []
    for mod_shape in mod_shapes:
        print('%s' % mod_shape)
        mod_shape_parents = cmds.listRelatives(mod_shape, type='transform', p=True)
        print('mod_shape_parents:')
        print(mod_shape_parents)

        if mod_shape_parents:
            if len(mod_shape_parents) != 1:
                print("Error: expected len of 1")
            mod_transform = mod_shape_parents[0]

            if mod_transform not in mod_transforms:
                mod_transforms.append(mod_shape_parents[0])
            else:
                print("Warning: %s is already a part of mod_transforms list" % mod_transform)

    print("\nmod_transforms found:")
    for mod_transform in mod_transforms:
        print("%s" % mod_transform)

    print("Disableing mod_transforms inherit transform function...")
    for mod_transform in mod_transforms:
        print("%s" % mod_transform)
        cmds.setAttr("%s.inheritsTransform" % mod_transform, 0)
