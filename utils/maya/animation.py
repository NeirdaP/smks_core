"""Animation Module."""
import maya.cmds as mc
from .decorators import undoable
from smks_core.utils.maya import display
from smks_core.logging import LOGGER, SPACE


# ANIM_CURVE_TYPES = (
#     'animCurveTA',
#     'animCurveTL',
#     'animCurveTT',
#     'animCurveTU',
# )
ANIM_CURVE_TYPES = tuple(
    ['animCurve{}'.format(c) for c in ('TL', 'TU', 'TA', 'TT')])
# PM_ANIM_CURVE_TYPES = [PYMEL_TYPE_DICT.get(_) for _ in ANIM_CURVE_TYPES]

IN_TAN_TYPES = ['linear', 'spline', 'clamped', 'flat', 'plateau', 'auto']

OUT_TAN_TYPES = list(IN_TAN_TYPES)
OUT_TAN_TYPES.append('step')
FRAME = 'frame'


def remove_items_anim_curves(items):
    """Remove Every anim curve affecting given items.
    """
    for item in items:
        LOGGER.debug('{}Found item: {}'.format(SPACE * 4, item))
        keyable_attributes = mc.listAttr(
            item, k=True, c=True, u=True)
        if keyable_attributes:
            if len(keyable_attributes):
                for keyable_attribute in keyable_attributes:
                    LOGGER.debug('Found keyable_attribute: {} '.format(
                        keyable_attribute))
                    LOGGER.debug('Computing full_name_attr...')
                    full_name_attr = item + '.' + keyable_attribute

                    LOGGER.debug('{}full_name_attr: {}'.format(
                        SPACE * 2, full_name_attr))

                    if mc.objExists(full_name_attr):
                        LOGGER.debug("{}object: '{}' exists".format(
                            SPACE * 2, full_name_attr))
                        connections = mc.listConnections(
                            full_name_attr, d=False, s=True)
                        if connections:
                            for connection in connections:
                                LOGGER.debug(
                                    '{}Found connection: {}'
                                    .format(SPACE * 11, connection))

                                connection_type = mc.nodeType(connection)
                                LOGGER.debug('{}connection_type: {}'.format(
                                    SPACE * 11, connection_type))

                                if mc.nodeType(connection) in ANIM_CURVE_TYPES:
                                    LOGGER.debug(
                                        '{}Deleting connection: {}...'
                                        .format(
                                            SPACE * 12, connection))
                                    mc.delete(connection)


def remove_all_anim_curves():
    """Remove all the scene anim curves.
    """
    LOGGER.debug('{}Removing Anim Curves...'.format(SPACE * 2))
    mc.currentTime(0)
    mc.select(clear=True)

    # for curve_type in ANIM_CURVE_TYPES:
    #     mc.sets(mc.ls(typ=curve_type), n='{}_set'.format(curve_type))

    anim_curves = mc.ls(typ=ANIM_CURVE_TYPES)

    count = 0
    non_deleted_curves = []
    if anim_curves:
        LOGGER.debug('Found {} anim_curves'.format(len(anim_curves)))
        for anim_curve in anim_curves:
            LOGGER.debug("{}deleting anim_curve '{}'...".format(
                SPACE * 3, anim_curve))
            mc.delete(anim_curve)
            if mc.objExists(anim_curve):
                non_deleted_curves.append(anim_curve)
                LOGGER.error(
                    "anim_curve '{}' could not be deleted.".format(anim_curve))
            else:
                LOGGER.debug(
                    "anim_curve '{}' has been succesfully deleted.".format(
                        anim_curve))
                count += 1
    LOGGER.debug('{}/{} Anim Curves Removed.\n'.format(
        count, len(anim_curves)))


