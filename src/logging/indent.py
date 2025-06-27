class Indent(object):
    def __init__(self, base_indent):
        if not isinstance(base_indent, int):
            raise TypeError(f'Expected an integer as base_indent, '
                            f'got {base_indent} ({type(base_indent)})')
        self.base_indent = base_indent

    @property
    def space(self):
        return ' ' * 4

    def nt(self, i=0):
        if not isinstance(i, int):
            raise TypeError(f'Expected an integer as i, got {i} ({type(i)})')
        # print('SPACE: {} ({})'.format(SPACE, type(SPACE)))
        # print('self.base_indent: {} ({})'.format(
        #     self.base_indent, type(self.base_indent)))
        # print('i: {} ({})'.format(i, type(i)))

        if self.space is None:
            raise TypeError('self.space is None')
        return self.space * (self.base_indent + i)
