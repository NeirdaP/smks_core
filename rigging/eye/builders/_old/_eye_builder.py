"""Eye building module."""
import pprint
from smks_core.utils.python import logging_tools
import maya.cmds as mc

from smks_core.utils.maya import attributes, convert_geometries
from smks_core.rigging import rig_tools, naming_conventions

SPACE = ' ' * 4


class EyeBuilder(object):
    """Create an EyeBuilder instance that can Rig an Eye."""

    @staticmethod
    def _check_input_items(center_item, tip_item):
        for item in (center_item, tip_item):
            if not item:
                raise RuntimeError("item '{}' is empty".format(item))
            if not mc.objExists(item):
                raise RuntimeError("item '{}' does not exist".format(item))

    def __init__(self, model, naming_convention=None):
        """Constructor."""
        super(EyeBuilder, self).__init__()
        self.model = model
        if naming_convention:
            self.naming_convention = naming_convention
        else:
            self.naming_convention = naming_conventions.NamingConvention()

        self.creation_order = self.model.get_node_creation_order()

    @property
    def node_settings(self):
        return self.model.node_settings

    @property
    def iris_out_depth(self):
        return self.model.iris_out_depth

    @iris_out_depth.setter
    def iris_out_depth(self, value):
        self.model.iris_out_depth = value

    @property
    def up_axis(self):
        return self.model.up_axis

    @up_axis.setter
    def up_axis(self, value):
        self.model.up_axis = value

    @property
    def definition(self):
        return self.model.definition

    @definition.setter
    def definition(self, value):
        self.model.definition = value

    @property
    def eyeball_ratio(self):
        return self.model.eyeball_ratio

    @eyeball_ratio.setter
    def eyeball_ratio(self, value):
        self.model.eyeball_ratio = value

    @property
    def side(self):
        return self.model.side

    @side.setter
    def side(self, value):
        self.model.side = value

    @property
    def radius(self):
        return self.model.radius

    @property
    def base_name(self):
        return self.model.base_name

    @property
    def attrs(self):
        return self.model.attrs

    @attrs.setter
    def attrs(self, value):
        self.model.attrs = value

    @property
    def global_setup_grp(self):
        if not mc.objExists(self.model.global_setup_grp):
            self.model.global_setup_grp = self._new_grp('setup', 'grp')
        return self.model.global_setup_grp

    @property
    def global_anim_grp(self):
        if not mc.objExists(self.model.global_anim_grp):
            self.model.global_anim_grp = self._new_grp('anim', 'grp')
        return self.model.global_anim_grp

    @property
    def system_grp(self):
        if not mc.objExists(self.model.system_grp):
            self.model.system_grp = self._new_grp(
                self.base_name, 'system', 'grp')
        return self.model.system_grp

    @system_grp.setter
    def system_grp(self, value):
        self.model.system_grp = value

    @property
    def anim_grp(self):
        if not mc.objExists(self.model.anim_grp):
            self.model.anim_grp = self._new_grp(self.base_name, 'anim', 'grp')
        return self.model.anim_grp

    @anim_grp.setter
    def anim_grp(self, value):
        self.model.anim_grp = value

    @property
    def aim_offset_grp(self):
        if not mc.objExists(self.model.aim_offset_grp):
            self.model.aim_offset_grp = self._new_grp('aim', 'offset', 'grp')
        return self.model.aim_offset_grp

    @aim_offset_grp.setter
    def aim_offset_grp(self, value):
        self.model.aim_offset_grp = value

    @property
    def build_system_grp(self):
        if not mc.objExists(self.model.build_system_grp):
            self.model.build_system_grp = self._new_grp(
                'build', 'system', 'grp')
        return self.model.build_system_grp

    @build_system_grp.setter
    def build_system_grp(self, value):
        self.model.build_system_grp = value

    @property
    def skin_geo_grp(self):
        if not mc.objExists(self.model.skin_geo_grp):
            self.model.skin_geo_grp = self._new_grp('skin', 'geo', 'grp')
        return self.model.skin_geo_grp

    @skin_geo_grp.setter
    def skin_geo_grp(self, value):
        self.model.skin_geo_grp = value

    @property
    def crv_grp(self):
        if not mc.objExists(self.model.crv_grp):
            self.model.crv_grp = self._new_grp('crv', 'grp')
        return self.model.crv_grp

    @crv_grp.setter
    def crv_grp(self, value):
        self.model.crv_grp = value

    @property
    def nurbs_grp(self):
        if not mc.objExists(self.model.nurbs_grp):
            self.model.nurbs_grp = self._new_grp('nurbs', 'grp')
        return self.model.nurbs_grp

    @nurbs_grp.setter
    def nurbs_grp(self, value):
        self.model.nurbs_grp = value

    @property
    def eyeball_loft_crv_grp(self):
        if not mc.objExists(self.model.eyeball_loft_crv_grp):
            self.model.eyeball_loft_crv_grp = self._new_grp(
                'eyeball', 'loft', 'crv', 'grp')
        return self.model.eyeball_loft_crv_grp

    @eyeball_loft_crv_grp.setter
    def eyeball_loft_crv_grp(self, value):
        self.model.eyeball_loft_crv_grp = value

    @property
    def default_orient_null(self):
        if not mc.objExists(self.model.default_orient_null):
            self.model.default_orient_null = self._new_grp(
                'default', 'orient', 'null')
        return self.model.default_orient_null

    @default_orient_null.setter
    def default_orient_null(self, value):
        self.model.default_orient_null = value

    @property
    def cornea_nurbs(self):
        return self.model.cornea_nurbs

    @cornea_nurbs.setter
    def cornea_nurbs(self, value):
        self.model.cornea_nurbs = value

    @property
    def cornea_node(self):
        return self.model.cornea_node

    @cornea_node.setter
    def cornea_node(self, value):
        self.model.cornea_node = value

    @property
    def cornea_skin_geo(self):
        return self.model.cornea_skin_geo

    @cornea_skin_geo.setter
    def cornea_skin_geo(self, value):
        self.model.cornea_skin_geo = value

    @property
    def eyeball_circle(self):
        return self.model.eyeball_circle

    @eyeball_circle.setter
    def eyeball_circle(self, value):
        self.model.eyeball_circle = value

    @property
    def eyeball_node(self):
        return self.model.eyeball_node

    @eyeball_node.setter
    def eyeball_node(self, value):
        self.model.eyeball_node = value

    # ______        _                _
    # | ___ \      (_)              | |
    # | |_/ / _ __  _ __   __  __ _ | |_   ___
    # |  __/ | '__|| |\ \ / / / _` || __| / _ \
    # | |    | |   | | \ V / | (_| || |_ |  __/
    # \_|    |_|   |_|  \_/   \__,_| \__| \___|
    def _set_name(self, *name_parts):
        name_parts = list(name_parts)
        name_parts.insert(0, self.base_name)
        return '_'.join(name_parts)

    def _set_node_name(self, node_type, core_name):
        # name_parts = list(name_parts)
        # name_parts.insert(0, self.base_name)
        # type_suffix = lib.TYPE_SUFFIXES.get(node_type)

        # name_parts.append(type_suffix)
        # return '_'.join(name_parts)
        return self.naming_convention.get_name(
            core_name=core_name, side=self.side, item_type=node_type)

    def _new_grp(self, *name_parts):
        group_name = self._set_name(*name_parts)
        return mc.group(em=True, n=group_name)

    def _new_global_grp(self, name):
        return mc.group(em=True, n=name)

    def _create_build_curves(self):
        """ Create every geometry used to build the final eye model."""
        # Cornea
        self.cornea_nurbs, self.cornea_node = mc.sphere(
            ax=self.up_axis, r=self.radius,
            s=self.definition, nsp=self.definition, ch=True,
            name=self._set_node_name('nurbsSurface', 'cornea'))
        self.cornea_skin_geo = convert_geometries.convert_nurbs_to_poly(
            self.cornea_nurbs)
        mc.polyNormalizeUV(self.cornea_skin_geo, pa=False)

        # Eyeball
        eyeball_ratio = self.attrs['eyeball']['ratio']
        self.eyeball_circle, self.eyeball_node = mc.circle(
            nr=self.up_axis, sw=180, r=self.radius * ratio )

    # ______         _      _  _
    # | ___ \       | |    | |(_)
    # | |_/ / _   _ | |__  | | _   ___
    # |  __/ | | | || '_ \ | || | / __|
    # | |    | |_| || |_) || || || (__
    # \_|     \__,_||_.__/ |_||_| \___|
    # def create_non_existing_groups(self, group_list):
    #     """."""
    #     groups = list(group_list)
    #     for i, group_name in enumerate(group_list):
    #         LOGGER.debug(
    #             "{}Checking if '{}' exists...".format(SPACE, group_name))
    #         if not mc.objExists(group_name):
    #             LOGGER.debug("{}Creating {}...".format(SPACE * 2, group_name))
    #             new_group = self._new_global_grp(group_name)

    #             LOGGER.debug(
    #                 "{}{} has been succesfully created.".format(
    #                     SPACE * 3, new_group))
    #             groups[i] = new_group
    #         else:
    #             groups[i] = group_name
    #     return groups

    def create_items(self):
        """Create as many items as necessary for the eye rig."""
        LOGGER.debug("{}Creating items...".format(SPACE))

        # Base grps

        self.system_grp = mc.parent(self.system_grp, self.global_setup_grp)
        self.anim_grp = mc.parent(self.anim_grp, self.global_anim_grp)

        # Build system grps

        self.aim_anim, self.aim_anim_node = mc.circle(
            nr=self.axis, ch=True, n=self._set_name('aim', 'anim'))
        self.eyeball_crv, self.eyeball_crv_node = mc.circle(
            nr=self.axis, ch=True, n=self._set_name('eyeball', 'crv'))
        self.pupil_crv, self.pupil_crv_node = mc.circle(
            nr=self.axis, ch=True, n=self._set_name('pupil', 'crv'))

        # Add null above aim_anim
        self.aim_anim_null = rig_tools.add_null(self.aim_anim)

        self.aim_anim_null = mc.parent(
            self.aim_anim_null, self.default_orient_null, r=True)

        # Offset aim_anim_null
        mc.xform(
            self.aim_anim_null,
            r=True,
            t=[self.sign * 10 * self.radius, 0, 0])

        self.aim_anim_null = mc.parent(
            self.aim_anim_null, self.anim_grp, a=True)
        self.eyeball_crv = mc.parent(
            self.eyeball_crv, self.aim_anim, r=True)
        self.pupil_crv = mc.parent(
            self.pupil_crv, self.aim_anim, r=True)

        self.build_system_grp = mc.parent(
            self.build_system_grp, self.system_grp)
        self.skin_geo_grp = mc.parent(self.skin_geo_grp, self.system_grp)
        self.crv_grp = mc.parent(self.crv_grp, self.build_system_grp)
        self.eyeball_loft_crv_grp = mc.parent(
            self.eyeball_loft_crv_grp, self.crv_grp)
        self._create_build_curves()

    def apply_setting(self, a, b, connect):
        """."""
        LOGGER.debug('a: {}'.format(a))
        LOGGER.debug('b: {}'.format(b))
        LOGGER.debug('connect: {}'.format(connect))
        if connect:
            LOGGER.debug('Connecting {} to {}...'.format(a, b))
            mc.connectAttr(a, b)
        else:
            LOGGER.debug('Setting value {} to attribute {}...'.format(b, a))
            mc.setAttr(a, b)

    def create_nodes(self):
        """."""
        LOGGER.debug("Creating nodes...")
        # pprint.pprint(creation_order)
        self.nodes = {}
        node_count = 0
        for node_type, node_names in self.creation_order:
            node_dict = {}
            self.nodes[node_type] = node_dict

            LOGGER.debug('{}node_type: {}'.format(SPACE, node_type))
            LOGGER.debug('{}node_names: {}'.format(SPACE, node_names))

            for node_name in node_names:
                LOGGER.info('{}node_name: {}'.format(SPACE * 2, node_name))
                node = mc.createNode(
                    node_type, name=self._set_node_name(node_type, node_name))
                LOGGER.debug(
                    '{}Succesfully created node: {}'.format(SPACE * 3, node))
                node_dict[node_name] = node
                node_count += 1
        LOGGER.debug(
            'All {} nodes have succesfully been created.'.format(node_count))

    def set_nodes(self):
        """."""
        LOGGER.debug("Setting nodes...")

        LOGGER.debug('self.node_settings:')
        pprint.pprint(self.node_settings)

        LOGGER.debug('self.nodes:')
        pprint.pprint(self.nodes)

        node_count = 0
        for node_type, node_data in self.node_settings.iteritems():
            LOGGER.debug('{}node_type: {}'.format(SPACE, node_type))
            LOGGER.debug('{}node_data: {}'.format(SPACE, node_data))
            for node_name, attribute_settings in node_data.iteritems():
                attribute_settings = node_data.get(node_name)
                LOGGER.debug('{}node_name: {}'.format(SPACE * 2, node_name))

                LOGGER.debug('{}attribute_settings:'.format(SPACE * 2))
                pprint.pprint(attribute_settings)

                LOGGER.debug('{}nodes[node_type]: {}'.format(
                    SPACE * 2, self.nodes.get(node_type)))

                node = self.nodes.get(node_type).get(node_name)
                LOGGER.debug('{}node: {}'.format(SPACE * 3, node))
                node_count += 1
                for _a, _b in attribute_settings:
                    LOGGER.debug('_a: {}'.format(_a))
                    LOGGER.debug('_b: {}'.format(_b))
                    a = None
                    b = None
                    LOGGER.debug('{}Defining a...'.format(SPACE * 3))
                    LOGGER.debug('{}type: {}'.format(SPACE * 4, type(_a)))
                    connect_both = False
                    if type(_a) in (unicode, str):
                        LOGGER.debug('{}_a[0]: {}'.format(SPACE * 5, _a[0]))
                        len_split = len(_a.split('.'))
                        LOGGER.debug(
                            '{}len_split: {}'.format(SPACE * 5, len_split))
                        if _a[0] == '.':
                            LOGGER.debug(
                                '{}using self for source'.format(SPACE * 5))
                            a = '{}{}'.format(node, _a)
                            LOGGER.debug('{}a: {}'.format(SPACE * 4, a))
                            connect_both = True
                        elif len_split > 1:
                            a = _a
                        else:
                            raise RuntimeError(
                                '_a term ({}) is of an unexpected form.'
                                .format(_a))
                    else:
                        a = _a
                    LOGGER.debug('{}a: {}'.format(SPACE * 4, a))

                    LOGGER.debug('{}Defining b...'.format(SPACE * 3))
                    LOGGER.debug('{}type: {}'.format(SPACE * 4, type(_b)))
                    if type(_b) in (unicode, str):
                        if _b[0] == '.':
                            LOGGER.debug('using self for dest')
                            b = '{}{}'.format(node, _b)
                            connect_both = True
                        elif len(_b.split('.')) > 1:
                            b = _b
                            connect_both = True
                    else:
                        b = _b
                        connect_both = False
                    LOGGER.debug('{}b: {}'.format(SPACE * 4, b))
                    LOGGER.debug('a: {}'.format(a))
                    LOGGER.debug('b: {}'.format(b))
                    LOGGER.debug('connect_both: {}'.format(connect_both))
                    self.apply_setting(a, b, connect_both)

        LOGGER.debug(
            'All {} nodes have succesfully been set.'.format(node_count))

    def add_attrs(self):
        """Add custom attributes to control eye shape aspect."""
        self.attrs = {}
        for part, attribute_settings in self.attr_settings:
            LOGGER.debug('part: {}'.format(part))
            LOGGER.debug('attribute_settings: {}'.format(attribute_settings))
            attributes.add_attr(
                self.aim_anim, 'separator', '_'.join([part, 'controls']))
            part_dict = {}
            self.attrs[part] = part_dict
            if attribute_settings:
                for attr, args in attribute_settings:
                    (min_value, max_value), dv = args
                    LOGGER.debug('{}attr: {}'.format(SPACE, attr))
                    LOGGER.debug('{}min_value: {}'.format(SPACE, min_value))
                    LOGGER.debug('{}max_value: {}'.format(SPACE, max_value))
                    LOGGER.debug('{}dv: {}'.format(SPACE, dv))

                    ln = '_'.join([part, attr])
                    LOGGER.debug('{}ln: {}'.format(SPACE, ln))

                    args_dict = {}
                    if min_value is not None:
                        args_dict['min_value'] = min_value
                    if max_value is not None:
                        args_dict['max_value'] = max_value
                    if dv is not None:
                        args_dict['dv'] = dv
                    LOGGER.debug(
                        '{}args_dict: {}'.format(SPACE * 3, args_dict))
                    new_attr = attributes.add_attr(
                        self.aim_anim, 'double', ln, **args_dict)
                    part_dict[attr] = new_attr

        LOGGER.debug('self.attrs:')
        pprint.pprint(self.attrs)

        LOGGER.debug('self.attrs: {}'.format(self.attrs['eye']['radius']))
        LOGGER.debug('Attributes have been sucessfully added.')

    def connect(self):
        """Connect."""
        connections = (
            (
                self.attrs['iris']['radius_dyn'],
                '.'.join([self.aim_anim_node, 'radius'])
            ),
            (
                self.attrs['eye']['radius'],
                '.'.join([self.eyeball_crv_node, 'radius'])
            ),
            (
                self.attrs['eye']['radius'],
                '.'.join([self.cornea_node, 'radius'])
            ),
            (
                self.attrs['eyeball']['radius'],
                '.'.join([self.eyeball_node, 'radius'])
            ),

        )

        for src, dest in connections:
            mc.connectAttr(src, dest)
