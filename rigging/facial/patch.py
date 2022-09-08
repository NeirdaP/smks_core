import traceback
import pymel.core as pm


"""
Script that modifies the facial_template located at:
M:/KABARET_PROJECTS/CoC/USERS/simonk/Facial_Template/facial_template.ma
"""
try:
    selected_items =  pm.ls(sl=True, type='transform')
    pm.select(clear=True)
    for item in selected_items:
        print(item)
        tip = pm.duplicate(item, po=True)[0]
        print(('duplicate: {}'.format(tip)))
        pm.rename(item, '{}'.format(item.replace('_skin', '_center_jnt')))
        pm.parent(tip, item)
        t = [0, 0, .5]
        pm.select('{}.cv[*]'.format(
            tip.replace('_skin1', '_skin_anim')), r=True)
        pm.move(t, r=True, os=True, wd=True)
        t[1] = 0.01 if 'High' in item.nodeName() else 0
        tip.t.set(t)
        pm.rename(tip, '{}'.format(tip.replace('_skin1', '_skin')))
except Exception as e:
    traceback.print_exc()
