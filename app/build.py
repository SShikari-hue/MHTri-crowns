#!/usr/bin/env python3
"""Crea l'eseguibile per il sistema e l'architettura su cui gira (PyInstaller).

  python -m pip install pyinstaller
  python build.py      Windows ->  dist/MHTri-crowns-windows-<arch>.exe
                       Linux   ->  dist/MHTri-crowns-linux-<arch>.AppImage   (scarica appimagetool se manca)
                       macOS   ->  dist/MHTri-crowns-macos-<arch>.zip        (non distribuito, non provato)

PyInstaller non compila per altri sistemi: si lancia su ognuno, oppure si usa il workflow
.github/workflows/build-app.yml che lo fa da solo per Windows e Linux, x86-64 e ARM64.
"""
import os, platform, shutil, stat, subprocess, sys, urllib.request

NAME = 'MHTri-crowns'
ENTRY = 'crowns_app.py'
TITLE = 'Corone di Tri'
COMMENT = 'Monster Hunter Tri: quante quest abbandonare per una corona d\'oro'
DATA = [os.path.join('..', 'data', 'mh3_pal.json'), 'icon.png']   # file inclusi accanto all'eseguibile
HERE = os.path.dirname(os.path.abspath(__file__))
TOOL_URL = 'https://github.com/AppImage/appimagetool/releases/download/continuous/appimagetool-%s.AppImage'


def arch():
    a = platform.machine().lower()
    return {'amd64': 'x64', 'x86_64': 'x64', 'arm64': 'arm64', 'aarch64': 'arm64'}.get(a, a)


def tag():
    osn = {'win32': 'windows', 'darwin': 'macos'}.get(sys.platform, 'linux')
    return '%s-%s-%s' % (NAME, osn, arch())


def pyinstaller(name, onefile):
    args = [sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean', '--windowed', '--name', name,
            '--distpath', 'dist', '--workpath', os.path.join('build', name), '--specpath', 'build',
            '--icon', os.path.join(HERE, 'icon.ico')]
    if onefile:
        args.append('--onefile')
    for d in DATA:
        args += ['--add-data', '%s%s.' % (os.path.join(HERE, d), os.pathsep)]
    args.append(ENTRY)
    subprocess.check_call(args)


def appimagetool():
    """appimagetool dal PATH, da $APPIMAGETOOL o scaricato in build/"""
    tool = os.environ.get('APPIMAGETOOL') or shutil.which('appimagetool')
    if tool:
        return tool
    m = {'x64': 'x86_64', 'arm64': 'aarch64'}[arch()]
    tool = os.path.join(HERE, 'build', 'appimagetool-%s.AppImage' % m)
    if not os.path.exists(tool):
        os.makedirs(os.path.dirname(tool), exist_ok=True)
        print('scarico', TOOL_URL % m)
        urllib.request.urlretrieve(TOOL_URL % m, tool)
        os.chmod(tool, os.stat(tool).st_mode | stat.S_IEXEC)
    return tool


def appimage(name):
    """PyInstaller in cartella -> AppDir -> .AppImage"""
    pyinstaller(name, onefile=False)
    appdir = os.path.join('build', name + '.AppDir')
    shutil.rmtree(appdir, ignore_errors=True)
    shutil.copytree(os.path.join('dist', name), os.path.join(appdir, 'usr', 'bin', NAME))
    shutil.rmtree(os.path.join('dist', name))
    low = NAME.lower()
    shutil.copy('icon.png', os.path.join(appdir, low + '.png'))
    shutil.copy('icon.png', os.path.join(appdir, '.DirIcon'))
    with open(os.path.join(appdir, low + '.desktop'), 'w') as f:
        f.write('[Desktop Entry]\nType=Application\nName=%s\nComment=%s\nExec=%s\nIcon=%s\n'
                'Categories=Game;Utility;\nTerminal=false\n' % (TITLE, COMMENT, NAME, low))
    run = os.path.join(appdir, 'AppRun')
    with open(run, 'w') as f:
        f.write('#!/bin/sh\nHERE="$(dirname "$(readlink -f "$0")")"\n'
                'exec "$HERE/usr/bin/%s/%s" "$@"\n' % (NAME, name))
    os.chmod(run, 0o755)
    out = os.path.join('dist', name + '.AppImage')
    env = dict(os.environ, ARCH={'x64': 'x86_64', 'arm64': 'aarch64'}[arch()], APPIMAGE_EXTRACT_AND_RUN='1')
    subprocess.check_call([appimagetool(), '--no-appstream', appdir, out], env=env)
    return out


def main():
    os.chdir(HERE)
    name = tag()
    if sys.platform == 'darwin':          # .app (cartella) zippato
        pyinstaller(name, onefile=False)
        shutil.make_archive(os.path.join('dist', name), 'zip', 'dist', name + '.app')
    elif sys.platform == 'win32':
        pyinstaller(name, onefile=True)
    else:
        appimage(name)
    print('fatto:', os.path.join(HERE, 'dist'))


if __name__ == '__main__':
    main()
