import json, subprocess, sys
tag=sys.argv[1]
def A(o,x,z,e='worry'): return dict(o=o,x=x,z=z,e=e,r=0.0,s=1.0,talk=False,look=0,y=0)
TH=dict(saltgrass='beach',vesper='neon',bayou='bayou',pelican='harbor'); OU=dict(saltgrass='surf',vesper='neon',bayou='bayou',pelican='harbor')
crowd0=dict(n=24,seed='gta',area=dict(xs=[-14,14],zs=[6,-90]),event=999,panic=False)
V={'saltgrass':[('char',[0,3.6,-10],'close',6,0.4,0.5),('hero',[0,3.4,-10],'push',12,2.2,0.15),('wide',[0,4,-110],'high',40,24,0.15),('shore',[0,5,-200],'high',40,24,0.0)],
   'vesper':[('char',[0,3.6,-8],'close',6,0.4,0.5),('hero',[0,3.4,-8],'push',12,2.0,0.15),('wide',[0,4,-100],'high',40,24,0.15)],
   'bayou':[('char',[0,3.6,-10],'close',6,0.4,0.5),('hero',[0,3.4,-10],'push',12,2.2,0.1),('wide',[0,4,-110],'high',40,24,0.15)],
   'pelican':[('char',[0,3.6,-10],'close',6,0.4,0.5),('hero',[0,3.4,-10],'push',12,2.2,0.15),('wide',[0,4,-150],'high',40,24,0.15),('wide2',[0,4,-150],'high',40,24,2.1)]}
import sys
ONLY=set(sys.argv[2:])
for t,vs in V.items():
  for nm,foc,cam,d,h,ang in vs:
    if ONLY and f'{t}:{nm}' not in ONLY: continue
    shot=dict(**{'from':0,'to':30},room=None,lamps=False,roll=0.0,set='street',focus=foc,cam=cam,dist=d,h=h,fov=100,ang=ang,actors=[A(OU[t],-1,foc[2])] if nm in('hero','char') else [])
    crowd=dict(crowd0,theme=TH[t])
    f=f'/home/user/dropwatch-/video/out/gta/p_{t}_{nm}.json'
    json.dump(dict(durationInFrames=30,words=[],shots=[shot],sets=['street'],town=t,crowd=crowd),open(f,'w'))
    o=f'/home/user/dropwatch-/video/out/gta/{tag}_{t}_{nm}.png'
    r=subprocess.run(['npx','remotion','still','src/index.ts','Story3D',o,'--frame=14','--scale=0.5','--gl=swangle','--timeout=500000',f'--props={f}'],capture_output=True,text=True,cwd='remotion')
    print(t,nm,'ok' if 'Rendered 1/1' in r.stdout+r.stderr else (r.stderr+r.stdout)[-300:])
    subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-vf','split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=13[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,eq=contrast=1.06:saturation=0.9:gamma=1.1',o.replace('.png','_g.png')])
