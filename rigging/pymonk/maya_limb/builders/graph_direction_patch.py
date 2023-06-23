import pymel.core as pm


# Script that adds graph_direction attribute the all PymelLimbs in the scene.

for limb in pm.ls('*_limb', type='joint'):
    print(limb)
    pm.lockNode(limb, lock=False)
    pm.setAttr(limb.graph_direction, lock=False)
    limb.graph_direction.set(0, 1)
    pm.setAttr(limb.graph_direction, lock=True)
    pm.lockNode(limb, lock=True)