def remove_anim_curves(anim_set_name='anim_set', items=[]):
    """
    Remove Anim Curves.

    Hook script that removes time animation curves from the current scene
    In 'minuscule' remove_mode: Only removes animation curves that are
    connected to members of ctrl_set.
    """

    if not mc.objExists(anim_set_name):
        raise NameError(
            "No object matches anim_set_name: '{}'".format(anim_set_name))

    LOGGER.debug('Querying remove_mode...')
    remove_mode = 'minuscule'
    LOGGER.debug("remove_mode: '{}'...".format(remove_mode))

    if remove_mode == 'minuscule':
        LOGGER.debug('{}Looking for ctrl_set...'.format(SPACE))
        ctrl_set = ''
        if mc.objExists('controls_set'):
            ctrl_set = 'controls_set'
        elif mc.objExists(anim_set_name):
            ctrl_set = anim_set_name
        else:
            LOGGER.warning('There\'s no set for controllers !!')

        LOGGER.debug('{}ctrl_set: {}'.format(SPACE, ctrl_set))
        LOGGER.debug('{}Selecting ctrl_set...'.format(SPACE))

        if ctrl_set:
            mc.select(ctrl_set, r=True)
            ctrls = mc.ls(sl=True)
        else:
            ctrls = mc.ls('*_anim')

        if ctrls:
            LOGGER.debug('{}{}'.format(SPACE * 2, ctrls))
            remove_items_anim_curves(ctrls)
    else:
        remove_all_anim_curves()


# Animation
def get_current_frame():
    """Get Current Frame.

    :return: Time Slider's Current Frame number
    :rtype: float
    """
    current_frame = mc.currentTime(q=True)
    return current_frame


def get_current_time_range_min():
    """Get Current Time Range Minimum.

    :return: Time Range's Minimum frame number
    :rtype: float
    """
    min_time = mc.playbackOptions(q=True, minTime=True)
    return min_time


def get_current_time_range_max():
    """Get Current Time Range Maximum.

    :return: Time Range's Maximum frame number
    :rtype: float
    """
    max_time = mc.playbackOptions(q=True, maxTime=True)
    return max_time


def get_global_time_range_min():
    """Get Global Time Range Minimum.

    :return: Global Time Range's Minimum frame number
    :rtype: float
    """
    global_min_time = mc.playbackOptions(
        q=True, animationStartTime=True)
    return global_min_time


def get_global_time_range_max():
    """Get Global Time Range Maximum.

    :return: Global Time Range's Maximum frame number
    :rtype: float
    """
    global_max_time = mc.playbackOptions(
        q=True, animationEndTime=True)
    return global_max_time


def get_playback_slider():
    """Get Playback Slider.

    :return: Global Time Range's Maximum frame number
    :rtype: unicode
    """
    return maya.mel.eval('$temp_variable = $gPlayBackSlider')


def get_selected_time_range(playback_slider=None):
    """Get Selected Time Range.

    :return: Selected time range as such: [float(minimum), float(maximum)]
    :rtype: list
    """
    if not playback_slider:
        playback_slider = maya.mel.eval(
            '$temp_variable = $gPlayBackSlider')

    selected_time_range = mc.timeControl(
        playback_slider, query=True, rangeArray=True)

    return selected_time_range


