from smks_core.maya.rigging.pymonk.limbs.settings import LimbSettingsManager


def test_limb_loc_types():
    from smks_core.maya.rigging.pymonk.assets.asset_controller import AssetController
    test_controller = AssetController()
    for side in ('left', 'right', 'center'):
        for test_limb_type in ('eye', ):
            # Create a new limbs loc of test_limb_type
            limb_settings = LimbSettingsManager.get_from_name(test_limb_type)
            pymel_limb = test_controller.get_initialized_pymel_limb(
                limb_type=test_limb_type, limb_settings=limb_settings)
            limb_type = pymel_limb.otherType.get()
            if not limb_type == test_limb_type:
                raise TypeError('Expected a limb_type \'{}\' on new limb_loc, '
                                'got {}'.format(test_limb_type, limb_type))
            limb_side = pymel_limb.get_side_name()
            if limb_side != side:
                raise RuntimeError('Expected side \'{}\', got {}'.format(
                    side, limb_side))

            pymel_limbs = test_controller.get_pymel_limbs()
            if not pymel_limbs:
                RuntimeError('No limbs locs were created')

            pymel_limbs_of_type = test_controller.get_pymel_limbs_of_type(
                test_limb_type)
            if not pymel_limbs_of_type:
                RuntimeError('No limbs locs of type {} were created'.format(
                    test_limb_type))
    print('Success!')


def run():
    """
    Use case of character creation with Pymonk
    :return:
    :rtype:
    """

    # Create a Root LimbLoc

    # Add a Spine to the Root LimbLoc

    # Add a Neck to the Spine LimbLoc

    # Add a Head to the Neck LimbLoc

    

