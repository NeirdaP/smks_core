import pymel.core as pm

# Script that adds various attributes (if missing) so solve building issues

for limb in pm.ls('*_limb', type='joint'):
    print(limb)
    pm.lockNode(limb, lock=False)

    try:
        limb.addAttr('limb_sides', attributeType='short', dv=1)
    except Exception as e:
        print(str(e))
    try:
        limb.addAttr('fk_orient_switch', attributeType='bool')
    except Exception as e:
        print(str(e))
    try:
        limb.addAttr('fk_parent_switch', attributeType='bool')
    except Exception as e:
        print(str(e))
    try:
        limb.addAttr('ik_parent_switch', attributeType='bool')
    except Exception as e:
        print(str(e))
    pm.setAttr(limb.limb_sides, lock=False)
    pm.setAttr(limb.limb_sides, 1)
    pm.setAttr(limb.limb_sides, lock=True)
    pm.lockNode(limb, lock=True)