def get_item_anim_data(
        item=None, min_time=None, max_time=None, progress_callback=None):
    """Get Item animation Data.

    :return: dict containing all item's animation data
    :rtype: dict
    """
    LOGGER.debug('item: {}'.format(item))
    LOGGER.debug('min_time: {}'.format(min_time))
    LOGGER.debug('max_time: {}'.format(max_time))
    LOGGER.debug('progress_callback: {}'.format(progress_callback))

    if not item:
        raise RuntimeError('No item given.')
    if not isinstance(item, str):
        raise RuntimeError('item is not of expected type basestring.')
    if not min_time:
        raise RuntimeError('No min_time given.')
    if not max_time:
        raise RuntimeError('No max_time given.')

    if max_time < min_time:
        raise RuntimeError('max_time can not be smaller then min_time.')

    if mc.objExists(item) == 0:
        raise RuntimeError("item '{}' does not exist".format(item))

    LOGGER.debug('Listing item attrs...')
    item_attrs = mc.listAttr(item, keyable=True)
    LOGGER.debug('item_attrs'.format(item_attrs))

    if progress_callback:
        sub_chunk = 1000
        progress_step = sub_chunk / 2
        progress = progress_callback(query='progress')

    # Progress chunk 1 ----------------------------------------------------
    item_valid_attrs = []

    for attr in item_attrs:
        full_name_attr = '{}.{}'.format(item, attr)

        attr_type = mc.getAttr(full_name_attr, type=True)
        attr_locked = mc.getAttr(full_name_attr, lock=True)
        attr_settable = mc.getAttr(full_name_attr, settable=True)
        LOGGER.debug('attr_type: {}'.format(attr_type))
        if attr_type == 'double3':
            # raise RuntimeError('double3 attribute detected: {}'.format(attr))
            LOGGER.warning('double3 attribute detected: {}'.format(attr))
        type_exceptions = ('string', 'double3')

        if attr_type in type_exceptions:
            LOGGER.debug(
                "attribute '{}' is of type 'string' and will be ignored."
                .format(full_name_attr))
        elif attr_locked:
            LOGGER.debug(
                "attribute '{}' is locked and will be ignored."
                .format(full_name_attr))
        elif not attr_settable:
            LOGGER.debug(
                "attribute '{}' is not settable (already locked?) "
                "and will be ignored."
                .format(full_name_attr))
        else:
            item_valid_attrs.append(attr)

    if not item_valid_attrs:
        mc.warning(
            "item '{}' has no valid attribute to export".format(item))
        return None

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    # Progress chunk 2 ----------------------------------------------------
    anim_data = {}
    for attr in item_valid_attrs:
        LOGGER.debug('attr: {}'.format(attr))

        full_name_attr = '{}.{}'.format(item, attr)
        LOGGER.debug('full_name_attr: {}'.format(full_name_attr))

        keyframe_args = [
            'frames',
            'breakdown'
        ]
        keyframe_data = {}

        keytangent_args = [
            'inAngle',
            'outAngle',
            'inTangentType',
            'outTangentType',
            'inWeight',
            'outWeight',
            'lock',
            'weightLock',
            'weightedTangents'
        ]
        keytangent_data = {}

        infinity_args = [
            'preInfinite',
            'postInfinite'
        ]
        infinity_data = {}

        # simplifying frames to integers
        # (ignoring every sub-sampling tmp - WIP - wip - TMP )
        int_min = int(min_time)
        int_max = int(max_time)
        time_range = (int_min, int_max)

        # check if an animation curve is connected to the attribute
        LOGGER.debug('Looking for a curve node...')
        anim_curve_node = mc.findKeyframe(
            full_name_attr, curve=True)
        LOGGER.debug('anim_curve_node: {}'.format(anim_curve_node))
        if anim_curve_node:
            shared_arguments = {'query': True}
            for argument in infinity_args:
                infinity_arguments = {}
                infinity_arguments.update(shared_arguments)
                infinity_arguments.update({argument: True})
                infinity_data[argument] = mc.setInfinity(
                    full_name_attr, **infinity_arguments)
                LOGGER.debug(
                    'infinity_data[{}]: {}'
                    .format(argument, infinity_data[argument]))

            LOGGER.debug('infinity_data: {}'.format(infinity_data))

            shared_arguments.update({'time': time_range})
            for argument in keyframe_args:
                keyframe_arguments = {}
                keyframe_arguments.update(shared_arguments)
                if argument != 'frames':
                    keyframe_arguments.update({argument: True})
                LOGGER.debug(
                    'keyframe_arguments: {}'
                    .format(keyframe_arguments))

                keyframe_data[argument] = mc.keyframe(
                    full_name_attr, **keyframe_arguments)
                LOGGER.debug(
                    'keyframe_data[{}]: {}'
                    .format(argument, keyframe_data[argument]))

            LOGGER.debug('keyframe_data: {}'.format(keyframe_data))

            for argument in keytangent_args:
                keytangent_arguments = {}
                keytangent_arguments.update(shared_arguments)
                keytangent_arguments.update({argument: True})
                keytangent_data[argument] = mc.keyTangent(
                    full_name_attr, **keytangent_arguments)
                LOGGER.debug(
                    'keytangent_data[{}]: {}'
                    .format(argument, keytangent_data[argument]))

            LOGGER.debug('keytangent_data: {}'.format(keytangent_data))

        else:
            keyframe_data['frames'] = [int_min]

        # Update keyframe_data['values'] from keyframe_data['frames']
        keyframe_data['values'] = []

        # When keyframe_data['frames'] is None
        if keyframe_data['frames']:
            for frame in keyframe_data['frames']:
                value = mc.getAttr(full_name_attr, time=frame)
                value_type = type(value)
                LOGGER.debug('value_type: {}'.format(value_type))
                if type(value) is list:
                    LOGGER.debug('value_type: {}'.format(value_type))
                    LOGGER.warning(
                        "list() value detected. Keeping only first value.")
                keyframe_data['values'].append(value)

        # Print Updated keyframe_data
        LOGGER.debug('keyframe_data: {}'.format(keyframe_data))

        # Add key_data to anim_data[attr]
        anim_data[attr] = {
            'keyframe_data': {},
            'keytangent_data': {},
            'infinity_data': {}
        }
        anim_data[attr]['keyframe_data'] = keyframe_data
        anim_data[attr]['keytangent_data'] = keytangent_data
        anim_data[attr]['infinity_data'] = infinity_data

    LOGGER.debug('anim_data: {}'.format(anim_data))

    if progress_callback:
        progress += progress_step
        progress_callback(progress=progress)

    return anim_data


