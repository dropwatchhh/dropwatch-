import sys, subprocess
from PIL import Image, ImageDraw
R='/tmp/claude-0/-home-user-dropwatch-/9150b13f-6f18-56d1-bb87-2b2e14ae4cec/scratchpad/ref/'
rnd=sys.argv[1]; out=f'/home/user/dropwatch-/video/out/look/COMPARE_round{rnd}.png'
pairs=[('1 street porch + picket fence (low angle)','d1/f_07.png','porch'),('2 shopfront, awning, lamp, roots','d1/f_11.png','shop'),('3 wide high street','d1/f_04.png','wide'),('4 hero in the street with background','d1/f_18.png','hero')]
W,H=360,640; img=Image.new('RGB',(W*2+6,(H+22)*4),(16,16,16)); d=ImageDraw.Draw(img)
for i,(lab,rf,k) in enumerate(pairs):
    y=i*(H+22); d.text((6,y+5),f'{lab}   |   left: reference 1, right: mine (round {rnd})',fill=(235,235,235))
    img.paste(Image.open(R+rf).convert('RGB').resize((W,H)),(0,y+20)); img.paste(Image.open(f'/home/user/dropwatch-/video/out/look/r{rnd}_{k}_g.png').convert('RGB').resize((W,H)),(W+6,y+20))
img.save(out); print(out,img.size)
