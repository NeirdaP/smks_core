"""Rig Fk Chain Module."""
import pymel.core as pm
import maya.cmds as mc

from smks_core.logging import LOGGER, SPACE
from smks_core.naming_conventions import DEFAULT_NAMING_CONVENTION
from smks_core.rigging.shapes_lib import ShapePresets

from smks_core.utils.maya import attributes
from smks_core.utils.maya.axes import AXES
from smks_core.utils.maya import decorators
from smks_core.utils.maya import naming as maya_name
from smks_core.utils.maya.attributes.add import add_attr, add_separator
from smks_core.utils.maya.attributes import connections

from smks_core.rigging import (display, rig_tools, maya_abstract, naming,
                               DEFAULT_AIM_AXIS)
from smks_core.rigging.rig_tools import add_nulls, add_null
from smks_core.rigging.shapes import update_with_nurbs


def rig_fk_chain(leader=None, anims=tuple(),
                 shape_direction=DEFAULT_AIM_AXIS,
                 shape_preset=ShapePresets.SPHERE):
    """
    Grants similar results as Pymonk FkChainRigBuilder starting from an
    already existing rigged fk chain.
    The last controller is used as the leader and drives the rotations and
    scales of all the parent fk controllers in the chain through an extra
    connected null that is added between the controller and its original
    parent null.
    A custom attribute is also added to display or hide the parent
    controllers' shapes.
    :param leader: animation controller meant to drive the other anims'
    rotations.
    :param anims: animation controllers meant to be driven by leader's
    rotations.
    :param shape_direction: main axis of the fk chain (default is Y, (0, 1, 0)).
    :param shape_preset: name of the shape preset (default is 'Sphere').
    :return: None
    """
    if not leader and not anims:
        selected_items = pm.ls(sl=True, type='transform')
        leader = selected_items[-1]
        anims = selected_items[:-1]
    assert leader, (f'Expected a leader anim controller, got: {leader} of type '
                    f'{type(leader)}.')
    assert anims, (f'Expected anims controllers, got: {anims} of type '
                    f'{type(anims)}.')
    offset_visibility_attr = add_attr(leader, 'bool', ln='offset_visibility')
    results = update_with_nurbs((leader,),  replace=True,
                                shape_direction=shape_direction,
                                shape_preset=shape_preset)

    for anim in anims:
        shapes = anim.getShapes()
        for shape in shapes:
            pm.connectAttr(offset_visibility_attr, shape.v)
    connected_nulls = add_nulls(anims, extra_part='connected')
    for null in connected_nulls:
        pm.connectAttr(leader.r, null.r)
        pm.connectAttr(leader.s, null.s)

def add_remote_skin_connect_nulls(joints):
    for joint in joints:
        LOGGER.info(f'Creating connected null for joint: {joint}')
        connected_null = add_null(joint, extra_part='connected',
                                  ignore_connected_attrs=True)
        LOGGER.info(f'connected_null: {connected_null}')

        LOGGER.info(f'Getting anim_null_name from joint: {joint}...')
        connected_null_name = connected_null.nodeName()
        anim_null_name = connected_null_name.replace('_skin_', '_anim_')
        LOGGER.info(f'anim_null_name: {anim_null_name}')
        assert anim_null_name != connected_null_name, (
            f'Expected a different name for anim_null_name and '
            f'connected_null_name, got: {anim_null_name} '
            f'({connected_null_name}).')
        anim_nulls = pm.ls(anim_null_name)
        amount = len(anim_nulls)
        assert amount == 1, (f'Expected only one matching anim_null, '
                             f'got {amount}: {anim_nulls}')
        anim_null = anim_nulls[0]
        pm.connectAttr(anim_null.t, connected_null.t)
        pm.connectAttr(anim_null.r, connected_null.r)
        pm.connectAttr(anim_null.s, connected_null.s)




