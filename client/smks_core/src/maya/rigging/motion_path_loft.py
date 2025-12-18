from smks_core.src.maya.core.nodes.shapes_utils import create_motion_path_loft


def run(n=30):
    locators = ('l_rainbow_loc', 'r_rainbow_loc')
    create_motion_path_loft(locators, n=n)
