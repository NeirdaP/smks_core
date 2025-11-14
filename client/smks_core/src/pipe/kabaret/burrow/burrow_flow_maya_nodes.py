import pymel.core as pm

from smks_core.src.pymel.core.nodes.attributes.utils import add_attr


def create_node(name, inputs, outputs):
    new_node = pm.createNode('Task', n=name)

    add_attr(new_node, 'compound', 'inputs',
             children=[f'in_{_}' for _ in inputs])
    add_attr(new_node, 'compound', 'outputs',
             children=[f'out_{_}' for _ in outputs])
    return new_node


def create_graph():
    mod = create_node('mod', ['input_blend', 'setup_product'], ['abc'])

    setup = create_node('setup', ['abc'], ['actor_layout', 'actor_gpu',
                                           'actor_anim'])

    lookdev = create_node('lookdev', ['input_blend', 'setup_product'],
                          ['actor_layout', 'actor_gpu', 'actor_anim'])

    actorize = create_node('actorize', ['input_blend', 'setup_product'],
                           ['actor_layout', 'actor_gpu', 'actor_anim'])

    pm.connectAttr(mod.out_alembic, setup.in_alembic)