def get_items_anim_data(
        items=None, min_time=None, max_time=None, progress_callback=None):
    """Get Items Animation Data.

    :return: dict containing the name of items (keys) and anim_data (values)
    :rtype: dict
    """
    LOGGER.debug('get_items_anim_data()...')
    LOGGER.debug('items: {}'.format(items))
    LOGGER.debug('min_time: {}'.format(min_time))
    LOGGER.debug('max_time: {}'.format(max_time))

    if not items:
        raise RuntimeError('No item given.')
    if not min_time:
        raise RuntimeError('No min_time given.')
    if not max_time:
        raise RuntimeError('No max_time given.')

    if progress_callback:
        sub_chunk = 9000
        LOGGER.debug('sub_chunk: {}'.format(sub_chunk))

        progress_step = sub_chunk / len(items)
        LOGGER.debug('progress_step: {}'.format(progress_step))

        if not progress_step:
            raise RuntimeError("Progress step is null.")

        progress = progress_callback(query='progress')
        progress_callback(progress=progress)

    anim_keys = {}

    for item in items:
        item_ln_list = mc.ls(item, int=True)
        if len(item_ln_list) != 1:
            raise RuntimeError(
                "More than 1 item has short name '{}'".format(item))
        item_ln = item_ln_list[0]

        item_anim_data = get_item_anim_data(
            item=item_ln, min_time=min_time, max_time=max_time)

        if item_anim_data:
            anim_keys.update(
                {
                    item_ln: item_anim_data
                }
            )

        if progress_callback:
            progress += progress_step
            LOGGER.debug('progress: {}'.format(progress))
            progress_callback(progress=progress)

    return anim_keys


