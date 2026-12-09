"""Render maintained Graphviz source. Mermaid files carry matching semantic diagrams."""
from pathlib import Path
import subprocess

ROOT = Path(__file__).resolve().parent
for name in ('architecture', 'lifecycle', 'producers', 'walkthrough'):
    source = ROOT / f'klip_{name}.dot'
    for fmt in ('svg', 'png'):
        subprocess.run(['dot', f'-T{fmt}', str(source), '-o',
                        str(ROOT / f'klip_{name}.{fmt}')], check=True)
print('Rendered architecture, lifecycle, producer and walkthrough diagrams.')
