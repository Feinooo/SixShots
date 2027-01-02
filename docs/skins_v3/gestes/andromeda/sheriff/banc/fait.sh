#!/bin/bash
# recolle le module, écrit les gestes, puis les planches demandées : bash fait.sh <dossier> <scènes et options d'apercu.py>
cd "$(dirname "$0")"; PY="/c/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe"; export PYTHONIOENCODING=utf-8
"$PY" -I -B assembler.py "$(cygpath -m "$PWD/..")" && "$PY" -I -B gestes.py && { S="$1"; shift; for q in "$@"; do [[ $q == *=* ]] || "$PY" -I -B apercu.py "$S" "$q" $(for o in "$@"; do [[ $o == *=* ]] && echo "$o"; done); done; }
