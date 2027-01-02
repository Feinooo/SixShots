#!/bin/bash
# lance un script de ce dossier avec le Python de Blender (numpy, OpenImageIO)
D="C:/Users/User/Documents/SixShots/blender/skins_v2/switchback/gestes/releve"
S="$1"; shift
"C:/Program Files/Blender Foundation/Blender 5.3/5.3/python/bin/python.exe" -I -B -c "import sys,runpy; sys.path.insert(0,r'$D'); sys.argv=sys.argv[1:]; runpy.run_path(sys.argv[0], run_name='__main__')" "$S" "$@"
