import pymel.core as pm
import smks_core.utils.maya.attributes.add
from smks_core.utils.maya import attributes


def create_node(name, inputs, outputs):
    new_node = pm.createNode('Task', n=name)

    smks_core.utils.maya.attributes.add.add_attr(
        new_node, 'compound', 'inputs',
        children=['in_{}'.format(_) for _ in inputs])
    smks_core.utils.maya.attributes.add.add_attr(
        new_node, 'compound', 'outputs',
        children=['out_{}'.format(_) for _ in outputs])
    return new_node


def create_graph():
    mod = create_node(
        'mod',
        ['input_blend', 'setup_product'],
        ['abc'])

    setup = create_node(
        'setup',
        ['abc'],
        ['actor_layout', 'actor_gpu', 'actor_anim'])

    lookdev = create_node(
        'lookdev',
        ['input_blend', 'setup_product'],
        ['actor_layout', 'actor_gpu', 'actor_anim'])

    actorize = create_node(
        'actorize',
        ['input_blend', 'setup_product'],
        ['actor_layout', 'actor_gpu', 'actor_anim'])

    pm.connectAttr(mod.out_alembic, setup.in_alembic)