class RigFkChain(maya_abstract.MayaAbstract):
    """RigFkChain Class."""

    DEFAULT_TYPE = 'joint'
    DEFAULT_ATTRS = (1,) * 3
    MULT_ATTR = str(naming.get_mult_attr_name(
        naming_convention=DEFAULT_NAMING_CONVENTION))

    @staticmethod
    def _get_callback_name(callback_name):
        if callback_name[0] == '_':
            callback_name = callback_name[1:]
        core_name = callback_name.split('.')[-1]
        name_parts = core_name.split('_')
        # if name_parts == '':
        #     del(name_parts[0])
        # name_parts[0] = name_parts[0] + 'ing'
        return ' '.join(name_parts)

    @classmethod
    def _get_mult_ratio_attr(cls, attr):
        """Return mult_ratio_attr from given attr."""
        return '_'.join([attr, cls.MULT_ATTR, 'ratio'])

    def __init__(
            self, naming_convention=DEFAULT_NAMING_CONVENTION, *args, **kwargs):
        """Constructor."""
        super().__init__()

        self.type = kwargs.get('type', self.DEFAULT_TYPE)
        self.attrs = kwargs.get('attrs', self.DEFAULT_ATTRS)
        self.direction = kwargs.get('direction', DEFAULT_AIM_AXIS)
        self.masters = kwargs.get('masters', [])
        self.root_override = kwargs.get('root_override', None)
        self.default_mult_ratio = kwargs.get('default_mult_ratio', 1.0)
        self.items_sequence = kwargs.get('items_sequence', [])
        self.add_mult = kwargs.get('add_mult', 0)
        self.add_controllers = kwargs.get('add_controllers', 0)
        self.naming_convention = naming_convention

        self.items = []
        self.weights = []
        self.original_hierarchy = []
        self.progress = 0
        self.multiplier = 1000

        # Checks
        if not self.masters:
            message = "Please provide at least one master item."
            LOGGER.error(message)
            raise RuntimeError(message)

        LOGGER.info('self.masters ({}):'.format(len(self.masters)))

    def _get_root(self):
        """identify self.root item and return errors if not appropriate"""
        self.root = self.masters[0]
        if self.root_override:
            self.root = self.root_override
        LOGGER.info('self.root: {}'.format(self.root))

        if not self.root:
            message = "Please provide a root item first."
            LOGGER.error(message)
            raise RuntimeError(message)

        if not pm.objExists(self.root):
            message = "Provided root '{}' does not exist.".format(self.root)
            LOGGER.error(message)
            raise RuntimeError(message)
        LOGGER.info('self.root: {}'.format(self.root))
        # self.base_name = maya_name.get_base_name(self.root)
        self.base_name = self.naming_convention.get_core_name(self.root)
        LOGGER.info('self.base_name: {}'.format(self.base_name))

    def _get_original_hierarchy(self):
        descendants = pm.listRelatives(self.root, ad=True)
        descendants.append(self.root)
        descendants.reverse()
        self.original_hierarchy = list(descendants)

    def _check_hierarchy(self):
        for item in self.original_hierarchy:
            tolerance = 0.00001
            for value in item.r.get():
                if not -tolerance < value < tolerance:
                    raise RuntimeError(
                        'Expected 0 rotation values but got {} on item {}'
                        .format(value, item))

    def _get_attr_names(self):
        LOGGER.info('Getting self.attr_names...')
        attr_names = []
        for attr, attr_name in zip(
                self.attrs, ('translate', 'rotate', 'scale')):
            if attr:
                if not self.add_controllers and attr_name == 'translate':
                    LOGGER.info(
                        'Skipping translate since add_controllers is {}'
                        .format(self.add_controllers))
                    continue
                attr_names.append(attr_name)
        LOGGER.info('{}attr_names: {}'.format(SPACE, attr_names))
        self.attr_names = list(attr_names)
        LOGGER.info('{}self.attr_names: {}'.format(SPACE, self.attr_names))
        for _ in self.attr_names:
            LOGGER.info('{}- {}'.format(SPACE * 2, _))

    def _get_items(self):
        if self.items_sequence:
            self.items = list(self.items_sequence)
        else:
            # Get self.items from root
            LOGGER.info('Getting self.items from root...')
            list_args = {'ad': True, 'fullPath': True}
            if self.type:
                LOGGER.info(
                    '{}self.type is {}, adding it to list_args...'.format(
                        SPACE, self.type))
                list_args['type'] = self.type
                LOGGER.info('{}list_args: {}'.format(SPACE * 2, list_args))
            items = pm.listRelatives(self.root, **list_args)
            items.reverse()
            self.items = list(items)
            LOGGER.info('{}self.items:'.format(SPACE))
            for _ in self.items:
                LOGGER.info('{}- {}'.format(SPACE * 2, _))

    def _create_controllers(self):
        """Create Controllers for each master."""

        # self._print_masters()
        LOGGER.info('add_controllers is set to {}'.format(
            self.add_controllers))

        if self.add_controllers:
            LOGGER.info('Creating controllers...')
            self.controllers = rig_tools.rig_items(
                self.masters,
                shape_preset='Circle',
                add_nulls=True,
                # base_name=self.base_name,
                base_name='',
                direction=self.direction,
                scale=(1.1,) * 3,
                rig_mode='connection',
                force_parent=None)
            # self._print_masters()
        else:
            LOGGER.info('Using masters as controllers.')
            self.controllers = list(self.masters)

        LOGGER.info('{}Settings auto color on controllers...'.format(SPACE))
        display.set_auto_color(self.controllers)

        # self._update_masters()
        LOGGER.info('{}self.controllers:'.format(SPACE))
        for _ in self.controllers:
            LOGGER.info('{}- {}'.format(SPACE * 2, _))

    def _multiply_attrs(self):
        step = float(1000) / len(self.masters)
        self.attrs_dict = {}
        if self.add_mult:
            for controller in self.controllers:
                LOGGER.info(
                    "{}Multiplying controller '{}' attrs...".format(
                        SPACE * 2, controller))
                self.attrs_dict[str(controller)] = self._multiply_item_attrs(
                    controller, self.attr_names)
                self.progress += step
                mc.progressWindow(
                    edit=True,
                    progress=self.progress,
                    status='Multiplying Attrs...')

    def _get_controller_from_master(self, master):
        LOGGER.info(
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
        LOGGER.info('{}prev_master: {}'.format(SPACE, prev_master))
        LOGGER.info('{}next_master: {}'.format(SPACE, next_master))
        LOGGER.info('self.masters:')
        for master in self.masters:
            LOGGER.info('{}- {}'.format(SPACE, master))
        master_attrs = []
        LOGGER.info('{}Getting prev next attrs from ({}, {})...'.format(
            SPACE, prev_master, next_master))

        master_attr = None
        for master in (prev_master, next_master):
            LOGGER.info('{}- {}'.format(SPACE * 2, master))
            if master is not None:
                LOGGER.info(
                    '{}master is not None, getting controller from master...'
                    .format(SPACE * 3))
                controller = self._get_controller_from_master(master)
                LOGGER.info('{}controller: {}'.format(SPACE * 4, controller))
                LOGGER.info('{}self.attrs_dict:'.format(SPACE * 4))
                # pprint.pprint(self.attrs_dict)
                attr_dict = self.attrs_dict.get(str(controller), {})
                LOGGER.info('{}attr_dict: {}'.format(SPACE * 4, attr_dict))
                master_attr = attr_dict.get(str(attr), None)
                LOGGER.info('{}master_attr: {}'.format(
                    SPACE * 4, master_attr))
            if master_attr is None:
                master_attr = pm.Attribute('.'.join([str(prev_master), attr]))
            LOGGER.info('{}master_attr: {}'.format(SPACE, master_attr))
            master_attrs.append(master_attr)
        LOGGER.info('master_attrs: {}'.format(master_attrs))
        return master_attrs

    def _get_weights(self, curr_item, prev_master, next_master, indent=0):
        """
        Return the previous and next weights.

        assuming that given items are all parented within the same hierarchy.
        """
        # LOGGER.info('self.original_hierarchy')
        LOGGER.info('self.items')
        # for _ in self.original_hierarchy:
        for _ in self.items:
            LOGGER.info('{}- {}'.format(SPACE * indent, _))
        LOGGER.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
        LOGGER.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
        LOGGER.info('{}next_master: {}'.format(SPACE * indent, next_master))

        # prev_index = self.original_hierarchy.index(prev_master)
        # curr_index = self.original_hierarchy.index(curr_item)
        # next_index = self.original_hierarchy.index(next_master)
        prev_index = self.items.index(prev_master)
        curr_index = self.items.index(curr_item)
        next_index = self.items.index(next_master)

        LOGGER.info('{}prev_index: {}'.format(SPACE * indent, prev_index))
        LOGGER.info('{}curr_index: {}'.format(SPACE * indent, curr_index))
        LOGGER.info('{}next_index: {}'.format(SPACE * indent, next_index))

        if not prev_index < curr_index < next_index:
            raise IndexError(
                'curr_index ({}) should be between prev ({}) and next ({}) '
                'index values'.format(curr_index, prev_index, next_index))

        curr_range = next_index - prev_index
        LOGGER.info('{}curr_range: {}'.format(SPACE * indent, curr_range))

        prev_weight = float(next_index - curr_index) / curr_range
        next_weight = float(curr_index - prev_index) / curr_range

        LOGGER.info(
            '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
        LOGGER.info(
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
        LOGGER.info('{}curr_item: {}'.format(SPACE * indent, curr_item))
        LOGGER.info('{}prev_master: {}'.format(SPACE * indent, prev_master))
        LOGGER.info('{}next_master: {}'.format(SPACE * indent, next_master))
        LOGGER.info('{}attr: {}'.format(SPACE * indent, attr))

        if curr_item in (prev_master, next_master):
            LOGGER.info(
                'Skipping curr_item {} for it is a declared master.'.format(
                    curr_item))
            return

        curr_item_short = curr_item.shortName()
        LOGGER.info('{}curr_item_short: {}'.format(
            SPACE * indent, curr_item_short))

        prev_attr, next_attr = self._get_prev_next_attrs(
            prev_master, next_master, attr)
        LOGGER.info('{}prev_attr: {}'.format(SPACE * indent, prev_attr))
        LOGGER.info('{}next_attr: {}'.format(SPACE * indent, next_attr))

        lock_attrs = [prev_attr, next_attr]

        # Check for previous connection
        current_item_attr = pm.Attribute(
            '{}.{}'.format(str(curr_item), str(attr)))
        if next_master is None:
            LOGGER.info('current_item_attr: {}'.format(current_item_attr))
            split_attrs = attributes.split_attr(current_item_attr)
            for attr in split_attrs:
                connections.break_connections(attr)

        # Create blendColors Node
        blend = pm.createNode(
            'blendColors', n='_'.join([curr_item_short, attr, 'blend']))

        if next_master:
            prev_weight, next_weight = self._get_weights(
                curr_item, prev_master, next_master)
            LOGGER.info(
                '{}prev_weight: {}'.format(SPACE * (1 + indent), prev_weight))
            LOGGER.info(
                '{}next_weight: {}'.format(SPACE * (1 + indent), next_weight))
            blend.blender.set(prev_weight)
            if next_master:
                pm.connectAttr(next_attr, blend.color2)
            else:
                next_attr.set([0, 0, 0])
        else:
            blend.blender.set(1.0)

        pm.connectAttr(prev_attr, blend.color1)
        if attr == 'translate':
            joint_attr = current_item_attr
            curr_translate = joint_attr.get()
            add_pma = pm.createNode(
                'plusMinusAverage',
                name='_'.join([str(curr_item_short), 'tr', 'add', 'pma']))
            pm.connectAttr(blend.output, add_pma.input3D[0])
            add_pma.input3D[1].set(curr_translate)
            pm.connectAttr(add_pma.output3D, joint_attr)
            lock_attrs.append(joint_attr)
        else:
            LOGGER.info('attr: {}'.format(attr))
            dest_at = current_item_attr
            LOGGER.info('{}Connecting {} -> {}'.format(
                SPACE * (1 + indent), blend.output, dest_at))
            pm.connectAttr(blend.output, dest_at)
            lock_attrs.append(dest_at)

        LOGGER.info('Locking {}attrs ...'.format(len(lock_attrs)))
        for attr in lock_attrs:
            LOGGER.info('{}- {}'.format(SPACE, attr))
            if self.add_controllers:
                attr.set(lock=True)
            else:
                LOGGER.info('Skipping lock_attr on {}'.format(attr))

    def _multiply_attr(self, item, attr, indent=0):
        """Create mult attrs on given item."""
        LOGGER.info('{}multiplying attr {} on item {}...'.format(
            SPACE * (0 + indent), attr, item))
        caps_axes = [a.capitalize() for a in AXES]
        item_short = maya_name.get_item_short_name(item)

        # Create Custom Attributes
        LOGGER.info('{}creating custom attributes...'.format(
            SPACE * (1 + indent)))
        LOGGER.info('{}Adding separator...'.format(SPACE * (2 + indent)))
        add_separator(item_short, '_'.join([self.MULT_ATTR, str(attr), 'ctrl']))

        LOGGER.info('{}Adding mult_ratio_attr...'.format(SPACE * (2 + indent)))
        mult_ratio_attr = add_attr(item, 'double',
                                   self._get_mult_ratio_attr(attr),
                                   dv=self.default_mult_ratio)
        LOGGER.info('{}mult_ratio_attr: {}'.format(SPACE * (3 + indent),
                                                   mult_ratio_attr))

        LOGGER.info(f'{SPACE}Adding mult_attrs...')
        attr_name = f'{self.MULT_ATTR}_{str(attr)}'
        LOGGER.info(f'Adding attr: {attr_name} on item {item}...')
        LOGGER.info(f"attributes.add_attr('{item}', 'double3', '{attr_name}', "
                    f"children={caps_axes})")
        mult_attr = add_attr(item, 'double3', attr_name,
                             children=caps_axes)
        LOGGER.info(f'{SPACE * (1 + indent)}mult_attr: {mult_attr}')

        LOGGER.info(f'{SPACE * (1 + indent)}mult_attr: {mult_attr}')

        # Create Multiply Divide
        md = pm.createNode(
            'multiplyDivide', n='_'.join([item_short, attr, 'md']))
        source_attr = pm.Attribute(f'{item}.{attr}')
        pm.connectAttr(source_attr, md.input1)
        for axis in caps_axes:
            dest_attr = f'{md}.input2{axis}'
            LOGGER.info(f'{SPACE * (1 + indent)}Connecting mult_attr '
                        f'{mult_ratio_attr} -> {dest_attr}')
            pm.connectAttr(mult_ratio_attr, dest_attr)
        pm.connectAttr(md.output, mult_attr)

        for attr in (mult_attr, ):
            LOGGER.info(f'Locking attr {attr} ...')
            attr.set(lock=True)

        return mult_attr

    def _multiply_item_attrs(self, item, attrs):
        """Multiply Attributes."""
        attrs_dict = {}
        for attr in attrs:
            attrs_dict[attr] = self._multiply_attr(item, attr)
        return attrs_dict

    def _print_masters(self):
        LOGGER.info('self.masters:')
        for master in self.masters:
            LOGGER.info(f'{SPACE}- {master}')

    def _weight_attrs(self, item, attrs, prev_master, next_master, indent=0):
        LOGGER.info(f'{SPACE * (1 + indent)}weighting attributes...')
        LOGGER.info(f'{SPACE * (2 + indent)}attrs: {attrs}')
        LOGGER.info(f'{SPACE * (2 + indent)}prev_master: {prev_master}')
        LOGGER.info(f'{SPACE * (2 + indent)}next_master: {next_master}')
        if prev_master is next_master:
            raise RuntimeError(
                'prev and next masters should not be the same ({}, {})'.format(
                    prev_master, next_master))
        for attr in attrs:
            self._weight_attr(item, attr=attr, prev_master=prev_master,
                              next_master=next_master, indent=indent + 3)

    def _connect_attrs(self):
        step = float(1000) / len(self.items)
        # Init masters
        masters_amount = len(self.masters)
        prev_master = self.masters[0]
        next_master = self.masters[1] if masters_amount > 1 else None
        for i, item in enumerate(self.items):
            LOGGER.info('{}- {}'.format(SPACE, item))
            smart_next_master = None
            if item in self.masters:
                LOGGER.info('{}item_long is a declared master'.format(
                    SPACE * 2))
                prev_master = item
                LOGGER.info(
                    '{}prev_master: {}'.format(SPACE * 3, prev_master))
                prev_master_index = self.masters.index(item)
                LOGGER.info(
                    '{}prev_master_index: {}'.format(
                        SPACE * 3, prev_master_index))
                LOGGER.info(
                    "{}Getting next_master index...".format(SPACE * 2))
                LOGGER.info(
                    "{}Calculating next_master's index...".format(SPACE * 2))
                next_master_index = prev_master_index + 1

                LOGGER.info('{}next_master_index: {}/{}'.format(
                    SPACE * 3, next_master_index, masters_amount))

                next_master = None
                if next_master_index < masters_amount:
                    next_master = self.masters[next_master_index]
                LOGGER.info(
                    '{}next_master: {}'.format(SPACE * 3, next_master))
            else:
                smart_next_master = next_master
            self._weight_attrs(
                item,
                self.attr_names, prev_master, smart_next_master, indent=3)
            self.progress += step
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status='Connecting attributes...')

    @decorators.undoable
    def run(self):
        """Rig Fk Chain."""
        selected_items = pm.ls(sl=True)
        pm.select(clear=True)

        callbacks = [
            self._get_root,
            self._get_original_hierarchy,
            self._check_hierarchy,
            self._get_attr_names,
            self._get_items,
            self._create_controllers,
            self._multiply_attrs,
            self._connect_attrs,
        ]
        self.progress = 0
        mc.progressWindow(
            title=self.__class__.__name__,
            progress=self.progress,
            status=__name__,
            maxValue=len(callbacks) * self.multiplier)
        for i, callback in enumerate(callbacks):
            self.progress = i * self.multiplier
            mc.progressWindow(
                edit=True,
                progress=self.progress,
                status=self._get_callback_name(callback.__name__))
            callback()
        mc.progressWindow(endProgress=1)

        pm.select(selected_items, replace=True)
        LOGGER.info('rig_fk_chain has been completed successfully.')
