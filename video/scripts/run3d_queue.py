#!/usr/bin/env python3
"""Usage: run3d_queue.py DATE name1 name2 ...   renders each story (single browser tab, chunked), then finishes + QCs it. Progress in out/<DATE>/queue.log"""
import sys, time, traceback
sys.path.insert(0, __import__('os').path.dirname(__file__))
import story3d as S
date, names = sys.argv[1], sys.argv[2:]
for n in names:
    t0 = time.time()
    try:
        S.render_parts(date, n); f = S.finish(date, n); print('DONE', n, f, 'in', round((time.time() - t0) / 60), 'min', flush=True)
    except Exception as e:
        print('FAILED', n, e, flush=True); traceback.print_exc()
