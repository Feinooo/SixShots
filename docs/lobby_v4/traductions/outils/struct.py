import sys; sys.path.insert(0,'.')
from lualib import *
for c in LANGS:
    t = lire(DICO+'\\'+c+'.lua')
    other = []
    for n,l in enumerate(t.split('\n'),1):
        if LIGNE.match(l): continue
        s = l.strip()
        if s.startswith('--') and 'LOBBY' not in s and '----' not in s and False: continue
        other.append((n, l[:110]))
    # print structural lines (non-entries) excluding bots content lines and separators
    print('==', c, len(other))
    for n,l in other:
        s=l.strip()
        if s.startswith('-------') : continue
        if s.startswith('--'): print(n, l.strip()[:100])
        elif s in ('return {','textes = {','},','}','bots = {') or s.startswith('--[[') or s=='' : print(n, repr(s))
        elif '= {' in s and s.startswith(('debut','fin','victoire','mort','kill','vengeance','serie','rep_')): pass
        else: print('??', n, l[:110])
