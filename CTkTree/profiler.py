import cProfile
import pstats
import io
from pstats import SortKey
import time


def Profiler(function):

    def inner(*args, **kwargs):
        start = time.time()
        pr = cProfile.Profile()
        pr.enable()
        returnval = function(*args, **kwargs)
        pr.disable()

        s = io.StringIO()
        sortby = SortKey.CUMULATIVE
        ps = pstats.Stats(pr, stream=s).sort_stats(sortby)
        ps.print_stats()
        ps.dump_stats("profile.tmp")
        print(s.getvalue())
        print(time.time() - start)
        return returnval
    return inner
