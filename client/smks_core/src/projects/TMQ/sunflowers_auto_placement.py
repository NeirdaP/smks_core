import pymel.core as pm
from smks_core.src.smks_utils.logging.constants import SPACE

for i in range(23):
    items = pm.ls('_{}_*'.format(i), type='transform')
    print(items)
    for item in items:
        id = item.split('_')[1]
        name = '_'.join(item.split('_')[2:])
        print(('id:{} name: {}'.format(id, name)))
        ref_ns = 'Sunflowers_id{}'.format(id)
        print(('{}ref_ns: {}'.format(SPACE, ref_ns)))
        ctrl = '{}:{}'.format(ref_ns, name)
        print(('{}ctrl: {}'.format(SPACE, ctrl)))
        print(('{}ctrl exists: {}'.format(SPACE * 2, pm.objExists(ctrl))))
        constraint = pm.parentConstraint(item, ctrl)
        pm.delete(constraint)
