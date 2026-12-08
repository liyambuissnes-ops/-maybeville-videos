import sys, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, HERE)
import registry as REG
open(os.path.join(HERE, 'logs', 'all_variants.txt'), 'w').write(' '.join('%s:%s' % (k, v) for (n, k, g, mod, var, refs, t) in REG.ROOMS for v in var))
