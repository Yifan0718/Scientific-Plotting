"""Use each distribution's documented CLI while preserving argument boundaries."""
from __future__ import annotations

from functools import lru_cache
import subprocess


@lru_cache(maxsize=8)
def engine_info(executable: str) -> dict:
    proc = subprocess.run([executable, '--version'], capture_output=True, text=True,
                          encoding='utf-8', errors='replace', timeout=30)
    if proc.returncode:
        raise RuntimeError('TeX engine did not return its version: ' + proc.stderr[-1000:])
    version = (proc.stdout or proc.stderr).strip()
    return {'version': version.splitlines()[0],
            'distribution': 'miktex' if 'miktex' in version.lower() else 'web2c'}


def tex_command(executable: str, filename: str, recorder: bool = True) -> list[str]:
    if engine_info(executable)['distribution'] == 'miktex':
        argv = [executable, '--interaction=nonstopmode', '--halt-on-error',
                '--c-style-errors', '--disable-write18', '--disable-installer']
        if recorder:
            argv.append('--recorder')
    else:
        argv = [executable, '-interaction=nonstopmode', '-halt-on-error',
                '-file-line-error', '-no-shell-escape']
        if recorder:
            argv.append('-recorder')
    return argv + [filename]
