"""PID 1 inside the isolated runner. Exit at the wall deadline even if the host disconnects."""
import os
import signal
import subprocess
import sys
import time


def stop(_sig, _frame):
    os._exit(124)  # PID namespace teardown also terminates descendants.


deadline = float(sys.argv[1])
remaining = deadline - time.time()
if remaining <= 0:
    sys.exit(124)
signal.signal(signal.SIGALRM, stop)
signal.setitimer(signal.ITIMER_REAL, remaining)
sys.exit(subprocess.run(sys.argv[2:], stdin=subprocess.DEVNULL).returncode)
