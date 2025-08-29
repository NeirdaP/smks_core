# """
#  .. codeauthor:: Steeve VINCENT <https://gitlab.com/firegreen>
# """
# Standard Libraries
import contextlib


@contextlib.contextmanager
def profiling(profile_file=None):
    """
    make a profiling file listing all called functions and the time they were
    executed
    Usage:
    with profiling("my_profile.log"):
        # do_something
    :param profile_file: profiling file path
    """
    import cProfile
    import getpass
    import time
    import os
    import pstats

    try:
        import StringIO as io
    except ImportError:
        import io

    if not profile_file:
        profile_file = os.path.join("./.profiling", "%s_%s.log" % (
            getpass.getuser(), int(time.time())))
    elif not profile_file.endswith('.log'):
        profile_file += "_%s_%s.log" % (getpass.getuser(), int(time.time()))

    profile_file = os.path.abspath(profile_file)
    try:
        os.makedirs(os.path.dirname(profile_file))
    except OSError:
        pass

    pr = cProfile.Profile()
    print("START Profiling")
    pr.enable()

    error = None
    try:
        yield
    except Exception as e:
        error = e
    pr.disable()

    s = io.StringIO()
    try:
        from pstats import SortKey
    except ImportError:
        print(("END Profiling, saving into %s" % profile_file))
        try:
            ps = pstats.Stats(pr, stream=s).sort_stats('cumulative', 'cumtime')
        except KeyError:
            ps = pstats.Stats(pr, stream=s).sort_stats('cumulative')
    else:
        print(("END Profiling, saving into %s" % profile_file))
        sortby = SortKey.CUMULATIVE
        ps = pstats.Stats(pr, stream=s).sort_stats(sortby)

    ps.print_stats()
    with open(profile_file, 'w') as fd:
        fd.write(s.getvalue())

    if error:
        raise error