def apply_anim_data_on_item(
        saved_asset_name=None,
        saved_asset_id=None,
        item=None,
        data=None,
        replace_asset=None,
        replace_id=None,
        use_short_name=True,
        ignore_namespace=False,
        time_offset=0.0):
    """Apply Animation Data on Item.

    :return: `True` if animation data have been successfully applyied, `False`
        otherwise
    :rtype: bool
    """
    LOGGER.debug('saved_asset_name: {}'.format(saved_asset_name))
    LOGGER.debug('saved_asset_id: {}'.format(saved_asset_id))
    LOGGER.debug('item: {}'.format(item))
    LOGGER.debug('data: {}'.format(data))
    LOGGER.debug('replace_asset: {}'.format(replace_asset))
    LOGGER.debug('replace_id: {}'.format(replace_id))
    LOGGER.debug('use_short_name: {}'.format(use_short_name))
    LOGGER.debug('time_offset: {}'.format(time_offset))

    if not data:
        raise RuntimeError('Empty data.')

    if not item:
        raise RuntimeError('Empty item.')

    for attr, attr_data in data.items():
        LOGGER.debug('    attr: {}'.format(attr))

        LOGGER.debug('        attr_data:')
        for data, value in attr_data.items():
            LOGGER.debug('            [{}]: {}'.format(data, value))

        frames = attr_data['keyframe_data'].get(
            'frames', [])
        values = attr_data['keyframe_data'].get(
            'values', [])

        # Get Stored keytangent_data
        keytangent_data = attr_data.get(
            'keytangent_data', {})
        LOGGER.debug('        keytangent_data:')
        for data, value in keytangent_data.items():
            LOGGER.debug('            [{}]: {}'.format(data, value))

        # Get Stored infinity_data
        infinity_data = attr_data.get('infinity_data', {})
        LOGGER.debug('        infinity_data:')
        for data, value in infinity_data.items():
            LOGGER.debug('            [{}]: {}'.format(data, value))

        preInfinite = infinity_data.get(
            'preInfinite', 'constant')
        postInfinite = infinity_data.get(
            'postInfinite', 'constant')

        # Get Stored breakdowns data
        breakdowns = attr_data['keyframe_data'].get(
            'breakdown', [])
        if breakdowns:
            LOGGER.debug('        breakdowns:')
            for breakdown in breakdowns:
                LOGGER.debug('            {}'.format(breakdown))

        LOGGER.debug('frames: {}'.format(frames))
        if not frames:
            LOGGER.warning(
                "attr '{}' has no frames data.".format(attr))
            return False

        offsetted_frames = [f + time_offset for f in frames]
        LOGGER.debug('offsetted_frames: {}'.format(offsetted_frames))
        LOGGER.debug('values: {}'.format(values))
        for frame, value in zip(offsetted_frames, values):
            breakdown = False
            if breakdowns:
                if frame in breakdowns:
                    breakdown = True

            mc.setKeyframe(
                item,
                attribute=attr,
                value=value,
                time=frame,
                breakdown=breakdown)

        for i in range(0, len(offsetted_frames)):
            LOGGER.debug('i: {}'.format(i))
            frame = offsetted_frames[i]
            time = (frame, frame)
            LOGGER.debug(
                'frame: {}'.format(frame))
            LOGGER.debug(
                'time: {}'.format(time))

            keytangent_datum = {}

            for key, value in keytangent_data.items():
                smart_value = ''
                if isinstance(value, list):
                    value_length = len(value)
                    LOGGER.debug(
                        'value_length: {}'
                        .format(value_length))
                    LOGGER.debug(
                        'i: {}'
                        .format(i))

                    if i > value_length - 1:
                        LOGGER.debug(
                            'i ({}) clashes with value_length ({}). '
                            'Using last index instead'
                            .format(i, value_length))
                        smart_value = value[-1]
                    else:
                        LOGGER.debug('value: {}'.format(value))
                        smart_value = value[i]
                else:
                    smart_value = value

                LOGGER.debug(
                    "Getting value[{}] '{}' from key '{}' value '{}'"
                    .format(i, smart_value, key, value))
                keytangent_datum[str(key)] = smart_value

            LOGGER.debug('keytangent_datum: {}'.format(keytangent_datum))

            if keytangent_datum:
                keytangent_datum.update({'time': time})
                mc.keyTangent(
                    item, **keytangent_datum)

        LOGGER.debug(
            'infinity_data: {}'
            .format(infinity_data))

        # Apply infinity_data
        mc.setInfinity(
            item,
            preInfinite=str(preInfinite),
            postInfinite=str(postInfinite))
    return True


def set_default_tangent(tangent_mode, tangent_type):
    """Set Default In and Out Tangent Modes.

    :return: `True` if tangent was successfully set, `False` otherwise
    :rtype: bool
    """
    if tangent_mode not in ('in', 'out'):
        LOGGER.warning(
            'Unrecognized tangent mode "{}" (must be either "in" or "out").'
            .format(tangent_mode))
        return False

    settings = {'g': True}
    if tangent_mode == 'in':
        if tangent_type not in IN_TAN_TYPES:
            LOGGER.warning(
                'Unrecognized tangent_type "{}"'.format(tangent_type))
            return False
        settings['itt'] = tangent_type
    elif tangent_mode == 'out':
        if tangent_type not in OUT_TAN_TYPES:
            LOGGER.warning(
                'Unrecognized tangent_type "{}"'.format(tangent_type))
            return False
        settings['ott'] = tangent_type

    LOGGER.debug(
        "Setting default '{}' tangent to type '{}'".format(
            tangent_mode, tangent_type))
    mc.keyTangent(**settings)
    return True


