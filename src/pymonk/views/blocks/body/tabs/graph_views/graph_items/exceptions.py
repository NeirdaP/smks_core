from smks_core.src.exceptions import SupaException


class PymonkGraphError(SupaException): pass


class NodeDirectionError(PymonkGraphError): pass


class UnregisteredNodeError(PymonkGraphError): pass
