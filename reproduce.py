#!/usr/bin/env python3
"""Build the two C++17 verifiers in a private temporary folder, then replay."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess as sp
import sys
from tempfile import TemporaryDirectory

BASE = Path(__file__).resolve().parent


def find_compiler():
    env = os.environ.copy()
    names = ('cl.exe','g++','clang++') if os.name == 'nt' else ('c++','g++','clang++')
    for name in names:
        path = shutil.which(name)
        if path:
            return path, env
    if os.name == 'nt':
        locator = Path(env.get("ProgramFiles(x86)", r"C:\Program Files (x86)")) / (
            "Microsoft Visual Studio/Installer/vswhere.exe")
        if locator.is_file():
            vs = sp.check_output([str(locator), '-latest', '-products', '*', '-requires',
                  'Microsoft.VisualStudio.Component.VC.Tools.x86.x64', '-property',
                  'installationPath', '-utf8']).decode('utf-8-sig').strip()
            script = Path(vs) / 'VC/Auxiliary/Build/vcvars64.bat'
            if vs and script.is_file():
                # Only obtain the installed MSVC build environment in a child.
                # No shell is used for compiling or running the verification.
                cmd = 'cmd.exe /d /u /s /c "call "' + str(script) + '" >nul && set"'
                for entry in sp.check_output(cmd).decode('utf-16le').splitlines():
                    key, sep, val = entry.partition('=')
                    if sep and key:
                        env[key.upper()] = val
                compiler = shutil.which('cl.exe', path=env.get('PATH',''))
                if compiler:
                    return compiler, env
    raise SystemExit('C++17 compiler not found. Try an x64 Visual Studio developer shell, GCC or Clang.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--threads', type=int, default=min(8, os.cpu_count() or 1))
    parser.add_argument('--engine', choices=('both', 'sweep', 'gram'), default='both')
    parser.add_argument('--avx2', action='store_true', help='use only on AVX2 hardware')
    args = parser.parse_args()
    if not 1 <= args.threads <= 128:
        parser.error('choose from 1 to 128 threads')
    cc, env = find_compiler()
    print('Compiler:', cc, flush=True)
    stages = ['sweep','gram'] if args.engine == 'both' else [args.engine]
    with TemporaryDirectory(prefix='hankel21-') as tmp:
        run = [sys.executable, '-u', str(BASE/'verify.py'), '--threads', str(args.threads)]
        for stem in stages:
            src = str(BASE/(stem+'.cpp'))
            exe = str(Path(tmp)/(stem+('.exe' if os.name == 'nt' else '')))
            if Path(cc).name.lower() == 'cl.exe':
                build = [cc,'/nologo','/O2','/std:c++17','/utf-8','/EHsc','/MT']
                if args.avx2:
                    build += ['/arch:AVX2','/DUSE_AVX2']
                build += [src,'/Fe:'+exe]
            else:
                build = [cc,'-O3','-std=c++17','-pthread']
                if args.avx2:
                    build += ['-mavx2','-DUSE_AVX2']
                build += [src,'-o',exe]
            sp.run(build, cwd=tmp, env=env, check=True)
            run.extend(['--'+stem, exe])
        sp.run(run, cwd=tmp, check=True)

if __name__ == '__main__':
    main()
