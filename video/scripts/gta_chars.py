import json, subprocess, sys
O='/home/user/dropwatch-/video/out/gta/chars'; import os; os.makedirs(O, exist_ok=True)
GR='split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=13[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,eq=contrast=1.06:saturation=0.9:gamma=1.1'
def A(o,x,z,e='neutral',r=0.0,a=None): 
    d=dict(o=o,x=x,z=z,e=e,r=r,s=1.0,talk=False,look=0,y=0)
    if a: d['a']=a
    return d
def still(name,town,outfit,view,expr='neutral',a=None):
    z=-10
    if view=='front': foc,d,h,fov,r=[0,4.0,z],13,0.6,52,0.0
    elif view=='side': foc,d,h,fov,r=[0,4.0,z],13,0.6,52,1.5708
    else: foc,d,h,fov,r=[0,5.0,z],4.6,0.0,50,0.0
    shot=dict(**{'from':0,'to':30},room=None,lamps=False,roll=0.0,set='street',focus=foc,cam='close' if view=='close' else 'push',dist=d,h=h,fov=fov,ang=0.0,actors=[A(outfit,0,z,expr,r,a)])
    f=f'{O}/p_{name}.json'; json.dump(dict(durationInFrames=30,words=[],shots=[shot],sets=['street'],town=town,crowd=None),open(f,'w'))
    o=f'{O}/{name}.png'
    r_=subprocess.run(['npx','remotion','still','src/index.ts','Story3D',o,'--frame=14','--scale=0.5','--gl=swangle','--timeout=500000',f'--props={f}'],capture_output=True,text=True,cwd='/home/user/dropwatch-/video/remotion')
    ok='Rendered 1/1' in r_.stdout+r_.stderr; print(name,'ok' if ok else (r_.stderr+r_.stdout)[-200:],flush=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-vf',GR,o.replace('.png','_g.png')])
which=sys.argv[1]
if which=='looks':
    for who in ['nova','rico']:
        for k in '123':
            for v in ['front','side','close']: still(f'{who}{k}_{v}','saltgrass',f'{who}{k}',v)
elif which=='expr':
    for who in ['nova','rico']:
        for e in ['smile','shock','smirk','angry']: still(f'{who}_x_{e}','saltgrass',f'{who}3','close',e)
elif which=='shade':
    for town,tag in [('saltgrass','day'),('pelican','dusk'),('vesper','neon')]:
        still(f'rico_shade_{tag}',town,'rico3','close'); still(f'rico_shade_{tag}_body',town,'rico3','front'); still(f'nova_shade_{tag}',town,'nova3','close')
