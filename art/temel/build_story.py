import sys, json
src, assets, out = sys.argv[1:4]
s = open(src, encoding='utf8').read(); a = open(assets).read()
assert s.count('__ASSETS__') == 1
open(out, 'w', encoding='utf8').write(s.replace('__ASSETS__', a))
