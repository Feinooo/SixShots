import sys; sys.path.insert(0,'.')
from lualib import *
src = entrees_source(lire(SRC))
bad = [x for x in src if x[0] is None]
print("entrées source", len(src), "non lues", len(bad))
for b in bad[:10]: print(b[2], b[3][:200])
cles_src = [x[0] for x in src if x[0] is not None]
import collections
print("doublons source", [k for k,n in collections.Counter(cles_src).items() if n>1])
dk = [k for k,v,n in dico("fr")]
print("dico", len(dk), "source", len(cles_src))
print("dans source pas dico:", [k for k in cles_src if k not in set(dk)])
print("dans dico pas source:", [k for k in dk if k not in set(cles_src)])
