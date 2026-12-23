"""Select the admission hook for one fixed MCP request.
Book: Chapter 24, section 24.4
Run: python lab.py 24 solo --variant
"""
from pathlib import Path
import sys
from timing import admitted
import pipe_desk as protocol_server

if __name__ == "__main__":
    protocol_server.dispatch = admitted
    protocol_server.serve(Path(sys.argv[1]))
