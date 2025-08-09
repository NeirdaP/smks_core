from smks_core.src.logging.singletons import LOGGER
import maya.cmds

from smks_core.src.maya.nodes.dag.shapes.colors.utils import set_color
from smks_core.src.maya.nodes.naming.utils import get_base_name
from smks_core.src.maya.nodes.xforms.joints.joints import (get_smart_main_axis,
                                                           get_radius)
from smks_core.src.maya.nodes.xforms.pymel import get_distance_between_items
from smks_core.src.maya.rigging.attribute_switches import (
    create_switch_attribute, create_unswitch_attribute)
from smks_core.src.maya.rigging.average_lib import (COLORS,
                                                    _create_item_from_ref_item,
                                                    _init_group,
                                                    _create_system_grp,
                                                    _create_avg_null,
                                                    _create_rotation_limit_lines,
                                                    _duplicate_am_attrs)
from smks_core.src.python.maths.constants import AXES
from smks_core.src.python.maths.vectors.utils import get_sign


class AverageSystem(object):

    def __init__(self, main_item, ref_item):
        super().__init__()

        # Args
        self.main_item = main_item
        self.ref_item = ref_item

        self.rotation_axis_str = 'Y'
        self.translate_axis_str = 'Z'

        # Logger
        self.logger = LOGGER.getLogger("smks_core.rigging")
        self.logger.setLevel(LOGGER.INFO)

        self.axes = AXES
        self.colors = COLORS
        self.base_name = get_base_name(self.main_item)
        self.main_axis = get_smart_main_axis(self.main_item, self.ref_item)

        self.axis_sign = get_sign(self.main_axis)
        self.base_radius = get_radius(self.main_item) * 1.1
        self.radius = self.base_radius * 1.2

        self.logger.debug('self.base_name: {}'.format(self.base_name))
        self.logger.debug('self.main_axis: {}'.format(self.main_axis))
        self.logger.debug('self.axis_sign: {}'.format(self.axis_sign))
        self.logger.debug('self.radius: {}'.format(self.radius))

        # Default Values
        self.positive_min_translate = self.radius
        self.positive_max_translate = 0
        self.negative_min_translate = -1 * self.radius
        self.negative_max_translate = 0
        self.positive_offset = self.radius
        self.negative_offset = -1 * self.radius

    # Private Methods #########################################################
    def _check_items(self):
        logger = LOGGER.getLogger("smks_core.rigging")
        # Check inputs
        items = (
            (self.base_jnt, 'self.base_jnt'),
            (self.center_jnt, 'self.center_jnt'),
            (self.positive_default_jnt, 'self.positive_default_jnt'),
            (self.negative_default_jnt, 'self.negative_default_jnt'),
            (self.positive_default_loc, 'self.positive_default_loc'),
            (self.negative_default_loc, 'self.negative_default_loc'),
            (self.positive_min_loc, 'self.positive_min_loc'),
            (self.positive_max_loc, 'self.positive_max_loc'),
            (self.negative_min_loc, 'self.negative_min_loc'),
            (self.negative_max_loc, 'self.negative_max_loc'),
        )
        error = False
        for item, item_name in items:
            if not item:
                msg = "{} '{}' doesn't exist.".format(item_name, item)
                logger.warning(msg)
                error = True
            else:
                if not maya.cmds.objExists(item):
                    msg = "{} '{}' doesn't exist.".format(item_name, item)
                    logger.warning(msg)
                    error = True
        if error:
            raise NameError('Some of the given items do not exist.')

    def _apply_settings(self):
        logger = LOGGER.getLogger("smks_core.rigging")
        self._check_items()

        # Set Values
        maya.cmds.xform(self.orient_offset_loc, ro=self.orient_offset, ws=True)
        settings = {
            'radius': (
                (self.base_jnt, self.base_jnt_radius),
                (self.center_jnt, self.center_jnt_radius),
                (self.positive_default_jnt, self.direction_jnt_radius),
                (self.negative_default_jnt, self.direction_jnt_radius),
            ),
            'rotate{}'.format(self.rotation_axis_str): (
                (self.min_rot_limit, self.min_limit_rotation),
                (self.max_rot_limit, self.max_limit_rotation),
            ),
            'translate{}'.format(self.translate_axis_str): (
                (self.positive_default_loc, self.positive_default_translate),
                (self.negative_default_loc, self.negative_default_translate),
                (self.positive_min_loc, self.positive_min_translate),
                (self.positive_max_loc, self.positive_max_translate),
                (self.negative_min_loc, self.negative_min_translate),
                (self.negative_max_loc, self.negative_max_translate),
            )
        }
        for attr, data in settings.items():
            logger.debug('attr: {}'.format(attr))
            for item, value in data:
                logger.debug('    item: {}'.format(item))
                logger.debug('    value: {}'.format(value))
                full_name_attr = '{}.{}'.format(item, attr)
                logger.debug(
                    'Setting {} to value {}'.format(full_name_attr, value))
                maya.cmds.setAttr(full_name_attr, value)

        axis_settings = (
            (self.rot_master_axis_switch_attr, self.rotation_axis_str),
            (self.translate_master_axis_switch_attr, self.translate_axis_str),
        )
        for attr, axis in axis_settings:
            index = self.axes.index(axis)
            maya.cmds.setAttr(attr, index)

    # Public Methods ##########################################################
    def init_settings(self):
        # Default Values
        self.orient_offset = maya.cmds.xform(
            self.main_item, q=True, ro=True, ws=True)
        self.base_jnt_radius = self.base_radius
        self.center_jnt_radius = self.radius
        self.direction_jnt_radius = self.radius / 8
        self.min_limit_rotation = -30
        self.max_limit_rotation = 30
        self.default_limit_rotation = 0
        self.positive_default_translate = self.radius * self.axis_sign * 1
        self.negative_default_translate = self.radius * self.axis_sign * -1
        self.positive_min_translate = self.radius * self.axis_sign * 1 / 3
        self.positive_max_translate = self.radius * self.axis_sign * -1 / 3
        self.negative_min_translate = self.radius * self.axis_sign * 1 / 3
        self.negative_max_translate = self.radius * self.axis_sign * -1 / 3
        return True

    def set_template(self, joints):
        self.logger.info('setting template...')
        if not joints:
            self.logger.info('Please provide 7 template joints.')
            return False

        self.logger.info('template_joints:')
        for joint in joints:
            self.logger.debug('    - {}'.format(joint))

        self.template_joints = list(joints)
        self.template = (
            (self.orient_offset_loc, joints[0]),
            (self.positive_default_loc, joints[6]),
            (self.negative_default_loc, joints[2]),
            (self.positive_max_loc, joints[4]),
            (self.positive_min_loc, joints[5]),
            (self.negative_max_loc, joints[3]),
            (self.negative_min_loc, joints[1]),
        )
        return True

    def update_radii_from_template(self):
        if not self.template:
            return False
        self.center_jnt_radius = get_distance_between_items(
                self.template_joints[0], self.template_joints[4])
        self.base_jnt_radius = self.center_jnt_radius / 2
        self.direction_jnt_radius = get_distance_between_items(
            self.template_joints[6], self.template_joints[5])
        return True

    def update_orient_offset_from_template(self):
        if not self.template:
            self.logger.error(
                'Please set a template first with set_template() command.')
            return False
        for item, template_item in self.template:
            tmp_loc_name = '_'.join((self.base_name, 'tmp', 'loc#'))
            tmp_loc = maya.cmds.spaceLocator(n=tmp_loc_name)[0]
            if item == self.orient_offset_loc:
                maya.cmds.parent(tmp_loc, template_item, r=True)
                tmp_offset_value = -90
                self.logger.debug(
                    "Applying a rotation offset of {} on tmp_loc..."
                    .format(tmp_offset_value))
                maya.cmds.setAttr(
                    '{}.ry'.format(tmp_loc), tmp_offset_value)
                self.orient_offset = maya.cmds.xform(
                    tmp_loc, q=True, ro=True, ws=True)
                self.logger.debug(
                    "Updated self.orient_offset to: {}..."
                    .format(self.orient_offset))
            maya.cmds.delete(tmp_loc)

    def get_relative_value(self, base_item, attribute, ref_item):
        tmp_loc_name = '_'.join((self.base_name, 'tmp', 'loc#'))
        tmp_loc = maya.cmds.spaceLocator(n=tmp_loc_name)[0]
        item_parent = maya.cmds.listRelatives(base_item, parent=True)[0]
        maya.cmds.parent(tmp_loc, item_parent, r=True)
        relative_value = maya.cmds.getAttr(
            '{}.translate{}'.format(tmp_loc, self.translate_axis_str))
        maya.cmds.pointConstraint(ref_item, tmp_loc)
        relative_value = maya.cmds.getAttr('.'.join((tmp_loc, attribute)))
        self.logger.debug(
            "Updated relative_value to: {}...".format(relative_value))
        maya.cmds.delete(tmp_loc)
        return relative_value

    def update_translate_default_from_template(self):
        limit_locs = (
            self.positive_default_loc,
            self.negative_default_loc,
        )

        for item, template_item in self.template:
            if item in limit_locs:
                attr = 'translate{}'.format(self.translate_axis_str)
                self.logger.debug(
                    'Using {} to place {}...'.format(template_item, item))
                value = self.get_relative_value(item, attr, template_item)
                self.logger.debug('value: {}'.format(value))
                if item == self.positive_default_loc:
                    self.positive_default_translate = value
                    self.logger.debug(
                        "Updated self.positive_default_translate to: {}..."
                        .format(value))
                elif item == self.negative_default_loc:
                    self.negative_default_translate = value
                    self.logger.debug(
                        "Updated self.negative_default_translate to: {}..."
                        .format(value))
        return True

    def update_rot_limits_from_template(self, joint):
        # get lines from first template_joint
        children = maya.cmds.listRelatives(joint, c=True)
        lines = []
        for child in children:
            if 'rotation_line' in child:
                lines.append(child)
        if not lines:
            raise RuntimeError(
                'No lines could be found as children of joint {}.'
                .format(joint))

        for line in lines:
            tmp_loc_name = '_'.join((self.base_name, 'tmp', 'loc#'))
            tmp_loc = maya.cmds.spaceLocator(n=tmp_loc_name)[0]
            # parent = maya.cmds.listRelatives(, p=True)
            maya.cmds.parent(tmp_loc, line, r=True)
            maya.cmds.parent(tmp_loc, self.avg_null)
            value = maya.cmds.getAttr(
                '{}.rotate{}'.format(tmp_loc, self.rotation_axis_str))
            if '_default_' in line:
                self.logger.info(
                    "Setting self.default_limit_rotation to '{}'"
                    .format(self.default_limit_rotation, value))
                self.default_limit_rotation = value
            elif '_min_' in line:
                self.logger.info(
                    "Setting self.min_limit_rotation to '{}'"
                    .format(self.min_limit_rotation, value))
                self.min_limit_rotation = value
            elif '_max_' in line:
                self.logger.info(
                    "Setting self.max_limit_rotation to '{}'"
                    .format(self.max_limit_rotation, value))
                self.max_limit_rotation = value
            maya.cmds.delete(tmp_loc)
        return True

    def update_translate_limits_from_template(self):
        limit_locs = (
            self.positive_min_loc,
            self.positive_max_loc,
            self.negative_min_loc,
            self.negative_max_loc,
        )
        for item, template_item in self.template:
            if item in limit_locs:
                attr = 'translate{}'.format(self.translate_axis_str)
                self.logger.debug(
                    'Using {} to place {}...'.format(template_item, item))
                value = self.get_relative_value(item, attr, template_item)
                self.logger.debug('value: {}'.format(value))
                if item == self.positive_min_loc:
                    self.positive_min_translate = value
                    self.logger.debug(
                        "Updated self.positive_min_translate to: {}..."
                        .format(value))
                elif item == self.positive_max_loc:
                    self.positive_max_translate = value
                    self.logger.debug(
                        "Updated self.positive_max_translate to: {}..."
                        .format(value))
                elif item == self.negative_min_loc:
                    self.negative_min_translate = value
                    self.logger.debug(
                        "Updated self.negative_min_translate to: {}..."
                        .format(value))
                elif item == self.negative_max_loc:
                    self.negative_max_translate = value
                    self.logger.debug(
                        "Updated self.negative_max_translate to: {}..."
                        .format(value))

    def create(self):
        '''
        Create an average system at main_item's position relatively to
        reference_item's orientation
        '''
        logger = LOGGER.getLogger("smks_core.rigging")
        logger.setLevel(LOGGER.INFO)
        maya.cmds.select(clear=True)

        # Create base_jnt and radius
        self.base_jnt = _create_item_from_ref_item(
            self, self.main_item, 'avg_base_jnt')
        logger.debug('self.base_jnt: {}'.format(self.base_jnt))

        # Init SetupGrp (if does not exist yet)
        setup_grp = _init_group('setup_grp')
        logger.debug('setup_grp: {}'.format(setup_grp))

        # Create system_grp
        system_grp = _create_system_grp(self)
        logger.debug('system_grp: {}'.format(system_grp))
        maya.cmds.parent(system_grp, setup_grp)

        # Create self.avg_null
        self.avg_null = _create_avg_null(self, system_grp)
        logger.debug('self.avg_null: {}'.format(self.avg_null))

        # Create rotation limit lines
        limit_lines = _create_rotation_limit_lines(self, self.avg_null)
        self.default_rot_limit, self.min_rot_limit, self.max_rot_limit \
            = limit_lines
        # Create switch attributes for them
        rot_limit_locators = []
        for limit_line in limit_lines:
            inputs = [
                '{}.rotate{}'.format(limit_line, axis) for axis in self.axes]
            switch_attr = 'master_rotation_axis'
            limit_line_switch_attr, limit_line_switch_out_attr = \
                create_switch_attribute(limit_line, switch_attr, inputs,
                                        labels=self.axes)
            # connect system_grp.switch_attribute to each loc switch_attribute
            maya.cmds.connectAttr(
                self.rot_master_axis_switch_attr, limit_line_switch_attr)
            rot_limit_locators.append((limit_line, limit_line_switch_out_attr))
        logger.debug('rot_limit_locators: {}'.format(rot_limit_locators))

        # Create self.center_jnt
        self.center_jnt = maya.cmds.duplicate(
                self.base_jnt, po=True,
                n=f'{self.base_name}_avg_center_skin')[0]
        maya.cmds.parentConstraint(self.base_jnt, self.center_jnt)
        maya.cmds.scaleConstraint(self.base_jnt, self.center_jnt)
        set_color(self.center_jnt, 'yellow')
        logger.debug(f'self.center_jnt: {self.center_jnt}')

        maya.cmds.parent(self.center_jnt, self.avg_null)

        # Create self.orient_offset_loc
        self.orient_offset_loc = _create_item_from_ref_item(
                self, self.center_jnt,'avg_orient_offset_loc',
                item_type='locator')
        logger.debug(f'self.orient_offset_loc: {self.orient_offset_loc}')

        default_offset = self.radius
        for direction in ('positive', 'negative'):
            direction_base_name = '_'.join(
                (self.base_name, 'avg', direction))

            # Create direction skin joint
            direction_jnt_name = '_'.join((direction_base_name, 'skin'))

            dir_default_jnt = maya.cmds.duplicate(
                self.center_jnt, po=True, n=direction_jnt_name)[0]
            # maya.cmds.parent(dir_default_jnt, self.center_jnt)
            maya.cmds.parent(dir_default_jnt, self.orient_offset_loc)

            # Create dir_default_loc
            dir_default_loc_name = '_'.join(
                (direction_base_name, 'default', 'loc'))
            dir_default_loc = maya.cmds.spaceLocator(n=dir_default_loc_name)[0]
            inputs = [
                '{}.translate{}'.format(dir_default_loc, axis)
                for axis in self.axes]
            loc_switch_attr, loc_switch_out_attr = create_switch_attribute(
                    dir_default_loc,
                    'translation_switch_axis',
                    inputs,
                    labels=self.axes)
            dir_default_loc_shape = maya.cmds.listRelatives(
                dir_default_loc, shapes=True)[0]
            logger.debug(
                '    dir_default_loc_shape: {}'.format(dir_default_loc_shape))
            for axis in self.axes:
                maya.cmds.setAttr(
                    '{}.localScale{}'.format(dir_default_loc_shape, axis),
                    default_offset / 8)
            set_color(dir_default_loc, 'light blue')

            maya.cmds.parent(dir_default_loc, self.orient_offset_loc, r=True)
            # offset = default_offset * self.axis_sign * sign
            # maya.cmds.setAttr('{}.ty'.format(dir_default_loc), offset)
            logger.debug(
                '    dir_default_loc: {}'.format(dir_default_loc))

            if direction == 'positive':
                self.positive_default_loc = dir_default_loc
                self.positive_default_jnt = dir_default_jnt
            elif direction == 'negative':
                self.negative_default_loc = dir_default_loc
                self.negative_default_jnt = dir_default_jnt

            maya.cmds.connectAttr(self.translate_master_axis_switch_attr,
                                  loc_switch_attr)

            # Create setRange
            direction_setRange_name = '_'.join(
                (direction_base_name, 'setRange'))
            direction_setRange = maya.cmds.createNode(
                'setRange', n=direction_setRange_name)
            for axis in ['X', 'Z']:
                # X for the min/default range and Z for the default/max
                maya.cmds.connectAttr(
                    self.rot_master_axis_switch_output_attr,
                    '{}.value{}'.format(direction_setRange, axis))
            for limit_line, loc_attr in rot_limit_locators:
                destination_attrs = []
                if limit_line == self.default_rot_limit:
                    destination_attrs = ['oldMaxZ', 'oldMinX']
                elif limit_line == self.min_rot_limit:
                    destination_attrs = ['oldMinZ']
                elif limit_line == self.max_rot_limit:
                    destination_attrs = ['oldMaxX']

                for dest_attr in destination_attrs:
                    maya.cmds.connectAttr(
                        loc_attr, '.'.join((direction_setRange, dest_attr)))

            maya.cmds.connectAttr(
                loc_switch_out_attr,
                '.'.join((direction_setRange, 'minX')))
            maya.cmds.connectAttr(
                loc_switch_out_attr,
                '.'.join((direction_setRange, 'maxZ')))

            # Create condition
            direction_cnd_name = '_'.join(
                (direction_base_name, 'cnd'))
            direction_cnd = maya.cmds.createNode(
                'condition', n=direction_cnd_name)
            maya.cmds.setAttr('.'.join((direction_cnd, 'operation')), 2)
            # Inputs
            maya.cmds.connectAttr(
                self.rot_master_axis_switch_output_attr,
                '.'.join((direction_cnd, 'firstTerm')))
            maya.cmds.connectAttr(
                '.'.join((direction_setRange, 'outValueX')),
                '.'.join((direction_cnd, 'colorIfTrueR')))
            maya.cmds.connectAttr(
                '.'.join((direction_setRange, 'outValueZ')),
                '.'.join((direction_cnd, 'colorIfFalseR')))
            # Output
            # maya.cmds.connectAttr(
            #     '.'.join((direction_cnd, 'outColorR')),
            #     '.'.join((dir_default_jnt, 'ty')))
            switch_attr, output_attrs = create_unswitch_attribute(
                    dir_default_jnt, 'unswitch_attribute',
                    '.'.join((direction_cnd, 'outColorR')), self.axes)
            output_attr = output_attrs[0]

            maya.cmds.connectAttr(
                self.translate_master_axis_switch_attr, switch_attr)
            maya.cmds.connectAttr(
                output_attr, '.'.join((dir_default_jnt, 't')))

            # Create translate limit locs
            for limit, limit_sign in (('min', -1), ('max', 1)):
                logger.debug('        limit: {}'.format(limit))
                logger.debug('        limit_sign: {}'.format(limit_sign))

                # Define limit_base_name
                limit_base_name = '_'.join((direction_base_name, limit))
                logger.debug(
                    '        limit_base_name: {}'.format(limit_base_name))

                # Create limit loc
                limit_loc_name = '_'.join((limit_base_name, 'loc'))
                logger.debug(
                    '        limit_loc_name: {}'.format(limit_loc_name))
                # limit_null = maya.cmds.spaceLocator(n=limit_loc_name)[0]
                limit_null = maya.cmds.group(em=True, n=limit_loc_name)
                maya.cmds.parent(limit_null, self.orient_offset_loc, r=True)
                inputs = [
                    '{}.translate{}'.format(limit_null, axis)
                    for axis in self.axes]
                limit_loc_switch_attr, limit_loc_switch_out_attr = \
                    create_switch_attribute(limit_null,
                                            'translation_switch_axis',
                                            inputs, labels=self.axes)
                maya.cmds.connectAttr(self.translate_master_axis_switch_attr,
                                      limit_loc_switch_attr)
                logger.debug('        limit_null: {}'.format(limit_null))

                # Create limit_loc
                limit_null_name = '_'.join(
                    (limit_base_name, 'null'))
                logger.debug(
                    '        limit_null_name: {}'.format(limit_null_name))
                # limit_loc = maya.cmds.group(em=True, n=limit_null_name)
                limit_loc = maya.cmds.spaceLocator(n=limit_null_name)[0]
                maya.cmds.parent(limit_loc, dir_default_loc, r=True)
                maya.cmds.parentConstraint(limit_loc, limit_null)

                # Scale locator
                limit_loc_shape = maya.cmds.listRelatives(
                    limit_loc, shapes=True)[0]
                for axis in self.axes:
                    maya.cmds.setAttr(
                        '{}.localScale{}'.format(limit_loc_shape, axis),
                        (default_offset / 12))
                if limit == 'min':
                    set_color(limit_loc, 'green')
                    maya.cmds.connectAttr(
                        limit_loc_switch_out_attr,
                        '.'.join((direction_setRange, 'minZ')))
                    if direction == 'positive':
                        self.positive_min_loc = limit_loc
                    elif direction == 'negative':
                        self.negative_min_loc = limit_loc
                elif limit == 'max':
                    set_color(limit_loc, 'red')
                    maya.cmds.connectAttr(limit_loc_switch_out_attr,
                                          f'{direction_setRange}.maxX')
                    if direction == 'positive':
                        self.positive_max_loc = limit_loc
                    elif direction == 'negative':
                        self.negative_max_loc = limit_loc
                logger.debug('')
        self.init_settings()
        self._apply_settings()
        return True

    def create_orient_template(self, parent_item):
        self.logger.info(
            'Creating orient_template on parent_item {}...'
            .format(parent_item))
        limit_lines = _create_rotation_limit_lines(
            self, parent_item, as_joints=True)
        self.default_rot_limit, self.min_rot_limit, self.max_rot_limit \
            = limit_lines
        for limit_line in limit_lines:
            _duplicate_am_attrs(source_item=parent_item,
                                destination_item=limit_line)
            anim_radius_attr = '{}.animRadius'.format(limit_line)
            if maya.cmds.objExists(anim_radius_attr):
                radius = maya.cmds.getAttr('{}.radius'.format(limit_line))
                maya.cmds.setAttr(anim_radius_attr, radius)

        maya.cmds.setAttr(
            '{}.rotate{}'
            .format(self.max_rot_limit, self.rotation_axis_str), -120)
        maya.cmds.setAttr(
            '{}.rotate{}'
            .format(self.default_rot_limit, self.rotation_axis_str), -90)
        maya.cmds.setAttr(
            '{}.rotate{}'
            .format(self.min_rot_limit, self.rotation_axis_str), -60)
        return True

    def set_from_template(self, joints):
        if not self.set_template(joints):
            return False

        self.update_radii_from_template()
        self._apply_settings()
        self.update_orient_offset_from_template()
        self._apply_settings()
        self.update_rot_limits_from_template(joints[0])
        self._apply_settings()
        self.update_translate_default_from_template()
        self._apply_settings()
        self.update_translate_limits_from_template()
        self._apply_settings()

        # callbacks = (
        #     self.update_radii_from_template(),
        #     self.update_orient_offset_from_template(),
        #     self.update_rot_limits_from_template(joints[0]),
        #     self.update_translate_default_from_template(),
        #     self.update_translate_limits_from_template(),
        # )
        # for callback in callbacks:
        #     callback
        #     self._apply_settings()

        return True
