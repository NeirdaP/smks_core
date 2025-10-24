def test_reduce_key_index():
    from collections import OrderedDict
    from smks_core.src.smks_utils.python.ordered_dicts import decrement_key_index
    ordered_dict = OrderedDict([('a', 1), ('b', 2), ('c', 3), ('d', 4),
                                ('e', 5)])
    new_dict = decrement_key_index(ordered_dict, 'e')
    print(new_dict)
    assert list(new_dict.keys()).index('e') == 3
    assert new_dict['e'] == 5
