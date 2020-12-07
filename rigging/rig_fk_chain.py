"""Rig Fk Chain Module."""
import logging
import maya.cmds
from smks_core.utils.maya import lib as maya_lib
from smks_core.utils.maya import attributes, name as maya_name
from smks_core.rigging import name, naming_conventions as nc
from . import display, lib, rig_tools, maya_abstract


SPACE = ' ' * 4
DEFAULT_NAMING_CONVENTION = nc.NamingConvention()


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

    @classmethod
    def _get_weights(cls, curr_item, prev_master, next_master, indent=0):
        """
        Return the previous and next weights.

        assuming that given items are all parented within the same hierarchy.
        """
        logging.debug('{}curr_item: {}'.format(SPACE * indent, curr_item))
        logging.debug('{}prev_master: {}'.format(SPACE * indent, prev_master))
        logging.debug('{}next_master: {}'.format(SPACE * indent, next_master))

        next_master_full_path = maya.cmds.ls(next_master, long=True)[0]
        parts = next_master_full_path.split('|')
        logging.debug('{}parts ({}):'.format(SPACE * indent, len(parts)))
        for part in parts:
            logging.debug('{}- {}'.format(SPACE * (1 + indent), part))

        prev_index = parts.index(cls._get_short_name(prev_master))
        curr_index = parts.index(cls._get_short_name(curr_item))
        next_index = parts.index(cls._get_short_name(next_master))

        logging.debug('{}prev_index: {}'.format(SPACE * indent, prev_index))
        logging.debug('{}curr_index: {}'.format(SPACE * indent, curr_index))
        logging.debug('{}next_index: {}'.format(SPACE * indent, next_index))

        curr_range = next_index - prev_index
        logging.debug('{}curr_range: {}'.format(SPACE * indent, curr_range))

        prev_weight = float(next_index - curr_index) / curr_range
        next_weight = float(curr_index - prev_index) / curr_range

        logging.debug(
            '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
        logging.debug(
            '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
        return prev_weight, next_weight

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

        # Checks
        if not self.masters:
            message = "Please provide at least one master item."
            logging.error(message)
            raise RuntimeError(message)

        logging.debug('self.masters ({}):'.format(len(self.masters)))

    def _get_root(self):
        self.root = self.masters[0]
        if self.root_override:
            self.root = self.root_override
        logging.debug('self.root: {}'.format(self.root))
        if not self.root:
            message = "Please provide a root item first."
            logging.error(message)
            raise RuntimeError(message)
        if not maya.cmds.objExists(self.root):
            message = "Provided root '{}' does not exist.".format(self.root)
            logging.error(message)
            raise RuntimeError(message)
        logging.debug('self.root: {}'.format(self.root))
        self.base_name = maya_name.get_base_name(self.root)
        logging.debug('self.base_name: {}'.format(self.base_name))

    def _get_controller_from_master(self, master):
        logging.debug(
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
        logging.debug('{}prev_master: {}'.format(SPACE, prev_master))
        logging.debug('{}next_master: {}'.format(SPACE, next_master))
        logging.debug('self.masters:')
        for master in self.masters:
            logging.debug('{}- {}'.format(SPACE, master))
        master_attrs = []
        for master in (prev_master, next_master):
            if master:
                controller = self._get_controller_from_master(master)
                attr_dict = self.attrs_dict.get(controller, None)
                master_attr = attr_dict.get(attr, None)
            if not master_attr:
                master_attr = '.'.join([prev_master, attr])
            master_attrs.append(master_attr)
        return master_attrs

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
        logging.debug('{}curr_item: {}'.format(SPACE * indent, curr_item))
        logging.debug('{}prev_master: {}'.format(SPACE * indent, prev_master))
        logging.debug('{}next_master: {}'.format(SPACE * indent, next_master))
        logging.debug('{}attr: {}'.format(SPACE * indent, attr))

        curr_item_short = maya_name.get_item_short_name(curr_item)

        prev_attr, next_attr = self._get_prev_next_attrs(
            prev_master, next_master, attr)
        logging.debug('{}prev_attr: {}'.format(SPACE * indent, prev_attr))
        logging.debug('{}next_attr: {}'.format(SPACE * indent, next_attr))

        # Check for previous connection
        current_item_attr = '.'.join([curr_item, attr])
        if next_master is None:
            logging.debug('current_item_attr: {}'.format(current_item_attr))
            split_attrs = attributes.split_attr(current_item_attr)
            for attr in split_attrs:
                attributes.break_connections(attr)

        # Create blendColors Node
        blend = maya.cmds.createNode(
            'blendColors', n='_'.join([curr_item_short, attr, 'blend']))

        if next_master:
            curr_item_long = self._get_long_name(curr_item)
            prev_weight, next_weight = self._get_weights(
                curr_item_long, prev_master, next_master)
            logging.debug(
                '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
            logging.debug(
                '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
            maya.cmds.setAttr('.'.join([blend, 'blender']), prev_weight)
            if next_master:
                maya.cmds.connectAttr(next_attr, '.'.join([blend, 'color2']))
            else:
                maya.cmds.setAttr(next_attr, 0, 0, 0)
        else:
            maya.cmds.setAttr('.'.join([blend, 'blender']), 1.0)

        maya.cmds.connectAttr(prev_attr, '.'.join([blend, 'color1']))
        if attr == 'translate':
            joint_attr = current_item_attr
            curr_translate = maya.cmds.getAttr(joint_attr)[0]
            add_pma = maya.cmds.createNode(
                'plusMinusAverage',
                name='_'.join([curr_item_short, 'tr', 'add', 'pma']))
            maya.cmds.connectAttr(
                '.'.join([blend, 'output']), '.'.join([add_pma, 'input3D[0]']))
            maya.cmds.setAttr(
                '.'.join([add_pma, 'input3D[1]']), *curr_translate)
            maya.cmds.connectAttr('.'.join([add_pma, 'output3D']), joint_attr)
        else:
            logging.debug('attr: {}'.format(attr))
            src_at = '.'.join([blend, 'output'])
            dest_at = current_item_attr
            logging.debug('{}Connecting {} -> {}'.format(
                SPACE * (1 + indent), src_at, dest_at))
            maya.cmds.connectAttr(src_at, dest_at)

    def _multiply_attr(self, item, attr, indent=0):
        """Create mult attrs on given item."""
        caps_axes = [a.capitalize() for a in maya_lib.AXES]
        item_short = maya_name.get_item_short_name(item)

        # Create Custom Attributes
        attributes.add_separator(
            item_short, '_'.join([self.MULT_ATTR, attr, 'ctrl']))
        mult_ratio_attr = attributes.add_attr(
            item,
            'double',
            self._get_mult_ratio_attr(attr),
            dv=self.default_mult_ratio)
        logging.debug(
            '{}mult_ratio_attr: {}'.format(
                SPACE * (1 + indent), mult_ratio_attr))

        mult_attrs = attributes.add_attr(
            item, 'double3', '_'.join(
                [self.MULT_ATTR, attr]), children=caps_axes)
        logging.debug(
            '{}mult_attrs: {}'.format(SPACE * (1 + indent), mult_attrs))
        mult_attr = mult_attrs[0]
        logging.debug(
            '{}mult_attr: {}'.format(SPACE * (1 + indent), mult_attr))

        # Create Multiply Divide
        md = maya.cmds.createNode(
            'multiplyDivide', n='_'.join([item_short, attr, 'md']))
        source_attr = '.'.join([item, attr])
        maya.cmds.connectAttr(source_attr, '.'.join([md, 'input1']))
        for axis in caps_axes:
            dest_attr = '.'.join([md, 'input2{}'.format(axis)])
            logging.debug(
                '{}Connecting mult_attr {} -> {}'.format(
                    SPACE * (1 + indent), mult_ratio_attr, dest_attr))
            maya.cmds.connectAttr(mult_ratio_attr, dest_attr)
        maya.cmds.connectAttr('.'.join([md, 'output']), mult_attr)
        return mult_attr

    def _multiply_attrs(self, item, attrs):
        """Multiply Attributes."""
        attrs_dict = {}
        for attr in attrs:
            attrs_dict[attr] = self._multiply_attr(item, attr)
        return attrs_dict

    def _get_attr_names(self):
        attr_names = []
        for attr, attr_name in zip(
                self.attrs, ('translate', 'rotate', 'scale')):
            if attr:
                attr_names.append(attr_name)
        logging.debug('attr_names: {}'.format(attr_names))
        self.attr_names = list(attr_names)

    def _get_items(self):
        # Get self.items from root
        list_args = {'ad': True, 'fullPath': True}
        if self.type:
            list_args['type'] = self.type
        items = maya.cmds.listRelatives(
            self.root, **list_args)
        items.reverse()
        self.items = list(items)

    def _print_masters(self):
        logging.debug('self.masters:')
        for master in self.masters:
            logging.debug('{}- {}'.format(SPACE, master))

    def _update_masters(self):
        """Update masters_short and masters_long from self.masters list."""
        self.masters_short = []
        self.masters_long = []
        for master in self.masters:
            logging.debug('{}- {}'.format(SPACE, master))
            self.masters_short.append(self._get_short_name(master))
            self.masters_long.append(self._get_long_name(master))

    def _create_controllers(self):
        """Create Controllers for each master."""
        logging.debug('Creating controllers...')
        # self._print_masters()
        self.controllers, self.masters = rig_tools.rig_items(
            self.masters,
            shape_preset='Circle',
            add_nulls=True,
            base_name=self.base_name,
            direction=self.direction,
            scale=(1.1,) * 3,
            rig_mode='connection',
            force_parent=None)
        # self._print_masters()
        logging.debug('Settings auto color on controllers...')
        display.set_auto_color(self.controllers)

        self.attrs_dict = {}
        if self.add_mult:
            for controller in self.controllers:
                logging.debug(
                    "Multiplying controller '{}' attrs...".format(controller))
                self.attrs_dict[controller] = self._multiply_attrs(
                    controller, self.attr_names)
        self._update_masters()

    def _set_prev_master(self, item):
        self.prev_master = item
        self.prev_controller = self.controllers.index(self.items.index(item))

    def _weight_attrs(self, item, attrs, prev_master, next_master, indent=0):
        logging.debug('{}weighting attributes...'.format(SPACE * (1 + indent)))
        logging.debug('{}attrs: {}'.format(SPACE * (2 + indent), attrs))
        logging.debug('{}prev_master: {}'.format(
            SPACE * (2 + indent), prev_master))
        logging.debug('{}next_master: {}'.format(
            SPACE * (2 + indent), next_master))
        for attr in attrs:
            self._weight_attr(
                item,
                attr=attr,
                prev_master=prev_master,
                next_master=next_master,
                indent=indent + 3)

    def _connect_attrs(self):
        logging.debug('self.masters:')
        for i, name in enumerate(self.masters):
            logging.debug('{}- [{}] {}'.format(SPACE, i, name))

        logging.debug('self.masters_long:')
        for i, name in enumerate(self.masters_long):
            logging.debug('{}- [{}] {}'.format(SPACE, i, name))

        logging.debug('self.masters_short:')
        for i, name in enumerate(self.masters_short):
            logging.debug('{}- [{}] {}'.format(SPACE, i, name))

        # Init masters
        masters_amount = len(self.masters)
        prev_master = self.masters_long[0]
        next_master = None
        if masters_amount > 1:
            next_master = self.masters_long[1]
        for i, item in enumerate(self.items):
            logging.debug('{}- {}'.format(SPACE, item))
            item_long = self._get_long_name(item)
            smart_next_master = None
            if item_long in self.masters_long:
                logging.debug('{}item_long is a declared master'.format(
                    SPACE * 2))
                prev_master = item_long
                logging.debug(
                    '{}prev_master: {}'.format(SPACE * 3, prev_master))
                prev_master_index = self.masters.index(item_long)
                logging.debug(
                    '{}prev_master_index: {}'.format(
                        SPACE * 3, prev_master_index))
                logging.debug(
                    "{}Getting next_master index...".format(SPACE * 2))
                logging.debug(
                    "{}Calculating next_master's index...".format(SPACE * 2))
                next_master_index = prev_master_index + 1

                logging.debug('{}next_master_index: {}/{}'.format(
                    SPACE * 3, next_master_index, masters_amount))

                next_master = None
                if next_master_index < masters_amount:
                    next_master = self.masters[next_master_index]
                logging.debug(
                    '{}next_master: {}'.format(SPACE * 3, next_master))
            else:
                smart_next_master = next_master
            self._weight_attrs(
                item_long,
                self.attr_names,
                prev_master,
                smart_next_master,
                indent=3)

    def run(self):
        """Rig Fk Chain."""
        maya.cmds.undoInfo(openChunk=True)
        selected_items = maya.cmds.ls(sl=True)
        maya.cmds.select(clear=True)
        try:
            self._get_root()
            self._get_attr_names()
            self._get_items()
            self._create_controllers()
            self._connect_attrs()
            logging.debug('rig_fk_chain has been completed succesfully.')
        finally:
            maya.cmds.select(selected_items, replace=True)
            maya.cmds.undoInfo(closeChunk=True)
