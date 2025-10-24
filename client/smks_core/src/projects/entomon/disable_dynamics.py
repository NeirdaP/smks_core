import maya.cmds
from smks_core.src.smks_utils.logging.constants import SPACE


def disable_dynamics():
    nucleus_nodes = maya.cmds.ls(typ="nucleus")
    print('Found {} nucleus_nodes'.format(nucleus_nodes))
    for n_node in nucleus_nodes:
        print('   - {}'.format(n_node))
        maya.cmds.setAttr('{}.enable'.format(n_node), 0)

    print('Disableing Switches...')
    for side in ('Right', 'Left'):
        switch_attr = 'FX_anim.{}HornSwitch'.format(side)
        print("{}- {}".format(SPACE, switch_attr))
        if maya.cmds.objExists(switch_attr):
            print("{}Exists. Switching it off...".format(SPACE * 2))
            maya.cmds.setAttr(switch_attr, 0)
        else:
            print("{}Doesn't exist.".format(SPACE * 2))
