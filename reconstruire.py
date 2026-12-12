"""Recrée le jeu depuis les sources, avec --animations pour refaire les planches."""
from pathlib import Path
import subprocess, sys
root = Path(__file__).resolve().parent
(root/'output').mkdir(exist_ok=True)
for script in ('assemble.py', 'publish.py' if '--animations' in sys.argv else 'build.py'):
    subprocess.run([sys.executable,script],cwd=root/'work',check=True)
print(root/'output'/'index.html')
