#!/bin/bash
# lance un script de ce dossier avec le Python de Blender (isolé) : bash py.sh <script.py> [arguments]
D="$(cd "$(dirname "$0")" && pwd -W)"
OPENBLAS_NUM_THREADS=1 "C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B -c "import sys,runpy; D=r'$D'; sys.path[:0]=[D, D+'/releve']; sys.argv=sys.argv[1:]; runpy.run_path(D+'/'+sys.argv[0] if not ':' in sys.argv[0] else sys.argv[0], run_name='__main__')" "$@"
