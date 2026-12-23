"""Transfer atom-attached offsets between two cold starts on one Linux node."""
import argparse
import os
from pathlib import Path
import secrets
import socket
import subprocess


def exchange(listener, proc, grid):
    while True:
        try:
            conn, _ = listener.accept()
            break
        except socket.timeout:
            if proc.poll() is not None:
                raise RuntimeError("ABACUS exited before grid transfer")
    with conn:
        if grid is not None:
            conn.sendall(grid)
            return
        received = bytearray()
        while chunk := conn.recv(65536):
            received.extend(chunk)
        if not received or len(received) % 24:
            raise ValueError("Incomplete grid offsets")
        return received


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ideal", type=Path, help="staged ideal input directory")
    parser.add_argument("target", type=Path, help="staged second input directory")
    parser.add_argument("command", nargs=argparse.REMAINDER, help="MPI launcher, options and executable")
    args = parser.parse_args()
    if not args.command:
        parser.error("Supply an MPI launch command")
    if args.ideal.resolve() == args.target.resolve():
        parser.error("Use separate directories")
    key = "rirs-" + secrets.token_hex(16)
    grid = None
    with socket.socket(socket.AF_UNIX) as listener:
        listener.bind("\0" + key)
        listener.listen(1)
        listener.settimeout(5)
        for folder in (args.ideal, args.target):
            env = dict(os.environ, RIRS_GRID_SOCKET=key)
            env.pop("RIRS_IDEAL", None)
            if folder == args.ideal:
                env["RIRS_IDEAL"] = "1"
            with (folder / "stdout").open("x") as output:
                with subprocess.Popen(args.command, cwd=folder, env=env, stdout=output) as proc:
                    try:
                        received = exchange(listener, proc, grid)
                    except BaseException:
                        proc.terminate()
                        raise
                    if proc.wait():
                        raise RuntimeError(f"ABACUS failed in {folder}")
                    if grid is None:
                        grid = received
                    print(folder.name, "offsets", len(grid) // 24, flush=True)


if __name__ == "__main__":
    main()
