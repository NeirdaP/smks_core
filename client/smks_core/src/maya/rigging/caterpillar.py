import maya.cmds

from smks_core.src.smks_utils.logging.constants import SPACE

from smks_core.src.pymel.core.nodes.dag.blendshape_utils import \
    add_input_blendshape


def create_aligned_duplicates(number, model, length_ref_attr, instance=True):

    # Instanciate n times
    transforms = []
    grp = maya.cmds.group(empty=True, n='caterpillar_grp')
    model_parent = maya.cmds.listRelatives(model, p=True)[0]
    maya.cmds.parent(grp, model_parent, r=True)
    maya.cmds.parent(grp, w=True)
    for i in range(number):
        transform = ''
        if instance:
            transform = maya.cmds.instance(model)[0]
        else:
            transform = maya.cmds.duplicate(model, rr=True)[0]
        print(f'{SPACE}transform: {transform}')

        add_input_blendshape([transform, model], front_of_chain=True)

        # Offset instance
        mult = maya.cmds.createNode('multDoubleLinear', n=f'{transform}_mult')
        maya.cmds.connectAttr(length_ref_attr, f'{mult}.input1')

        maya.cmds.setAttr(f'{mult}.input2', i)

        add = maya.cmds.createNode('addDoubleLinear', n='_add')
        maya.cmds.connectAttr(f'{mult}.output', f'{add}.input1')
        maya.cmds.connectAttr(f'{model}.tx', f'{add}.input2')
        maya.cmds.connectAttr(f'{add}.output', f'{transform}.tx')

        transforms.append(transform)

    print(f'Created {len(transforms)} items')
    print(f'transforms: {transforms}')

    maya.cmds.parent(transforms, grp)
    return transforms
