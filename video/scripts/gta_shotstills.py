import json, subprocess, sys, os, math
O='/home/user/dropwatch-/video/out/gta/shots'; os.makedirs(O, exist_ok=True)
GR='split[a][b];[b]eq=brightness=-0.38:contrast=2.2,gblur=sigma=13[bl];[a][bl]blend=all_mode=screen:all_opacity=0.28,eq=contrast=1.06:saturation=0.9:gamma=1.1'
def A(o,x,z,e='neutral',r=0.0,a=None,s=1.0,y=0):
    d=dict(o=o,x=x,z=z,e=e,r=r,s=s,talk=False,look=0,y=y)
    if a: d['a']=a
    return d
def P(k,x,z,y=0,r=0.0,s=1.0,**a): return dict(k=k,x=x,z=z,y=y,r=r,s=s,a=a)
def shot(town,name,focus,d,h,ang,fov,actors=(),props=(),crowd=None,setn='street'):
    sh=dict(**{'from':0,'to':30},room=None,lamps=False,roll=0.0,set=setn,focus=focus,cam='close',dist=d,h=h,fov=fov,ang=ang,actors=list(actors),props=list(props))
    f=f'{O}/p_{name}.json'; json.dump(dict(durationInFrames=30,words=[],shots=[sh],sets=['street'],town=town,crowd=crowd),open(f,'w'))
    o=f'{O}/{name}.png'
    r=subprocess.run(['npx','remotion','still','src/index.ts','Story3D',o,'--frame=14','--scale=0.5','--gl=swangle','--timeout=500000',f'--props={f}'],capture_output=True,text=True,cwd='/home/user/dropwatch-/video/remotion')
    print(name,'ok' if 'Rendered 1/1' in r.stdout+r.stderr else (r.stderr+r.stdout)[-300:],flush=True)
    subprocess.run(['ffmpeg','-v','error','-y','-i',o,'-vf',GR,o.replace('.png','_g.png')])
curve=[(-38+i*9.5, -262-14*math.sin(i/8*math.pi)) for i in range(9)]
S={}
S['s1_hatches_wide']=lambda: shot('saltgrass','s1_hatches_wide',[0,3,-262],45,70,0.9,60,[A('nova1',0,-236,'shock',0.0)],[P('hatch',x,z,0,0,1.6,n=i+1,open=1.0 if i%3==0 else 0.2,wing=False) for i,(x,z) in enumerate(curve)]+[P('boat',-58,-240,0,0.4,1,rz=1.35,c='#4a8ad8'),P('boat',60,-282,0,-0.8,1,rz=-1.35,c='#ffd23a')])
S['s2_margarita']=lambda: shot('saltgrass','s2_margarita',[20,4,-240],26,17,1.0,60,[A('rico1',9,-236,'worry',-0.6)],[P('boat',22,-240,0,0.2,1.2,name='MARGARITA',rz=1.3,c='#e8604a')])
S['s3_picnic']=lambda: shot('saltgrass','s3_picnic',[0,4,-248],46,22,0.35,66,[A('arlo',-8,-244,'smile',0.6),A('priya',6,-250,'smile',-0.6),A('kid',2,-240,'smile',3.1)],[P('picnic',-9,-246,0,0.3,1,c='#d84a4a'),P('picnic',7,-252,0,-0.4,1,c='#4a8ad8'),P('picnic',-2,-262,0,0.1,1,c='#ffd23a'),P('hatch',-26,-270,0,0,1,n=4,open=0.2),P('hatch',30,-266,0,0,1,n=7,open=0.2)])
S['s4_tenth_hatch']=lambda: shot('saltgrass','s4_tenth_hatch',[0,3,-266],24,18,-0.5,55,[A('nova1',-7,-258,'shock',0.0),A('rico1',7,-258,'fear',0.0)],[P('hatch',0,-268,0,0,1.6,n='',open=0.7),P('hatch',-20,-274,0,0,1.2,n=9,open=0.2,wing=False),P('hatch',20,-274,0,0,1.2,n=8,open=0.2,wing=False)])
S['v1_shampoo']=lambda: shot('vesper','v1_shampoo',[-8,8,-100],28,3,0.5,62,[A('nova2',-8,-98,'worry',0.5),A('rico2',-1,-98,'smirk',-0.5)],[P('neon',-16,-103,9,math.pi/2,1.5,text='NOVA',color='#ff2ad0',w=11)])
S['v2_rico_sign']=lambda: shot('vesper','v2_rico_sign',[0,5,-96],17,2,0.0,55,[A('rico2',0,-100,'shock',0.0)],[P('neon',0,-118,14,0,1.1,text='RICO',color='#18e8ff',w=11),P('neon',-18,-118,12,0,0.8,text='NOVA',color='#ff2ad0',w=11)])
S['v3_scissors']=lambda: shot('vesper','v3_scissors',[0,6,-100],13,1,0.0,52,[A('voss',-3.5,-100,'fear',0.0,y=1.0)],[P('scissors',1.5,-100,3,0,1.3,snap=0.7),P('box',1.5,-100,2.8,0,1,bs=[0.9,0.9,0.9],c='#8a8e94'),P('box',1.5,-100,0.5,0,1,bs=[1.1,5,1.1],c='#8a8e94'),P('bills',-5.8,-99,4.2,0.3,1.2)])
S['g1_digits']=lambda: shot('bayou','g1_digits',[0,18,-122],48,0,0.0,62,[A('nova3',-5,-104,'shock',0.0),A('rico3',5,-104,'worry',0.0)],[P('digits',0,-124,28,0,2.6,text='41 72 88')])
S['g2_log_blink']=lambda: shot('bayou','g2_log_blink',[0,3,-8],12,5,0.7,55,[A('nova3',-5,-4,'worry',0.5)],[P('log',0,-10,0,0.2,1.0,blink=0.6)])
S['g3_log_on_boat']=lambda: shot('bayou','g3_log_on_boat',[0,4,-60],30,9,-0.6,60,[A('pike',0,-60,'shock',0.0,s=1.0,y=2.9)],[P('box',0,-60,0.1,0,1,bs=[70,0.4,70],c='#28483a'),P('boat',0,-60,0,0.6,1.0,c='#8a6a3a'),P('log',0,-60,2.2,0.2,0.7,water=False)])
S['p1_pigeon']=lambda: shot('pelican','p1_pigeon',[0,6,-10],10,0.5,0.0,52,[A('mayor',0,-10,'smile',0.0)],[P('pigeon',0,-10,6.9,0.0,1.0,flap=0.3)])
S['p2_bridge_wide']=lambda: shot('pelican','p2_bridge_wide',[-210,12,-100],72,24,0.5,60,[A('nova1',-250,-100,'fear',1.57,a='run',y=5)],[P('bridge',-210,-100,4,0,1.0,tight=0)])
S['p3_bridge_bolt']=lambda: shot('pelican','p3_bridge_bolt',[-252,9,-100],22,6,0.4,55,[A('nova1',-247,-100,'neutral',1.57,a='reach',y=4)],[P('bridge',-210,-100,4,0,1.0,tight=1)])
names=sys.argv[1:] or list(S)
for n in names: S[n]()
