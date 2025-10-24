from smks_core.src.smks_utils.logging import LOGGER
from maya import cmds


def copy_anim(controllers_list=None, old_namespace='', new_namespace='',
              time_start=0, time_end=0, debug=0):

    logger = LOGGER.getLogger("smks_core.maya")

    for item in controllers_list:
        new_item = item.replace(old_namespace, new_namespace)
        # print new_item
        not_found_items = []
        if not cmds.objExists(new_item):
            not_found_items.append(new_item)
        else:
            if debug:
                print((
                    "copying animation keys from {} to {}"
                    .format(item, new_item)))

            for frame in range(time_start, time_end + 1):
                if debug:
                    print("Setting frame to {}".format(frame))
                # cmds.currentTime(frame)

                if debug:
                    print("Selecting item: {}".format(item))
                cmds.select(item, replace=True)
                # maya.mel.eval("timeSliderCopyKey;")
                anim_data = cmds.copyKey(item, time=(frame, frame))
                if anim_data:
                    if debug:
                        print("Selecting new_item: {}".format(new_item))
                    cmds.select(new_item, replace=True)
                    # maya.mel.eval("timeSliderPasteKey false;")
                    cmds.pasteKey(new_item, time=(frame, frame))
                else:
                    if debug:
                        print('No anim data at frame {}'.format(frame))

        if not_found_items:
            print('\nFollowing items could not be found:')
            for not_found_item in not_found_items:
                print(('    - {}'.format(not_found_item)))
            print('\n')

            logger.warning(
                'Some items could not be found! '
                '(see script editor for detail)')
