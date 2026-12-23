"""Inspect selected mounts from inside the optional Docker fixture.
Book: Chapter 12, section 12.4
Run: python ch12/container_check.py
"""
from pathlib import Path
import socket
p = Path('/in/doc')
print('input:', p.read_text())
try:
    with p.open('ab') as stream:
        stream.write(b'!')
except OSError as error:
    print('input write errno:', error.errno)
with Path('/out/copy').open('x') as stream:
    stream.write('Copy: ' + p.read_text())
print('neighbor visible at /in/neighbor:', Path('/in/neighbor').exists())
print('interfaces:', [name for _, name in socket.if_nameindex()])
