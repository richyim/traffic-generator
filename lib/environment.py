import sys
import os
import platform
import subprocess

DAEMON_FLAG = "--is-daemon-child"

def daemonize():
    """Isolates the process into a cross-platform background daemon instance."""
    if DAEMON_FLAG in sys.argv:
        return

    current_os = platform.system()
    script_path = os.path.abspath(sys.argv[0])
    args = [sys.executable, script_path, DAEMON_FLAG]

    if current_os == "Windows":
        subprocess.Popen(args, creationflags=0x00000008, close_fds=True)
        sys.exit(0)

    elif current_os in ["Darwin", "Linux"]:
        devnull = os.open(os.devnull, os.O_RDWR)
        subprocess.Popen(
            args,
            stdin=devnull,
            stdout=devnull,
            stderr=devnull,
            close_fds=True,
            env=os.environ.copy()
        )
        os.close(devnull)
        sys.exit(0)

