from smks_core.src.maya.rigging.attributes.reverse import reverse_attributes


def rig_caterpillar_paw(first_anim, last_anim, first_ribbonJnt, last_ribbonJnt, root_anim):
    '''
    script that adds a fix feature on select paw controller
    '''

    import maya.cmds as cmds

    print_offset = '        '

    inputs = [first_anim, last_anim, first_ribbonJnt, last_ribbonJnt, root_anim]
    for input_item in inputs:
        if not cmds.objExists(input_item):
            print("%sError: Given input (%s) doesn't exist" % (print_offset, input_item))
            return


    parents = cmds.listRelatives(last_anim, p=True)                 ## Checking for parent
    print("%sparents: %s" % (print_offset, parents))
    if len(parents) != 1:
        print("%sError: More than one parent found for %s" % (print_offset, last_anim))
        return
    last_anim_null = parents[0]


    last_anim_null_parents = cmds.listRelatives(last_anim_null, p=True)                 ## Checking for parent
    print("%slast_anim_null_parents: %s" % (print_offset, last_anim_null_parents))
    if len(last_anim_null_parents) != 1:
        print("%sError: More than one parent found for %s" % (print_offset, last_anim_null))
        return
    last_anim_null_parent = last_anim_null_parents[0]


    ## Create fix anim from last_anim 
    print("%sCreating a fix_anim controller..." % (print_offset))
    fix_anim_duplicates = cmds.duplicate(last_anim, rr=True, rc=True, n=last_anim.replace("anim", "fix_anim"))
    duplicates_to_delete = cmds.listRelatives(fix_anim_duplicates, c= True, typ='transform')
    if duplicates_to_delete:
        for duplicate_to_delete in duplicates_to_delete:
            print("%s    Deleting %s..." % (print_offset, duplicate_to_delete))
            cmds.delete(duplicate_to_delete)
    fix_anim = fix_anim_duplicates[0]

    cmds.xform( fix_anim, ws=True, ro=(0, 0, 0) )
    joint_orients = ('jox', 'joy', 'joz')
    cmds.makeIdentity( fix_anim, apply=True, t=False, r=True, s=False )
    for joint_orient in joint_orients:
        cmds.setAttr('%s.%s' % (fix_anim, joint_orient), lock=False)
    print("%sSuccesfully created fix_anim: %s" % (print_offset, fix_anim))

    ## Create a fix_anim_null from fix_anim
    fix_anim_duplicates = cmds.duplicate(fix_anim, po=True, n=fix_anim.replace("anim", "anim_null"))
    if len(fix_anim_duplicates) != 1:
        print('%sError: more than 1 object was duplicated from %s' % (print_offset, fix_anim))

    fix_anim_null = fix_anim_duplicates[0]
    print("%sSuccesfully created fix_anim_null: %s" % (print_offset, fix_anim_null))

    ## add a fix attribute
    fix_attr_name = 'fix'
    print("%sAdding a %s attribute on %s..." % (print_offset, fix_attr_name, fix_anim))
    fix_attr = '%s.%s' % (fix_anim, fix_attr_name)
    cmds.addAttr( fix_anim, longName='fix', attributeType='double', min=0.0, max=1.0 )
    if not cmds.objExists(fix_attr):
        print("%sError: Could not add fix_attr" % print_offset)
        return
    print("%sSuccesfully added fix_attr: %s" % (print_offset, fix_attr))

    cmds.setAttr(fix_attr, keyable=True)


    ## duplicate first_ribbonJnt once
    # first_ik_jnt = cmds.duplicate(first_ribbonJnt, po=True, n=first_ribbonJnt.replace("ribbonJnt", "ik_jnt"))

    ## duplicate last_ribbonJnt twice
    print("%sDuplicating %s twice..." % (print_offset, last_ribbonJnt))

    # last_ik_jnt = cmds.duplicate(last_ribbonJnt, po=True, n=last_ribbonJnt.replace("skin", "ik_jnt"))
    # print "%slast_ik_jnt: %s" % (print_offset, last_ik_jnt)
    # cmds.parent(last_ik_jnt, first_ik_jnt)

    last_default_jnt = cmds.duplicate(last_ribbonJnt, po=True, n=last_ribbonJnt.replace("skin", "default_jnt"))
    print("%slast_default_jnt: %s" % (print_offset, last_default_jnt))
    cmds.parent(last_default_jnt, first_anim)

    last_fix_jnt = cmds.duplicate(last_ribbonJnt, po=True, n=last_ribbonJnt.replace("skin", "fix_jnt"))
    print("%slast_fix_jnt: %s" % (print_offset, last_fix_jnt))
    cmds.parent(last_fix_jnt, fix_anim)
    

    ## Create a constraint_null
    print("%sCreating a constraint_null..." % print_offset)
    constraint_null = cmds.duplicate(last_anim, po=True, n=last_anim.replace("anim", "constraint_null"))
    cmds.parent(constraint_null, w=True)


    ## add a constraint on constraint_null with fix_anim and last_default_jnt as master
    constraint_type = 'parent'

    print("%sAdding a %s constraint on %s..." % (print_offset, constraint_type, constraint_null))
    if constraint_type == 'point':
        new_constraint_nodes = cmds.pointConstraint(last_fix_jnt, last_default_jnt, constraint_null)                      ## add a constraint
        if len(new_constraint_nodes) != 1:
            print("%sError: More than 1 node was created during constraint command" % (print_offset))
        fix_constraint = new_constraint_nodes[0]
        weight0, weight1 = cmds.pointConstraint(fix_constraint, q=True, wal=True)          ## query constraint attributes
    elif constraint_type == 'parent':
        new_constraint_nodes = cmds.parentConstraint(last_fix_jnt, last_default_jnt, constraint_null)                      ## add a constraint
        if len(new_constraint_nodes) != 1:
            print("%sError: More than 1 node was created during constraint command" % (print_offset))
        fix_constraint = new_constraint_nodes[0]
        weight0, weight1 = cmds.parentConstraint(fix_constraint, q=True, wal=True)          ## query constraint attributes
    else:
        print("%sError: Unrecognized constraint type %s" % (print_offset, constraint_type))
        return

    constraint_weight0 = '%s.%s' % (fix_constraint, weight0)
    constraint_weight1 = '%s.%s' % (fix_constraint, weight1)
    cmds.connectAttr(fix_attr, constraint_weight0)
    reverse_attributes(constraint_weight0, constraint_weight1)     ## blend constraint weighs

    cmds.parent(fix_anim, fix_anim_null)
    cmds.parent(fix_anim_null, root_anim)
    cmds.parent(last_anim_null, constraint_null)
    cmds.parent(constraint_null, last_anim_null_parent)

    print("%sResizing %s controller..." % (print_offset, fix_anim))
    cmds.select( '%s.cv[*]' % fix_anim, r=True)
    cmds.scale( 1.2, 1.2, 1.2, r=True)

    add_parent_switch = 0
    if add_parent_switch:
        print("%sPerforming add_parent_switch..." % (print_offset))

        ## Add a parent switch
        parents = ['world','position', 'traj', 'fly','root','pelvis_1']
        defaultParent = 'world'

        parents_array = '{'
        for parent_name in parents:
           parents_array = parents_array + '%s,' % parent_name
           
        parents_array += '}'
        print('%s%s' % (print_offset, parents_array))

        constraintTypes = '\{"parent"\}'

        import maya.mel as mel
        path = mel.eval('amPath()')
        mel.eval('source "%samConstraintSwitch.mel"' % path)

        mel_cmd = 'amConstraintSwitchesOptions( %s, %s, %s, %s, %s, %i )' % ( fix_anim_null, fix_anim, parents_array, defaultParent, constraintTypes, 1)
        mel.eval(mel_cmd)
    else:
        print("%sIgnoring add_parent_switch..." % (print_offset))

    print("%sSuccesfully rigged caterpillar paw: %s" % (print_offset, first_anim))

def rig_caterpillar_paws():
    import maya.cmds as cmds

    ## get every paw in the scene
    name_template = '?_paw?_1_anim'
    print("Looking for paws from name_template: %s..." % name_template)
    full_paw_names = cmds.ls( name_template, sn=True)
    paws_amount = len(full_paw_names)
    if paws_amount == 0:
        print("Error: Couldn't not find any item from template %s" % name_template)
    
    print("Found %i paws:" % paws_amount)
    for full_paw_name in full_paw_names:
        print('    %s' % full_paw_name)
        print("    Getting paw_base_name from full_paw_name...")
        paw_base_name = full_paw_name.replace('_1_anim', '')
        print('    paw_base_name: %s' % paw_base_name)
        first_anim = '%s_1_anim' % paw_base_name 
        last_anim = '%s_2_anim' % paw_base_name 
        firstRibbonJnt = '%s_1_ribbonJnt' % paw_base_name
        lastRibbonJnt = '%s_2_skin' % paw_base_name
        root_anim = 'c_root_anim'

        rig_caterpillar_paw(first_anim, last_anim, firstRibbonJnt, lastRibbonJnt, root_anim)   # Remove All Shaders
        print('\n\n')
