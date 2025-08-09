import pymel.core as pm
"""
"""


def blend_items(items=[]):
    if not items:
        items = pm.ls(sl=True)

    anim1 = items[0]
    anim2 = items[1]
    null = items[2]

    for attr in 'trs':
        blend_colors = pm.createNode(
            'blendColors', n='{}_{}'.format(null, attr))
        blend_colors.blender.set(0.5)
        pm.connectAttr('{}.{}'.format(anim1, attr), blend_colors.color1)
        pm.connectAttr('{}.{}'.format(anim2, attr), blend_colors.color2)
        pm.connectAttr(blend_colors.output, '{}.{}'.format(null, attr))


blend_items(
    ['cf_collar_1_anim', 'l_collar_1_anim', 'lf_collar_1_anim_connected_null'])
blend_items(
    ['cf_collar_1_anim', 'r_collar_1_anim', 'rf_collar_1_anim_connected_null'])
blend_items(
    ['cb_collar_1_anim', 'r_collar_1_anim', 'rb_collar_1_anim_connected_null'])
blend_items(
    ['cb_collar_1_anim', 'l_collar_1_anim', 'lb_collar_1_anim_connected_null'])
