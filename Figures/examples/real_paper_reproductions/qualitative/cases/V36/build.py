#!/usr/bin/env python3
from pathlib import Path
import subprocess,sys
root=Path(__file__).resolve().parents[2]
subprocess.run([sys.executable,str(root/'rebuild.py'),Path(__file__).resolve().parent.name,*sys.argv[1:]],check=True)
