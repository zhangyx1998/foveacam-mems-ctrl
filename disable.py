from lib.driver import Driver
from lib.util import loop_for


with Driver(verbose=True).enable() as drv:
    for _ in loop_for(2.0):
        drv.recv()