def get_anim_curves():
    """Return All Anim curves.

    :return: a list containing of all animation curves
    :rtype: list
    """
    return mc.ls(typ=ANIM_CURVE_TYPES)


def select_anim_curves():
    """Select all anim curves.

    :return: the amount of selected animation curves
    :rtype: int
    """
    anim_curves = get_anim_curves()
    amount = 0
    if anim_curves:
        amount = len(anim_curves)
        LOGGER.debug('Selecting {} animation curves...'.format(amount))
        mc.select(anim_curves, r=True)
        LOGGER.debug('Selected {} animation curves.'.format(amount))
    else:
        LOGGER.warning('No Animation curve in current scene.')
    return amount


def offset_anim_curve(anim_curve, offset):
    """Offset a single Animation Curve.

    :return: None
    :rtype: None
    """
    mc.keyframe(anim_curve, e=True, iub=True, r=True, o='move', tc=offset)


@undoable
def offset_anim_curves(anim_curves, offset):
    """Offset given Animation Curves.

    :return: None
    :rtype: None
    """
    for anim_curve in anim_curves:
        offset_anim_curve(anim_curve, offset)


def get_item_anim_connections(item, attrs=[]):
    """Get Item animation connections.

    :return: None
    :rtype: None
    """
    specified_amount = len(attrs)
    if not attrs:
        attrs = mc.listAttr(item, keyable=True)
    animated_attributes = []
    for attr in attrs:

        full_name_attr = '.'.join([item, attr])
        LOGGER.debug('{}- {}'.format(SPACE, full_name_attr))

        if not mc.getAttr(full_name_attr, keyable=True):
            LOGGER.warning(
                "{}attribute '{}' is not keyable and will be ignored.".format(
                    SPACE * 2, full_name_attr))
            continue
        connections = mc.listConnections(full_name_attr)
        LOGGER.debug('{}connections: {}'.format(SPACE * 2, connections))
        if connections:
            for connection in connections:
                if mc.objectType(connection) in ANIM_CURVE_TYPES:
                    LOGGER.debug(
                        '{}Appending {} to animated_attributes...'.format(
                            SPACE * 3, full_name_attr))
                    animated_attributes.append(full_name_attr)

    plural = ''
    amount = 0
    if animated_attributes:
        amount = len(animated_attributes)
        if amount > 1:
            plural = 's'
        LOGGER.debug('animated_attributes:')
        for attribute in animated_attributes:
            LOGGER.debug('{}- {}'.format(SPACE, attribute))
    else:
        LOGGER.debug('animated_attributes: {}'.format(animated_attributes))
        amount = 'no'

    attrs_amount = ''
    if specified_amount:
        attrs_amount = '{} specified'.format(specified_amount)
    else:
        attrs_amount = '{} keyables'.format(len(attrs))
    LOGGER.debug(
        "item '{}' has {} animated attribute{} among {}.".format(
            item, amount, plural, attrs_amount))
    return animated_attributes


def toggleManipTool(mode='Move'):
    """
    Toggles given manip tool mode to change following this order:
    Object, Local, World in Move mode
    and Object, Local, Gimbal in Rotate mode
    Default mode is 'Move'

    :return: None
    :rtype: None
    """
    cmd_dict = {
        'Move': (mc.manipMoveContext, ('Objet', 'Local', 'World')),
        'Rotate': (mc.manipRotateContext, ('Objet', 'World', 'Gimbal'))
    }
    manip_command, modes = cmd_dict.get(mode)
    val = manip_command(mode, q=True, mode=True)
    val = 0 if val == 2 else val + 1
    message = '{} {}'.format(mode, modes[val])
    display.message(message)
    manip_command(mode, e=True, mode=val)
