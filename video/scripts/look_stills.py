"""Render the 4 comparison stills for a round with cameras placed from real house positions.  usage: look_stills.py ROUND"""
import json, subprocess, sys, math
rnd = sys.argv[1]; H = json.load(open('/home/user/dropwatch-/video/out/town/houses.json'))
def A(o, x=0, z=0, e='neutral', a=None, r=0.0, s=1.0):
    d = dict(o=o, x=x, z=z, e=e, r=r, s=s, talk=False, look=0, y=0)
    if a: d['a'] = a
    return d
def pick(town, kind, side, zc):
    hs = [h for h in H[town]['houses'] if h['kind'] == kind and (h['x'] < 0) == (side < 0) and abs(h['x']) < 40]
    anchor = H[town]['anchor']; hs.sort(key=lambda h: abs((h['z'] - anchor[2]) - zc)); h = hs[0]
    # front-centre of the porch/shopfront in world coords -> local spec coords (street anchor frame)
    fx = h['x'] + math.sin(h['yaw']) * 6.0; fz = h['z'] + math.cos(h['yaw']) * 6.0
    return [fx - anchor[0], fz - anchor[2]]
crowd = dict(n=26, seed='r' + rnd, area=dict(xs=[-16, 16], zs=[8, -120]), event=999, panic=False)
p = pick('marlow', 'porch', -1, -45); s = pick('ashgrove', 'shop', -1, -30)
S = {'porch': ('marlow', dict(set='street', focus=[p[0] - 2, 5.5, p[1]], cam='low', dist=9.5, h=-2.6, fov=100, ang=1.1, actors=[])),
     'shop': ('ashgrove', dict(set='street', focus=[s[0], 5.5, s[1] - 4], cam='low', dist=22, h=0.4, fov=100, ang=0.95, actors=[])),
     'wide': ('marlow', dict(set='street', focus=[0, 4, -110], cam='high', dist=30, h=7, fov=95, ang=0.0, actors=[])),
     'hero': ('elm', dict(set='street', focus=[0, 3.4, -10], cam='push', dist=11, h=2.4, fov=100, ang=0.08, actors=[A('wren', -1, -10, 'worry')]))}
for k, (town, v) in S.items():
    shot = dict(**{'from': 0, 'to': 30}, room=None, lamps=False, roll=0.0, **v)
    json.dump(dict(durationInFrames=30, words=[], shots=[shot], sets=['street'], town=town, crowd=crowd), open(f'../out/look/p_{k}.json', 'w'))
    r = subprocess.run(['npx', 'remotion', 'still', 'src/index.ts', 'Story3D', f'../out/look/r{rnd}_{k}.png', '--frame=14', '--scale=0.5', '--gl=swangle', '--timeout=500000', f'--props=../out/look/p_{k}.json'], capture_output=True, text=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',f'../out/look/r{rnd}_{k}.png','-vf','split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=13[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,eq=contrast=1.06:saturation=0.82:gamma=1.12:gamma_b=0.82',f'../out/look/r{rnd}_{k}_g.png'])
    print(k, 'ok' if 'Rendered 1/1' in r.stdout + r.stderr else r.stderr[-200:])
