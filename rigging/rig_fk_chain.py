"""Rig Fk Chain Module."""
import logging
import pprint
import pymel.core as pm
from smks_core.utils.maya import decorators, lib as maya_lib
from smks_core.utils.maya import attributes, name as maya_name
from smks_core.rigging import name
from . import display, lib, rig_tools, maya_abstract


SPACE = ' ' * 4
DEFAULT_NAMING_CONVENTION = name.DEFAULT_NAMING_CONVENTION


class RigFkChain(maya_abstract.MayaAbstract):
    """RigFkChain Class."""

    DEFAULT_TYPE = 'joint'
    DEFAULT_ATTRS = (1,) * 3
    MULT_ATTR = str(name.get_mult_attr_name(
        naming_convention=DEFAULT_NAMING_CONVENTION))

    @classmethod
    def _get_mult_ratio_attr(cls, attr):
        """Return mult_ratio_attr from given attr."""
        return '_'.join([attr, cls.MULT_ATTR, 'ratio'])

    def __init__(self, *args, **kwargs):
        """Constructor."""
        super(RigFkChain, self).__init__()

        self.type = kwargs.get('type', self.DEFAULT_TYPE)
        self.attrs = kwargs.get('attrs', self.DEFAULT_ATTRS)
        self.direction = kwargs.get('direction', lib.DEFAULT_DIRECTION)
        self.masters = kwargs.get('masters', [])
        self.root_override = kwargs.get('root_override', None)
        self.add_mult = kwargs.get('add_mult', 0)
        self.default_mult_ratio = kwargs.get('default_mult_ratio', 1.0)

        self.items = []
        self.weights = []
        self.original_hierarchy = []

        # Checks
        if not self.masters:
            message = "Please provide at least one master item."
            logging.error(message)
            raise RuntimeError(message)

        logging.info('self.masters ({}):'.format(len(self.masters)))

    def _get_root(self):
        """identify self.root item and return errors if not appropriate"""
        self.root = self.masters[0]
        if self.root_override:
            self.root = self.root_override
        logging.info('self.root: {}'.format(self.root))

        if not self.root:
            message = "Please provide a root item first."
            logging.error(message)
            raise RuntimeError(message)

        if not pm.objExists(self.root):
            message = "Provided root '{}' does not exist.".format(self.root)
            logging.error(message)
            raise RuntimeError(message)
        logging.info('self.root: {}'.format(self.root))
        self.base_name = maya_name.get_base_name(self.root)
        logging.info('self.base_name: {}'.format(self.base_name))

    def _get_original_hierarchy(self):
        descendants = pm.listRelatives(self.root, ad=True)
        descendants.append(self.root)
        descendants.reverse()
        self.original_hierarchy = list(descendants)

    def _get_attr_names(self):
        logging.info('Getting self.attr_names...')
        attr_names = []
        for attr, attr_name in zip(
                self.attrs, ('translate', 'rotate', 'scale')):
            if attr:
                attr_names.append(attr_name)
        logging.info('{}attr_names: {}'.format(SPACE, attr_names))
        self.attr_names = list(attr_names)
        logging.info('{}self.attr_names: {}'.format(SPACE, self.attr_names))
        for _ in self.attr_names:
            logging.info('{}- {}'.format(SPACE * 2, _))

    def _get_items(self):
        # Get self.items from root
        logging.info('Getting self.items from root...')
        list_args = {'ad': True, 'fullPath': True}
        if self.type:
            logging.info('{}self.type is {}, adding it to list_args...'.format(
                SPACE, self.type))
            list_args['type'] = self.type
            logging.info('{}list_args: {}'.format(SPACE * 2, list_args))
        items = pm.listRelatives(self.root, **list_args)
        items.reverse()
        self.items = list(items)
        logging.info('{}self.items:'.format(SPACE))
        for _ in self.items:
            logging.info('{}- {}'.format(SPACE * 2, _))

    def _create_controllers(self):
        """Create Controllers for each master."""
        logging.info('Creating controllers...')
        # self._print_masters()
        self.controllers = rig_tools.rig_items(
            self.masters,
            shape_preset='Circle',
            add_nulls=True,
            base_name=self.base_name,
            direction=self.direction,
            scale=(1.1,) * 3,
            rig_mode='connection',
            force_parent=None)
        # self._print_masters()
        logging.info('{}Settings auto color on controllers...'.format(SPACE))
        display.set_auto_color(self.controllers)

        self.attrs_dict = {}
        if self.add_mult:
            for controller in self.controllers:
                logging.info(
                    "{}Multiplying controller '{}' attrs...".format(
                        SPACE * 2, controller))
                self.attrs_dict[str(controller)] = self._multiply_attrs(
                    controller, self.attr_names)
        # self._update_masters()
        logging.info('{}self.controllers:'.format(SPACE))
        for _ in self.controllers:
            logging.info('{}- {}'.format(SPACE * 2, _))

    def _get_controller_from_master(self, master):
        logging.info(
            "Indentifying master '{}'from self.masters...".format(master))
        index = self.masters.index(master)
        self._print_masters()
        if index is None:
            raise NameError(
                "Given master '{}' canot be found in self.masters list."
                .format(master))
        controller = self.controllers[index]
        return controller

    def _get_prev_next_attrs(self, prev_master, next_master, attr):
        logging.info('{}prev_master: {}'.format(SPACE, prev_master))
        logging.info('{}next_master: {}'.format(SPACE, next_master))
        logging.info('self.masters:')
        for master in self.masters:
            logging.info('{}- {}'.format(SPACE, master))
        master_attrs = []
        logging.info('{}Getting prev next attrs from ({}, {})...'.format(
            SPACE, prev_master, next_master))
        for master in (prev_master, next_master):
            logging.info('{}- {}'.format(SPACE * 2, master))
            if master is not None:
                logging.info(
                    '{}master is not None, getting controller from master...'
                    .format(SPACE * 3))
                controller = self._get_controller_from_master(master)
                logging.info('{}controller: {}'.format(SPACE * 4, controller))
                logging.info('{}self.attrs_dict:'.format(SPACE * 4))
                pprint.pprint(self.attrs_dict)
                attr_dict = self.attrs_dict.get(str(controller), {})
                logging.info('{}attr_dict: {}'.format(SPACE * 4, attr_dict))
                master_attr = attr_dict.get(str(attr), None)
                logging.info('{}master_attr: {}'.format(
                    SPACE * 4, master_attr))
            if master_attr is None:
                master_attr = pm.Attribute('.'.join([str(prev_master), attr]))
            logging.info('{}master_attr: {}'.format(SPACE, master_attr))
            master_attrs.append(master_attr)
        logging.info('master_attrs: {}'.format(master_attrs))
        return master_attrs

    def _get_weights(self, curr_item, prev_master, next_master, indent=0):
        """
        Return the previous and next weights.

        assuming that given items are all parented within the same hierarchy.
        """
        logging.info('self.original_hierarchy')
        for _ in self.original_hierarchy:
            logging.info('{}- {}'.format(SPACE * indent, _))
        logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
        logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
        logging.info('{}next_master: {}'.format(SPACE * indent, next_master))

        # next_master_full_path = pm.ls(next_master, long=True)[0]
        # next_master_full_path = next_master.longName()
        # parts = next_master_full_path.split('|')
        # logging.info('{}parts ({}):'.format(SPACE * indent, len(parts)))
        # for part in parts:
        #     logging.info('{}- {}'.format(SPACE * (1 + indent), part))

        prev_index = self.original_hierarchy.index(prev_master)
        curr_index = self.original_hierarchy.index(curr_item)
        next_index = self.original_hierarchy.index(next_master)

        logging.info('{}prev_index: {}'.format(SPACE * indent, prev_index))
        logging.info('{}curr_index: {}'.format(SPACE * indent, curr_index))
        logging.info('{}next_index: {}'.format(SPACE * indent, next_index))

        if not prev_index < curr_index < next_index:
            raise IndexError(
                'curr_index ({}) should be between prev ({}) and next ({}) '
                'index values'.format(curr_index, prev_index, next_index))

        curr_range = next_index - prev_index
        logging.info('{}curr_range: {}'.format(SPACE * indent, curr_range))

        prev_weight = float(next_index - curr_index) / curr_range
        next_weight = float(curr_index - prev_index) / curr_range

        logging.info(
            '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
        logging.info(
            '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
        return prev_weight, next_weight

    def _weight_attr(
            self,
            curr_item,
            attr,
            prev_master,
            next_master,
            indent=0):
        """
        Apply weighted rotations to given curr_item.

        based on prev and next items' position in the joint chain.
        """
        logging.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
        logging.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
        logging.info('{}next_master: {}'.format(SPACE * indent, next_master))
        logging.info('{}attr: {}'.format(SPACE * indent, attr))

        # curr_item_short = maya_name.get_item_short_name(curr_item)
        curr_item_short = curr_item.shortName()
        logging.info('{}curr_item_short: {}'.format(
            SPACE * indent, curr_item_short))

        prev_attr, next_attr = self._get_prev_next_attrs(
            prev_master, next_master, attr)
        logging.info('{}prev_attr: {}'.format(SPACE * indent, prev_attr))
        logging.info('{}next_attr: {}'.format(SPACE * indent, next_attr))

        # Check for previous connection
        current_item_attr = pm.Attribute(
            '{}.{}'.format(str(curr_item), str(attr)))
        if next_master is None:
            logging.info('current_item_attr: {}'.format(current_item_attr))
            split_attrs = attributes.split_attr(current_item_attr)
            for attr in split_attrs:
                attributes.break_connections(attr)

        # Create blendColors Node
        blend = pm.createNode(
            'blendColors', n='_'.join([curr_item_short, attr, 'blend']))

        if next_master:
            # curr_item_long = self._get_long_name(curr_item)
            prev_weight, next_weight = self._get_weights(
                curr_item, prev_master, next_master)
            logging.info(
                '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
            logging.info(
                '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
            # pm.setAttr('.'.join([blend, 'blender']), prev_weight)
            blend.blender.set(prev_weight)
            if next_master:
                # pm.connectAttr(next_attr, '.'.join([blend, 'color2']))
                pm.connectAttr(next_attr, blend.color2)
            else:
                # pm.setAttr(next_attr, 0, 0, 0)
                next_attr.set([0, 0, 0])
        else:
            # pm.setAttr('.'.join([blend, 'blender']), 1.0)
            blend.blender.set(1.0)

        # pm.connectAttr(prev_attr, '.'.join([blend, 'color1']))
        pm.connectAttr(prev_attr, blend.color1)
        if attr == 'translate':
            joint_attr = current_item_attr
            # curr_translate = pm.getAttr(joint_attr)[0]
            curr_translate = joint_attr.get()
            add_pma = pm.createNode(
                'plusMinusAverage',
                name='_'.join([str(curr_item_short), 'tr', 'add', 'pma']))
            # pm.connectAttr(
            #     '.'.join([blend, 'output']), '.'.join([add_pma, 'input3D[0]']))
            pm.connectAttr(blend.output, add_pma.input3D[0])
            # pm.setAttr(
            #     '.'.join([add_pma, 'input3D[1]']), *curr_translate)
            add_pma.input3D[1].set(curr_translate)
            # pm.connectAttr('.'.join([add_pma, 'output3D']), joint_attr)
            pm.connectAttr(add_pma.output3D, joint_attr)
        else:
            logging.info('attr: {}'.format(attr))
            # src_at = pm.Attribute('{}.{}'.format(str(blend), 'output'))

            dest_at = current_item_attr
            logging.info('{}Connecting {} -> {}'.format(
                SPACE * (1 + indent), blend.output, dest_at))
            pm.connectAttr(blend.output, dest_at)

    def _multiply_attr(self, item, attr, indent=0):
        """Create mult attrs on given item."""
        logging.info('{}multiplying attr {} on item {}...'.format(
            SPACE * (0 + indent), attr, item))
        caps_axes = [a.capitalize() for a in maya_lib.AXES]
        item_short = maya_name.get_item_short_name(item)

        # Create Custom Attributes
        logging.info('{}creating custom attributes...'.format(
            SPACE * (1 + indent)))
        logging.info('{}Adding separator...'.format(SPACE * (2 + indent)))
        attributes.add_separator(
            item_short, '_'.join([self.MULT_ATTR, str(attr), 'ctrl']))

        logging.info('{}Adding mult_ratio_attr...'.format(
            SPACE * (2 + indent)))
        mult_ratio_attr = attributes.add_attr(
            item,
            'double',
            self._get_mult_ratio_attr(attr),
            dv=self.default_mult_ratio)
        logging.info(
            '{}mult_ratio_attr: {}'.format(
                SPACE * (3 + indent), mult_ratio_attr))

        logging.info('{}Adding mult_attrs...'.format(SPACE))
        attr_name = '{}_{}'.format(self.MULT_ATTR, str(attr))
        logging.info('Adding attr: {} on item {}...'.format(attr_name, item))
        logging.info(
            "attributes.add_attr('{}', 'double3', '{}', children={})".format(
                item, attr_name, caps_axes))
        mult_attr = attributes.add_attr(
            item, 'double3', attr_name, children=caps_axes)
        logging.info('{}mult_attr: {}'.format(SPACE * (1 + indent), mult_attr))
        # mult_attr = pm.Attribute(mult_attrs[0])

        logging.info(
            '{}mult_attr: {}'.format(SPACE * (1 + indent), mult_attr))

        # Create Multiply Divide
        md = pm.createNode(
            'multiplyDivide', n='_'.join([item_short, attr, 'md']))
        source_attr = '{}.{}'.format(item, attr)
        pm.connectAttr(source_attr, md.input1)
        for axis in caps_axes:
            dest_attr = '{}.input2{}'.format(md, axis)
            logging.info(
                '{}Connecting mult_attr {} -> {}'.format(
                    SPACE * (1 + indent), mult_ratio_attr, dest_attr))
            pm.connectAttr(mult_ratio_attr, dest_attr)
        # pm.connectAttr('.'.join([md, 'output']), mult_attr)
        pm.connectAttr(md.output, mult_attr)
        return mult_attr

    def _multiply_attrs(self, item, attrs):
        """Multiply Attributes."""
        attrs_dict = {}
        for attr in attrs:
            attrs_dict[attr] = self._multiply_attr(item, attr)
        return attrs_dict

    def _print_masters(self):
        logging.info('self.masters:')
        for master in self.masters:
            logging.info('{}- {}'.format(SPACE, master))

    # def _update_masters(self):
    #     """Update masters_short and masters_long from self.masters list."""
    #     self.masters_short = []
    #     self.masters_long = []
    #     for master in self.masters:
    #         logging.info('{}- {}'.format(SPACE, master))
    #         self.masters_short.append(self._get_short_name(master))
    #         self.masters_long.append(self._get_long_name(master))

    # def _set_prev_master(self, item):
    #     self.prev_master = item
    #     self.prev_controller = self.controllers.index(self.items.index(item))

    def _weight_attrs(self, item, attrs, prev_master, next_master, indent=0):
        logging.info('{}weighting attributes...'.format(SPACE * (1 + indent)))
        logging.info('{}attrs: {}'.format(SPACE * (2 + indent), attrs))
        logging.info('{}prev_master: {}'.format(
            SPACE * (2 + indent), prev_master))
        logging.info('{}next_master: {}'.format(
            SPACE * (2 + indent), next_master))
        if prev_master is next_master:
            raise RuntimeError(
                'prev and next masters should not be the same ({}, {})'.format(
                    prev_master, next_master))
        for attr in attrs:
            self._weight_attr(
                item,
                attr=attr,
                prev_master=prev_master,
                next_master=next_master,
                indent=indent + 3)

    def _connect_attrs(self):
        # logging.info('self.masters:')
        # for i, master_name in enumerate(self.masters):
        #     logging.info('{}- [{}] {}'.format(SPACE, i, master_name))

        # logging.info('self.masters_long:')
        # for i, master_name in enumerate(self.masters_long):
        #     logging.info('{}- [{}] {}'.format(SPACE, i, master_name))

        # logging.info('self.masters_short:')
        # for i, master_name in enumerate(self.masters_short):
        #     logging.info('{}- [{}] {}'.format(SPACE, i, master_name))

        # Init masters
        masters_amount = len(self.masters)
        # prev_master = self.masters_long[0]
        prev_master = self.masters[0]
        next_master = self.masters[1] if masters_amount > 1 else None
        for i, item in enumerate(self.items):
            logging.info('{}- {}'.format(SPACE, item))
            # item_long = self._get_long_name(item)
            smart_next_master = None
            if item in self.masters:
                logging.info('{}item_long is a declared master'.format(
                    SPACE * 2))
                prev_master = item
                logging.info(
                    '{}prev_master: {}'.format(SPACE * 3, prev_master))
                prev_master_index = self.masters.index(item)
                logging.info(
                    '{}prev_master_index: {}'.format(
                        SPACE * 3, prev_master_index))
                logging.info(
                    "{}Getting next_master index...".format(SPACE * 2))
                logging.info(
                    "{}Calculating next_master's index...".format(SPACE * 2))
                next_master_index = prev_master_index + 1

                logging.info('{}next_master_index: {}/{}'.format(
                    SPACE * 3, next_master_index, masters_amount))

                next_master = None
                if next_master_index < masters_amount:
                    next_master = self.masters[next_master_index]
                logging.info(
                    '{}next_master: {}'.format(SPACE * 3, next_master))
            else:
                smart_next_master = next_master
            self._weight_attrs(
                item,
                self.attr_names, prev_master, smart_next_master, indent=3)

    @decorators.undoable
    def run(self):
        """Rig Fk Chain."""
        selected_items = pm.ls(sl=True)
        pm.select(clear=True)

        self._get_root()
        self._get_original_hierarchy()
        self._get_attr_names()
        self._get_items()
        self._create_controllers()
        self._connect_attrs()

        pm.select(selected_items, replace=True)
        logging.info('rig_fk_chain has been completed succesfully.')
