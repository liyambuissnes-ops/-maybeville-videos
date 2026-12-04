"""Backyard in snow: runs match_backyard.py with the snow flag. -- night"""
import sys, os
sys.argv.append('snow')
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'match_backyard.py')
exec(compile(open(p).read(), p, 'exec'))
