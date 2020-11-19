import logging


class NamingConvention(object):
    def __init__(self):
        super(NamingConvention, self).__init__()
        self.name = 'supamonks'

    @property
    def side_convention(self):
        return {
            'front': 'f',
            'back': 'b',
            'left': 'l',
            'right': 'r',
            'middle': 'c',
            None: '',
        }

    @property
    def type_convention(self):
        return {
            'locator': 'loc',
            'joint': 'skin',
            'camera': 'cam',
            'skin_joint': 'skin',
            'base_joint': 'jnt',
            'mesh': 'msh',
            'nurbsSurface': 'surf',
            'nurbsCurve': 'crv',
            'group': 'grp',
            'guide': 'guide',
            'transform': 'null',
            'controller': 'anim',
            'rivet': 'rvt',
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
    def attribute_convention(self):
        return {
            'reset': 'resetAttr',
            'skin': 'skin_dict',
            'multiply': 'mult',
            'roll': 'auto_roll',
        }

    @property
    def set_convention(self):
        return {
            'all_controllers': 'all_anim_set',
        }

    @property
    def core_name_convention(self):
        return {
            'root_controller': 'position',
            'root_sub_controller': 'traj',
            'fly': 'fly',
        }

    def get_side_particle(self, side):
        if side not in self.side_convention:
            raise RuntimeError(
                'No definition of side {} in current naming convention. '
                'Valid sides are: {}'
                .format(side, self.side_convention.keys()))
        return self.side_convention.get(side)

    def get_core_name(self, core_name):
        if core_name not in self.core_name_convention:
            logging.error(
                'No definition of core_name {} in current naming convention. '
                'Registered core_names are: {}'
                .format(core_name, self.core_name_convention.keys()))
            return core_name
        return self.core_name_convention.get(core_name)

    def get_item_type_particle(self, item_type):
        if item_type not in self.type_convention:
            raise RuntimeError(
                'No definition of item_type "{}" in current naming convention.'
                ' Valid types are: {}'.format(
                    item_type, self.type_convention.keys()))
        return self.type_convention.get(item_type)

    def get_name(self, core_name, item_type, side=None):
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        core_name = str(core_name)
        logging.debug('side_particle: {}'.format(side_particle))
        logging.debug('core_name: {}'.format(core_name))
        logging.debug('type_particle: {}'.format(type_particle))
        return '_'.join(
            filter(None, [side_particle, core_name, type_particle]))

    def get_side(self, name):
        sides = []
        for _ in name.split('_'):
            if _ in self.side_convention.values():
                sides.append(_)
        if not sides:
            raise RuntimeError(
                'Unable to get side from name "{}"'.format(name))
        if len(sides) > 1:
            raise RuntimeError(
                'More than one side has been found from name "{}"'.format(
                    name))

        return self.side_convention.keys()[
            self.side_convention.values().index(sides[0])]


class RabbidsConvention(NamingConvention):
    def __init__(self):
        super(RabbidsConvention, self).__init__()
        self.name = 'rabbids'

    @property
    def side_convention(self):
        return {
            'left': 'L',
            'right': 'R',
            'middle': '',
            None: '',
        }

    @property
    def type_convention(self):
        return {
            'controller': 'c',
            'group': '',
            'locator': 'loc',
        }

    @property
    def attribute_convention(self):
        return {}

    @property
    def set_convention(self):
        return {
            'global_set': 'set_all',
            'all_controllers': 'ctrl_all',
        }

    @property
    def core_name_convention(self):
        return {
            'root_controller': 'WORLD',
            'root_sub_controller': 'WALK',
            'fly': 'FLY',
        }

    def get_name(self, core_name, item_type, side=None):
        logging.info('core_name: {}'.format(core_name))
        side_particle = self.get_side_particle(side)
        type_particle = self.get_item_type_particle(item_type)
        core_name = self.get_core_name(core_name)
        logging.info('side_particle: {}'.format(side_particle))
        logging.info('core_name: {}'.format(core_name))
        logging.info('type_particle: {}'.format(type_particle))
        if core_name == 'WORLD':
            side_particle = ''
            type_particle = ''
        return '_'.join(
            filter(None, [type_particle, core_name, side_particle]))


def get_conventions():
    return (NamingConvention(), RabbidsConvention())


def get_convention_names():
    return [_.name for _ in get_conventions()]
