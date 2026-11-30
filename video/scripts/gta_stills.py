import json, subprocess
def A(o,x,z,e='worry'): return dict(o=o,x=x,z=z,e=e,r=0.0,s=1.0,talk=False,look=0,y=0)
crowd=dict(n=22,seed='gta',area=dict(xs=[-14,14],zs=[6,-90]),event=999,panic=False)
for t,(foc,cam,d,h,ang) in dict(saltgrass=([0,3.4,-10],'push',12,2.2,0.15),vesper=([0,3.4,-8],'push',12,2.0,0.15),bayou=([0,3.4,-10],'push',12,2.2,0.1),pelican=([0,3.4,-10],'push',12,2.2,0.15)).items():
    shot=dict(**{'from':0,'to':30},room=None,lamps=False,roll=0.0,set='street',focus=foc,cam=cam,dist=d,h=h,fov=100,ang=ang,actors=[A('wren',-1,-10)])
    json.dump(dict(durationInFrames=30,words=[],shots=[shot],sets=['street'],town=t,crowd=crowd),open(f'/home/user/dropwatch-/video/out/gta/p_{t}.json','w'))
    r=subprocess.run(['npx','remotion','still','src/index.ts','Story3D',f'/home/user/dropwatch-/video/out/gta/{t}.png','--frame=14','--scale=0.5','--gl=swangle','--timeout=500000',f'--props=../out/gta/p_{t}.json'],capture_output=True,text=True,cwd='remotion')
    print(t,'ok' if 'Rendered 1/1' in r.stdout+r.stderr else (r.stderr+r.stdout)[-300:])
