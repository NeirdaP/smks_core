

def test_limb_loc_types():
    from smks_core.rigging.pymonk.limbs import limb_loc_controller
    test_controller = limb_loc_controller.LimbLocController()
    for side in ('left', 'right', 'center'):
        for test_limb_type in ('eye', ):
            # Create a new limb loc of test_limb_type
            limb_loc = test_controller.create_new_limb_loc(test_limb_type,
                                                           side=side)
            limb_type = limb_loc.otherType.get()
            if not limb_type == test_limb_type:
                raise TypeError('Expected a limb_type \'{}\' on new limb_loc, '
                                'got {}'.format(test_limb_type, limb_type))
            limb_side = limb_loc.get_side_name()
            if limb_side != side:
                raise RuntimeError('Expected side \'{}\', got {}'.format(
                    side, limb_side))

            limb_locs = test_controller.list_limb_locs()
            if not limb_locs:
                RuntimeError('No limb locs were created')

            limb_locs_of_type = test_controller.get_limb_locs_of_type(
                test_limb_type)
            if not limb_locs_of_type:
                RuntimeError('No limb locs of type {} were created'.format(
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

    

