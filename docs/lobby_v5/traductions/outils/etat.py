import sys; sys.path.insert(0, ".")
from lualib import *
import collections
ref = None
for c in LANGS:
    e = dico(c)
    cles = [k for k, v, n in e]
    dup = [k for k, n in collections.Counter(cles).items() if n > 1]
    print(c, len(e), "uniques", len(set(cles)), "doublons", dup[:5])
    if ref is None: ref = set(cles); rc = c
    else:
        print("   absentes vs fr:", len(ref - set(cles)), " en plus vs fr:", len(set(cles) - ref))
