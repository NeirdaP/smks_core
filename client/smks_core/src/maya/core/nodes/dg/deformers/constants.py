import maya.cmds as cmds


BLENDSHAPE_TYPES = ('blendShape', 'DPK_bcs')


ALL_DEFORMER_TYPES = cmds.listNodeTypes("deformer")  # Maya built-in