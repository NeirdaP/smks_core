from smks_core.utils.python import logging_tools
from ._abstract_naming_convention import NamingConvention


class Rabbids(NamingConvention):
    def __init__(self):
        super(Rabbids, self).__init__()
        # self.name = 'rabbids'

    @property
    def sides(self):
        return {
            'left': 'L',
            'right': 'R',
            'middle': '',
            None: '',
        }

    @property
    def types(self):
        return {
            'controller': 'c',
            'group': '',
            'transform': 'root',
            'locator': 'loc',
            'mesh': 'msh',
            'nurbsCurve': 'crv',
            'nurbsSurface': 'surf',
            'addDoubleLinear': 'adl',
            'setRange': 'sr',
            'multDoubleLinear': 'mdl',
            'multiplyDivide': 'md',
            'pointOnCurveInfo': 'poci',
            'reverseSurface': 'rs',
            'curveInfo': 'ci',
            'ramp': 'ramp',
            'place2dTexture': 'p2t',
            'blendShape': 'bsNode',
            'input_bs': 'input_bs',
            'output_bs': 'output_bs',
        }

    @property
    def attributes(self):
        return {}

    @property
    def sets(self):
        return {
            'global_set': 'set_all',
            'all_controllers': 'ctrl_all',
        }

    @property
    def core_names(self):
        return {
            'root_controller': 'WORLD',
            'root_sub_controller': 'WALK',
            'fly': 'FLY',
            'root_grp': 'ALL',
        }

    def get_side(self, name):
        sides = []
        for _ in name.split('_'):
            if _ in self.sides.values():
                sides.append(_)
        if not sides:
            return None
        if len(sides) > 1:
            raise RuntimeError(
                'More than one side has been found from name "{}"'.format(
                    name))

        return self.sides.keys()[
            self.sides.values().index(sides[0])]

    def get_name(self, core_name, item_type, side=None):
        LOGGER.info('core_name: {}'.format(core_name))
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        core_name = self.get_core_name(core_name)
        LOGGER.info('side_particle: {}'.format(side_particle))
        LOGGER.info('core_name: {}'.format(core_name))
        LOGGER.info('type_particle: {}'.format(type_particle))
        if core_name == 'WORLD':
            side_particle = ''
            type_particle = ''
        if item_type == 'transform':
            # Remove controller particle from core name
            core_name = core_name.replace(
                '{}_'.format(self.get_item_type_particle('controller')),
                '')
        return '_'.join(
            filter(None, [type_particle, core_name, side_particle]))
