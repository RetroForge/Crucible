#!/usr/bin/env python3
"""Start a disposable server, query its status, and shut it down cleanly."""
import argparse
import hashlib
import json
import queue
import shutil
import socket
import struct
import subprocess
import threading
import time
from pathlib import Path


def varint(value):
    out = bytearray()
    while True:
        byte = value & 127
        value >>= 7
        out.append(byte | (128 if value else 0))
        if not value:
            return bytes(out)


def read_varint(sock):
    value = 0
    for offset in range(0, 35, 7):
        byte = sock.recv(1)
        if not byte:
            raise EOFError('Server closed status connection')
        value |= (byte[0] & 127) << offset
        if byte[0] < 128:
            return value
    raise ValueError('Invalid VarInt')


def status(port):
    with socket.create_connection(('127.0.0.1', port), timeout=10) as sock:
        host = b'localhost'
        packet = b'\x00' + varint(5) + varint(len(host)) + host + struct.pack('>H', port) + b'\x01'
        sock.sendall(varint(len(packet)) + packet + b'\x01\x00')
        read_varint(sock)
        if read_varint(sock) != 0:
            raise ValueError('Unexpected status packet')
        size = read_varint(sock)
        body = bytearray()
        while len(body) < size:
            chunk = sock.recv(size - len(body))
            if not chunk:
                raise EOFError('Incomplete status response')
            body.extend(chunk)
        return json.loads(body)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--jar', required=True, type=Path)
    parser.add_argument('--java', required=True, type=Path)
    parser.add_argument('--directory', required=True, type=Path, help='New disposable server directory')
    parser.add_argument('--libraries', type=Path, help='Extracted libraries directory from packageLibraries')
    parser.add_argument('--mods', type=Path)
    parser.add_argument('--plugin', type=Path, help='CrucibleSmoke Bukkit test plugin jar')
    parser.add_argument('--expect-mod', action='append', default=[], help='Required active Forge mod ID')
    parser.add_argument('--port', type=int, default=25585)
    parser.add_argument('--timeout', type=int, default=300)
    parser.add_argument('--accept-eula', action='store_true', required=True)
    args = parser.parse_args()
    root = Path(__file__).resolve().parent.parent
    directory = args.directory.resolve()
    directory.mkdir(parents=True, exist_ok=False)
    shutil.copy2(args.jar.resolve(), directory / 'server.jar')
    if args.libraries:
        (directory / 'libraries').symlink_to(args.libraries.resolve(), target_is_directory=True)
    mods = sorted(args.mods.glob('*.jar')) if args.mods else []
    (directory / 'mods').mkdir()
    for mod in mods:
        shutil.copy2(mod, directory / 'mods' / mod.name)
    if args.plugin:
        (directory / 'plugins').mkdir()
        shutil.copy2(args.plugin.resolve(), directory / 'plugins' / 'CrucibleSmoke.jar')
    (directory / 'eula.txt').write_text('eula=true\n')
    (directory / 'server.properties').write_text(
        f'server-ip=127.0.0.1\nserver-port={args.port}\nonline-mode=false\n'
        'level-type=FLAT\ngenerate-structures=false\nspawn-protection=0\nview-distance=3\n'
    )
    import os
    env = dict(os.environ, JAVA_BIN=str(args.java.resolve()))
    proc = subprocess.Popen([str(root / 'scripts/start-server'), 'server.jar'], cwd=directory,
                            env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                            stderr=subprocess.STDOUT, text=True, bufsize=1)
    lines = queue.Queue()

    def read_output():
        with (directory / 'console.log').open('w') as log:
            for line in proc.stdout:
                log.write(line)
                log.flush()
                lines.put(line)
        lines.put(None)

    reader = threading.Thread(target=read_output, daemon=True)
    reader.start()
    result = {
        'java': str(args.java),
        'server_sha256': hashlib.sha256((directory / 'server.jar').read_bytes()).hexdigest(),
        'mods': [m.name for m in mods],
        'mod_sha256': {m.name: hashlib.sha256(m.read_bytes()).hexdigest() for m in mods},
        'passed': False,
    }
    try:
        deadline = time.monotonic() + args.timeout
        while time.monotonic() < deadline:
            try:
                line = lines.get(timeout=1)
            except queue.Empty:
                continue
            if line is None:
                raise RuntimeError(f'Server exited before ready: {proc.wait()}')
            if 'Done (' in line:
                break
        else:
            raise TimeoutError('Server startup timeout')
        result['status'] = status(args.port)
        if result['status']['version']['protocol'] != 5:
            raise RuntimeError('Server did not report Minecraft 1.7.10 protocol 5')
        proc.stdin.write('version\nlist\nsave-all\nstop\n')
        proc.stdin.flush()
        exit_code = proc.wait(timeout=90)
        reader.join(timeout=5)
        console = (directory / 'console.log').read_text()
        if exit_code != 0 or 'Stopping server' not in console:
            raise RuntimeError(f'Unclean shutdown: {exit_code}')
        if args.plugin:
            if not any('[CrucibleSmoke]' in line and 'Bukkit API ready:' in line
                       for line in console.splitlines()):
                raise RuntimeError('Bukkit test plugin did not enable')
            active_line = next((line for line in console.splitlines()
                                if '[CrucibleSmoke]' in line and 'Active Forge mods:' in line), '')
            active = active_line.split('Active Forge mods: ', 1)[-1].strip().split(',')
            result['active_mods'] = active
            status_mods = {mod['modid'] for mod in result['status'].get('modinfo', {}).get('modList', [])}
            if not set(args.expect_mod).issubset(status_mods):
                raise RuntimeError('Required mods missing from Minecraft status response')
            missing = set(args.expect_mod) - set(active)
            if missing:
                raise RuntimeError('Missing active Forge mods: ' + ','.join(sorted(missing)))
        elif args.expect_mod:
            raise RuntimeError('--expect-mod requires --plugin')
        if 'Crucible' not in console or 'Saving chunks' not in console:
            raise RuntimeError('Missing server identity or world-save evidence')
        result['exit_code'] = exit_code
        result['passed'] = True
    except Exception as error:
        result['error'] = str(error)
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=15)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()
        reader.join(timeout=5)
        (directory / 'result.json').write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result['passed'] else 1)


if __name__ == '__main__':
    main()
