from .morphology.plural import plural


def get_label(input_list: list, list_name: str):
    # tweak to avoid having several plurals
    if list_name.endswith('s'):
        return list_name
    else:
        return f'{list_name}{plural(input_list)}'
