from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
from itertools import permutations,combinations
import math, json, os
HERE=Path(__file__).resolve().parent
os.chdir(HERE)
W,H=1280,720
BG='#F8F5ED'; INK='#142F3D'; MUTED='#557078'; TEAL='#147F78'; TEAL2='#D8F1E8'; ORANGE='#E37535'; PEACH='#FDE5D3'; BLUE='#4C79C9'; PALEBLUE='#DEEBFA'; PURPLE='#8A64AB'; PINK='#F2DDED'; WHITE='#FFFFFF'; BORDER='#D6DDD7'; RED='#C65151'; YELLOW='#F6CB67'; GOLD='#E4AD39'
FONT=str(HERE.parent/'public/fonts/DMSans_400Regular.ttf')
BOLD=str(HERE.parent/'public/fonts/DMSans_700Bold.ttf')
DISPLAY=str(HERE.parent/'public/fonts/Nunito_700Bold.ttf')
MONO=str(HERE/'fonts/DejaVuSansMono-Bold.ttf')
frames=Path('frames');frames.mkdir(exist_ok=True)
manifest=[]; starts={}; chapter=None; scount=0; elapsed=0
def font(s,b=False,display=False,mono=False):return ImageFont.truetype(MONO if mono else DISPLAY if display else BOLD if b else FONT,s)
def txt(d,xy,s,size=30,col=INK,b=False,anchor='la',display=False,mono=False):
    d.text(xy,str(s),font=font(size,b,display,mono),fill=col,anchor=anchor)
def wrap(d,s,sz,maxw,b=False):
    f=font(sz,b); lines=[]; line=''
    for word in s.split():
        next=(line+' '+word).strip()
        if d.textlength(next,font=f)>maxw and line:lines.append(line);line=word
        else:line=next
    if line:lines.append(line)
    return lines
def para(d,x,y,s,sz=27,maxw=650,col=INK,b=False,gap=8):
    for l in wrap(d,s,sz,maxw,b):txt(d,(x,y),l,sz,col,b);y+=sz+gap
    return y
def rr(d,coords,fill,outline=None,r=22,width=2):d.rounded_rectangle(coords,radius=r,fill=fill,outline=outline,width=width)
def pill(d,x,y,w,h,s,fill=TEAL2,col=TEAL,sz=22):
    rr(d,(x,y,x+w,y+h),fill,r=h//2);txt(d,(x+w/2,y+h/2),s,sz,col,True,'mm')
def base(n,title,sub=None,practice=False):
    im=Image.new('RGB',(W,H),BG);d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,68),fill=INK)
    txt(d,(42,35),'COUNTING CLUB',22,WHITE,True,'lm',display=True)
    for i in range(3):d.ellipse((251+i*14,31,259+i*14,39),fill=[YELLOW,ORANGE,TEAL2][i])
    txt(d,(1237,35),'PRACTICE LAB' if practice else ('LESSON  '+str(n).zfill(2)+' / 10' if n else 'START HERE'),19,WHITE,True,'rm')
    # chapter progress
    if n:
        for i in range(10):
            rr(d,(828+i*20,27,842+i*20,41),TEAL2 if i<n else '#42606C',r=4)
    txt(d,(45,102),title,44,INK,True,'la',display=True)
    if sub:txt(d,(48,168),sub,25,MUTED)
    return im,d
def footer(d,formula,note=None,col=TEAL):
    rr(d,(45,600,1235,674),INK,r=18)
    txt(d,(70,637),formula,37,WHITE,True,'lm',display=True)
    if note:txt(d,(1210,637),note,23,TEAL2,False,'rm')
def card(d,x,y,w,h,fill=WHITE,stroke=BORDER):rr(d,(x,y,x+w,y+h),fill,stroke,r=20)
def arrow(d,x,y,x2,y2,col=MUTED,width=4):
    d.line((x,y,x2,y2),fill=col,width=width)
    ang=math.atan2(y2-y,x2-x);p=[(x2,y2),(x2-13*math.cos(ang-.5),y2-13*math.sin(ang-.5)),(x2-13*math.cos(ang+.5),y2-13*math.sin(ang+.5))];d.polygon(p,fill=col)
def shirt(d,x,y,s,c):
    p=[(-19,-28),(-42,-13),(-30,8),(-19,3),(-19,34),(19,34),(19,3),(30,8),(42,-13),(19,-28),(10,-23),(-10,-23)]
    d.polygon([(x+a*s,y+b*s) for a,b in p],fill=c)
    d.arc((x-12*s,y-30*s,x+12*s,y-11*s),0,180,fill=WHITE,width=max(1,int(2*s)))
def pants(d,x,y,s,c):
    p=[(-23,-28),(23,-28),(28,33),(7,33),(0,-1),(-7,33),(-28,33)]
    d.polygon([(x+a*s,y+b*s) for a,b in p],fill=c);d.line((x-22*s,y-20*s,x+22*s,y-20*s),fill=WHITE,width=max(1,int(2*s)))
def tile(d,x,y,label,fill=None,w=86,h=88,small=False):
    palette={'A':TEAL,'B':ORANGE,'C':BLUE,'D':PURPLE,'E':RED,'M':TEAL,'O':ORANGE,'L':TEAL,'V':ORANGE}
    fill=fill or palette.get(label[0],BLUE)
    rr(d,(x,y,x+w,y+h),fill,r=13)
    txt(d,(x+w/2,y+h/2),label,38 if small else 48,WHITE,True,'mm',display=True)
def tile_row(d,x,y,labels,w=70,h=70,gap=10):
    for i,l in enumerate(labels):tile(d,x+i*(w+gap),y,l,w=w,h=h,small=True)
def person(d,x,y,letter,c,scale=1):
    r=22*scale
    d.ellipse((x-r,y-r-23*scale,x+r,y+r-23*scale),fill=c)
    rr(d,(x-28*scale,y-2*scale,x+28*scale,y+49*scale),c,r=int(15*scale))
    txt(d,(x,y+23*scale),letter,int(26*scale),WHITE,True,'mm')
def ice(d,x,y,flavor,s=1):
    colors={'V':'#F9D99B','S':'#EF8DAA','C':'#97603E'}
    d.polygon([(x-22*s,y+8*s),(x+22*s,y+8*s),(x,y+54*s)],fill='#D99A4F')
    d.ellipse((x-28*s,y-40*s,x+28*s,y+16*s),fill=colors[flavor],outline=INK,width=max(1,int(2*s)))
    txt(d,(x,y-10*s),flavor,int(22*s),INK,True,'mm')
def save(im,dur,key=None):
    global scount,elapsed
    if key is not None:starts[key]=elapsed
    scount+=1;p=frames/f'f{scount:04}.png';im.save(p,optimize=False)
    manifest.append((str(p.resolve()),dur));elapsed+=dur

def intro(stage):
    im,d=base(0,'The magic of counting','Permutations & combinations • from first steps to tricky puzzles')
    card(d,45,223,1190,343,WHITE)
    txt(d,(90,260),'What can you do with just 3 letter tiles?',32,INK,True)
    tile_row(d,100,337,'ABC',w=93,h=96,gap=16)
    arrow(d,455,385,570,385,TEAL)
    if stage==0:
        txt(d,(840,358),'How many ways?',53,TEAL,True,'mm',display=True)
    else:
        tile_row(d,628,305,'BAC',w=66,h=66)
        rr(d,(615,382,782,472),TEAL2,TEAL,r=17);tile_row(d,628,395,'AB',w=66,h=66)
        txt(d,(890,338),'Arrange them',28,INK,True,'lm')
        txt(d,(890,428),'Choose a group',28,INK,True,'lm')
        if stage==2:
            rr(d,(887,470,1178,530),TEAL2,r=14);txt(d,(1033,500),'Does order matter?',25,TEAL,True,'mm')
    footer(d,'Think like a math detective!','Pause whenever you need time.')
    return im
for i,t in enumerate([6,7,7]):save(intro(i),t,'welcome' if i==0 else None)

def outfits(stage):
    im,d=base(1,'Start with choices','2 shirts and 3 pairs of pants. How many outfits can you make?')
    card(d,45,226,280,338)
    txt(d,(185,256),'Your wardrobe',26,INK,True,'mm')
    for i,c in enumerate([RED,BLUE]):shirt(d,125+i*120,326,1.05,c)
    for i,c in enumerate([TEAL,PURPLE,'#606772']):pants(d,92+i*93,447,.83,c)
    txt(d,(185,510),'Pick 1 of each',23,MUTED,False,'mm')
    card(d,343,226,547,338)
    for i,c in enumerate([TEAL,PURPLE,'#606772']):pants(d,500+i*143,270,.58,c)
    for r,c in enumerate([RED,BLUE]):
        shirt(d,395,364+r*120,.61,c)
        for k,p in enumerate([TEAL,PURPLE,'#606772']):
            x=447+k*143;y=310+r*120
            active=stage>=1+r
            rr(d,(x,y,x+123,y+106),TEAL2 if active else '#F3F5F2',r=13)
            if active:
                shirt(d,x+36,y+53,.46,c);pants(d,x+87,y+53,.45,p)
            else:txt(d,(x+61,y+53),'?',31,MUTED,True,'mm')
    card(d,910,226,325,338,PEACH,None)
    txt(d,(932,252),'Count by steps',28,INK,True)
    txt(d,(932,311),'2 shirt choices',25)
    txt(d,(932,353),'× 3 pants choices',25)
    if stage>=2:
        d.line((932,400,1208,400),fill=ORANGE,width=3);txt(d,(1072,465),'6 outfits',46,INK,True,'mm',display=True)
    footer(d,'2 × 3 = 6' if stage>=2 else 'Choices in steps? Multiply.','The multiplication principle')
    return im
for i,t in enumerate([6,7,14,5]):save(outfits(min(i,2)),t,'count' if i==0 else None)

def perm(stage):
    im,d=base(2,'Arrange three tiles','A permutation is an arrangement where order matters.')
    card(d,45,226,520,340)
    txt(d,(75,254),'Fill the three positions',29,INK,True)
    for i,(lab,num) in enumerate(zip('ABC',[3,2,1])):
        x=82+i*150
        rr(d,(x,314,x+122,436),TEAL2 if i<stage else '#E7EBE8',r=17)
        if i<stage:tile(d,x+18,331,lab,w=86,h=86)
        else:txt(d,(x+61,375),'?',50,MUTED,True,'mm')
        txt(d,(x+61,466),str(num)+(' choice' if num==1 else ' choices'),23,TEAL if i<stage else MUTED,True,'mm')
    card(d,587,226,648,340)
    txt(d,(612,254),'List them without missing any',28,INK,True)
    ps=list(permutations('ABC'))
    for i,p in enumerate(ps):
        x=622+(i%2)*300;y=310+(i//2)*76
        if stage>=3 or i<stage*2:tile_row(d,x,y,p,w=63,h=60,gap=7)
        else:rr(d,(x,y,x+203,y+60),'#E8ECE8',r=12)
    footer(d,'3 × 2 × 1 = 6' if stage>=3 else 'Choose the next available tile.', 'ABC and BAC are different.')
    return im
for i,t in enumerate([6,6,6,14]):save(perm(i),t,'perm' if i==0 else None)

def factorial(stage):
    im,d=base(3,'Meet factorials','Four different friends stand in a line. How many arrangements?')
    card(d,45,225,1190,337)
    for i,(l,c,n) in enumerate(zip('ABCD',[TEAL,ORANGE,BLUE,PURPLE],[4,3,2,1])):
        x=96+i*292
        rr(d,(x,270,x+220,446),TEAL2 if stage>=i+1 else '#EDF0EA',r=20)
        if stage>=i+1:person(d,x+110,344,l,c,1.3)
        else:txt(d,(x+110,358),'?',64,MUTED,True,'mm')
        txt(d,(x+110,478),str(n)+(' choice' if n==1 else ' choices'),28,INK if stage>=i+1 else MUTED,True,'mm')
        if i<3:txt(d,(x+250,355),'×',40,TEAL,True,'mm')
    footer(d,'4! = 4 × 3 × 2 × 1 = 24' if stage>=4 else 'Fill one spot at a time.','Read 4! as “four factorial.”')
    return im
for i,t in enumerate([4,4,4,4,13]):save(factorial(i),t,'fact' if i==0 else None)

def partial(stage):
    im,d=base(4,'Arrange only some of the items','Five runners. Who wins gold and silver?')
    card(d,45,226,540,340)
    txt(d,(70,252),'5 possible winners',28,INK,True)
    for i,(l,c) in enumerate(zip('ABCDE',[TEAL,ORANGE,BLUE,PURPLE,RED])):
        person(d,113+i*102,354,l,c,.96)
        if stage>=1 and i==0:rr(d,(73,439,153,477),PEACH,r=12);txt(d,(113,458),'used',22,RED,True,'mm')
    txt(d,(315,513),'No runner can win both medals.',23,MUTED,False,'mm')
    card(d,608,226,627,340)
    for i,(l,c,num,name) in enumerate(zip('AB',[TEAL,ORANGE],[5,4],['GOLD','SILVER'])):
        x=654+i*283
        rr(d,(x,278,x+246,463),('#FFF1C9' if i==0 else PALEBLUE),r=19)
        d.ellipse((x+21,297,x+91,367),fill=GOLD if i==0 else '#ADBCC9')
        txt(d,(x+56,331),str(i+1),33,INK,True,'mm')
        if stage>=i+1:person(d,x+167,356,l,c,.95)
        else:txt(d,(x+163,356),'?',56,MUTED,True,'mm')
        txt(d,(x+123,433),name,24,INK,True,'mm')
        txt(d,(x+123,501),str(num)+(' choice' if num==1 else ' choices'),26,TEAL,True,'mm')
    footer(d,'5 × 4 = 20' if stage>=2 else 'We need only TWO positions.','Gold A / Silver B ≠ Gold B / Silver A')
    return im
for i,t in enumerate([7,8,16]):save(partial(i),t,'partial' if i==0 else None)

def combo(stage):
    im,d=base(5,'Choose, don’t arrange','Pick 2 different flavors. Does the order of your choices matter?')
    card(d,45,228,348,338)
    txt(d,(219,255),'3 flavors',29,INK,True,'mm')
    for i,(f,label) in enumerate(zip('VSC',['Vanilla','Strawberry','Chocolate'])):
        x=100+i*116
        ice(d,x,365,f,.96)
        txt(d,(x,444),label,17,INK,True,'mm')
    txt(d,(219,509),'Choose any two.',24,MUTED,False,'mm')
    card(d,416,228,819,338)
    txt(d,(445,253),'Same pair, even when reversed',29,INK,True)
    for i,(p,q) in enumerate([('VS','SV'),('VC','CV'),('SC','CS')]):
        x=443+i*256
        rr(d,(x,312,x+242,515),TEAL2 if stage>=i+1 else '#F0F2EE',r=18)
        ice(d,x+45,358,p[0],.64);ice(d,x+91,358,p[1],.64)
        txt(d,(x+133,358),'=',26,TEAL,True,'mm')
        ice(d,x+169,358,q[0],.64);ice(d,x+211,358,q[1],.64)
        txt(d,(x+121,454),p+' = '+q,25,TEAL if stage>=i+1 else MUTED,True,'mm')
        if stage>=i+1:pill(d,x+61,480,120,27,'1 pair',WHITE,TEAL,18)
    footer(d,'6 ordered pairs ÷ 2 = 3 combinations' if stage>=3 else 'A combination is a selection.','Order does not matter.')
    return im
for i,t in enumerate([7,6,6,13]):save(combo(i),t,'combo' if i==0 else None)

def divide(stage):
    im,d=base(6,'Remove the duplicate teams','Choose 2 friends out of 5. Each team is counted once.')
    card(d,45,225,555,340)
    txt(d,(70,250),'5 × 4 = 20 ordered picks',29,INK,True)
    for i,(p,q) in enumerate([('AB','BA'),('AC','CA')]):
        y=307+i*110
        tile_row(d,76,y,p,w=59,h=58,gap=6);txt(d,(235,y+29),'=',28,TEAL,True,'mm');tile_row(d,271,y,q,w=59,h=58,gap=6)
        if stage>=1:txt(d,(472,y+29),'1 team',22,TEAL,True,'mm')
    txt(d,(70,516),'Every pair is counted 2! = 2 times.',24,MUTED)
    txt(d,(70,545),'A = Mia, B = Leo',16,MUTED)
    card(d,623,225,612,340)
    txt(d,(648,250),'Unique teams',29,INK,True)
    pairs=list(combinations('ABCDE',2))
    for i,p in enumerate(pairs):
        x=648+(i%5)*113;y=322+(i//5)*107
        rr(d,(x,y,x+100,y+91),TEAL2 if stage>=2 else '#EDF0EA',r=12)
        if stage>=2:tile_row(d,x+7,y+23,p,w=40,h=44,gap=5)
        else:txt(d,(x+50,y+45),'?',28,MUTED,True,'mm')
    footer(d,'5 × 4 ÷ 2! = 10' if stage>=2 else 'Count ordered picks, then divide.','Order inside a team doesn’t matter.')
    return im
for i,t in enumerate([7,8,14]):save(divide(i),t,'divide' if i==0 else None)

def combo3(stage):
    im,d=base(6,'What if we choose three?','Choose 3 friends from 5. First count ordered picks, then remove duplicates.')
    card(d,45,225,1190,340)
    txt(d,(78,252),'Step 1: Count ordered picks',28,INK,True)
    txt(d,(78,312),'5 × 4 × 3 = 60',39,TEAL,True,display=True)
    txt(d,(78,386),'Step 2: Each team can be ordered',27,INK,True)
    txt(d,(78,431),'3! = 6 ways',39,TEAL,True,display=True)
    d.line((567,260,567,524),fill=BORDER,width=3)
    txt(d,(606,250),'Same team: A, B, C',28,INK,True)
    for i,p in enumerate(permutations('ABC')):
        x=610+(i%2)*290;y=299+(i//2)*74;tile_row(d,x,y,p,w=58,h=58,gap=7)
    footer(d,'60 ÷ 6 = 10 combinations','5 choose 3')
    return im
save(combo3(0),18,'choose3')
def formula():
    im,d=base(6,'Two shortcuts for later','You can always draw the choices first. Formulas are just shortcuts.')
    for x,fill,head,form,ex in [(45,PALEBLUE,'Permutations: arrange r of n','nPr = n! / (n − r)!','5P2 = 5 × 4 = 20'),(650,TEAL2,'Combinations: choose r of n','nCr = n! / [r! × (n − r)!]','5C2 = 20 ÷ 2! = 10')]:
        card(d,x,230,585,290,fill,None)
        txt(d,(x+26,264),head,27,INK,True)
        txt(d,(x+292,365),form,35,INK,True,'mm',display=True)
        txt(d,(x+292,455),ex,28,TEAL,True,'mm')
    footer(d,'n = total items   •   r = items picked','0! = 1 by definition')
    return im
save(formula(),17,'formula')

def repeat(stage):
    im,d=base(7,'Can you use an item again?','A 3-digit code uses only 1, 2 and 3. The rules make a difference.')
    for j,(x,title,colors,nums,example,answer) in enumerate([(45,'Repeats allowed',TEAL2,[3,3,3],'112','27 codes'),(650,'No repeats',PALEBLUE,[3,2,1],'123','6 codes')]):
        card(d,x,225,585,340,colors,None)
        txt(d,(x+28,252),title,29,INK,True)
        for i,n in enumerate(nums):
            bx=x+32+i*180
            rr(d,(bx,321,bx+145,421),WHITE,r=15)
            if stage>=j+1:txt(d,(bx+72,371),example[i],51,INK,True,'mm',display=True)
            else:txt(d,(bx+72,371),'?',45,MUTED,True,'mm')
            txt(d,(bx+72,453),str(n)+(' choice' if n==1 else ' choices'),22,INK,True,'mm')
        if stage>=j+1:txt(d,(x+292,523),answer,33,TEAL,True,'mm',display=True)
    footer(d,'3 × 3 × 3 = 27     |     3 × 2 × 1 = 6' if stage>=2 else 'Read the rule: repeat or no repeat?')
    return im
for i,t in enumerate([7,10,15]):save(repeat(i),t,'repeat' if i==0 else None)

def identical(stage):
    im,d=base(8,'What if two items look identical?','Arrange the letters in MOM. Swapping the M tiles changes nothing.')
    card(d,45,225,1190,340)
    txt(d,(76,251),'Pretend the two M tiles are different.',26,INK,True)
    groups=[(('M₁','M₂','O'),('M₂','M₁','O'),'MMO'),(('M₁','O','M₂'),('M₂','O','M₁'),'MOM'),(('O','M₁','M₂'),('O','M₂','M₁'),'OMM')]
    for i,(p,q,r) in enumerate(groups):
        x=75+i*387;rr(d,(x,303,x+362,535),TEAL2 if stage>=2 else '#F0F1EA',r=18)
        tile_row(d,x+18,320,p,w=76,h=58,gap=7)
        tile_row(d,x+18,391,q,w=76,h=58,gap=7)
        if stage>=2:txt(d,(x+181,505),'Both become '+r,25,TEAL,True,'mm')
    footer(d,'3! ÷ 2! = 6 ÷ 2 = 3' if stage>=2 else 'We counted each arrangement twice.','3 unique arrangements')
    return im
for i,t in enumerate([7,8,17]):save(identical(i),t,'identical' if i==0 else None)
def together(stage):
    im,d=base(9,'Keep two items together','Four friends A, B, C, D line up. A and B must stand next to each other.')
    card(d,45,226,1190,338)
    if stage==0:
        txt(d,(75,250),'First, group A and B as a block.',28,INK,True)
    else:txt(d,(75,250),'Arrange 3 objects. Then arrange the people inside the block.',28,INK,True)
    rr(d,(132,318,446,453),PEACH,ORANGE,r=20,width=4);tile_row(d,161,340,'AB',w=113,h=90,gap=14)
    txt(d,(289,495),'1 block',25,ORANGE,True,'mm')
    tile(d,553,340,'C',w=114,h=90);txt(d,(610,495),'1 object',25,INK,True,'mm')
    tile(d,774,340,'D',w=114,h=90);txt(d,(831,495),'1 object',25,INK,True,'mm')
    if stage>=2:
        rr(d,(946,310,1208,532),TEAL2,r=15)
        txt(d,(1077,335),'Inside the block:',22,INK,True,'mm')
        tile_row(d,1003,365,'AB',w=67,h=60,gap=9);tile_row(d,1003,446,'BA',w=67,h=60,gap=9)
    footer(d,'3! × 2! = 6 × 2 = 12' if stage>=2 else 'Treat A and B as ONE object.','Block method')
    return im
for i,t in enumerate([7,9,17]):save(together(i),t,'together' if i==0 else None)
def apart():
    im,d=base(9,'What if they must NOT be together?','Use what you already counted: all possible lineups minus the ones with A and B together.')
    card(d,45,225,1190,340)
    for x,c,lab,num,sub in [(74,PALEBLUE,'All 4 friends','24','4!'),(478,PEACH,'A & B together','12','3! × 2!'),(882,TEAL2,'A & B apart','12','24 − 12')]:
        rr(d,(x,284,x+326,511),c,r=24)
        txt(d,(x+163,321),lab,25,INK,True,'mm')
        txt(d,(x+163,404),num,71,INK,True,'mm',display=True)
        txt(d,(x+163,473),sub,28,TEAL,True,'mm')
    txt(d,(437,399),'−',56,INK,True,'mm')
    txt(d,(841,399),'=',56,INK,True,'mm')
    footer(d,'24 − 12 = 12 lineups','Count all, then subtract.')
    return im
save(apart(),18,'not_together')
def recap(stage):
    im,d=base(10,'Your counting detective toolkit','Ask these questions every time.')
    rows=[('Does switching the order change the result?','YES → permutation   |   NO → combination'),('Can you reuse an item?','YES → choices stay the same; NO → choices shrink'),('Are some objects identical?','Divide by factorials of repeated counts.'),('Must certain objects stay together?','Treat the group as a block; then arrange within it.')]
    for i,(a,b) in enumerate(rows):
        y=222+i*92
        card(d,45,y,1190,80,WHITE if stage>=i else '#F1F2EC',BORDER)
        if stage>=i:
            pill(d,63,y+19,44,44,str(i+1),TEAL,WHITE,25)
            txt(d,(125,y+19),a,24,INK,True)
            txt(d,(125,y+48),b,23,TEAL)
    footer(d,'Draw it. Count it. Check the rule.','Ready for practice?')
    return im
for i,t in enumerate([5,5,5,9]):save(recap(i),t,'recap' if i==0 else None)
def practice_intro():
    im,d=base(0,'Practice challenge','10 problems • from beginner to contest-style')
    card(d,45,230,1190,327,WHITE)
    for i,(x,c,label,s) in enumerate([(84,TEAL2,'WARM-UP','1–3'),(475,PALEBLUE,'LEVEL UP','4–7'),(866,PEACH,'CHALLENGE','8–10')]):
        rr(d,(x,285,x+330,486),c,r=24)
        txt(d,(x+165,329),label,25,INK,True,'mm')
        txt(d,(x+165,415),s,61,INK,True,'mm',display=True)
    footer(d,'Try first. Then watch the solution.','Pause the video for more time.')
    return im
save(practice_intro(),17,'practice')
questions=[
('Warm-up','3 shirts and 4 pairs of pants. How many outfits can you make?','3 × 4 = 12','Multiply the choices. Each shirt goes with all 4 pairs of pants.','12 outfits','outfits'),
('Warm-up','How many ways can you arrange 4 different books on a shelf?','4 × 3 × 2 × 1 = 24','Order matters. Fill the four positions with 4, then 3, then 2, then 1 choice.','24 arrangements','books'),
('Warm-up','Six runners race. How many ways can gold, silver and bronze be awarded?','6 × 5 × 4 = 120','Order matters. After each award, one less runner is available.','120 medal orders','medals'),
('Level up','A pizza shop offers 5 toppings. How many ways can you choose 2 different toppings?','(5 × 4) ÷ 2! = 10','Order does not matter. Divide by 2 because each pair is counted twice.','10 topping pairs','pairs'),
('Level up','There are 6 students. How many different 3-person teams can you choose?','(6 × 5 × 4) ÷ 3! = 20','There are 120 ordered picks, but each team has 6 orders. Divide by 6.','20 teams','teams'),
('Level up','Make a 2-digit code using 0, 1, 2, 3. Repeating digits is allowed. How many codes?','4 × 4 = 16','Every position still has 4 choices. A code can begin with zero.','16 codes','code2'),
('Level up','Make a 3-digit code using 0, 1, 2, 3. No repeats. How many codes?','4 × 3 × 2 = 24','The number of choices shrinks each time. A code may start with zero.','24 codes','code3'),
('Challenge','How many unique arrangements can you make with the letters in LEVEL?','5! ÷ (2! × 2!) = 30','There are 5 letters. L repeats twice and E repeats twice. Divide by both 2! factors.','30 arrangements','level'),
('Challenge','Five friends line up. A and B must stand together. How many arrangements?','4! × 2! = 48','Treat AB as one block. Arrange the block and 3 other friends. AB can also become BA.','48 arrangements','block'),
('Challenge','Five friends line up. A and B must NOT stand together. How many arrangements?','5! − 48 = 120 − 48 = 72','Count every lineup, then subtract the 48 lineups where A and B are together.','72 arrangements','notblock'),
]
def qvisual(d,kind,x=74,y=380):
    if kind=='outfits':
        for i,c in enumerate([TEAL,ORANGE,BLUE]):shirt(d,x+75+i*102,y+50,0.94,c)
        txt(d,(x+365,y+50),'×',41,TEAL,True,'mm')
        for i,c in enumerate([TEAL,PURPLE,'#606772',ORANGE]):pants(d,x+435+i*92,y+50,.84,c)
    elif kind=='books':
        for i,c in enumerate([TEAL,ORANGE,BLUE,PURPLE]):
            bx=x+60+i*112;rr(d,(bx,y,bx+82,y+105),c,r=8)
            txt(d,(bx+41,y+52),'ABCD'[i],35,WHITE,True,'mm');d.line((bx+12,y+11,bx+12,y+95),fill=WHITE,width=3)
        d.line((x+30,y+113,x+530,y+113),fill=INK,width=8)
    elif kind=='medals':
        for i,(s,c) in enumerate([('G','#E5B33E'),('S','#B5C1CA'),('B','#B97844')]):
            cx=x+100+i*180;d.polygon([(cx-25,y),(cx+25,y),(cx+8,y+63),(cx-8,y+63)],fill=BLUE);d.ellipse((cx-44,y+39,cx+44,y+127),fill=c);txt(d,(cx,y+83),s,36,INK,True,'mm')
        txt(d,(x+600,y+65),'6 runners',28,INK,True,'mm')
    elif kind in ['pairs','teams']:
        for i,c in enumerate([TEAL,ORANGE,BLUE,PURPLE,RED,GOLD][:5 if kind=='pairs' else 6]):
            if kind=='teams':person(d,x+60+i*100,y+47,'ABCDEF'[i],c,.9)
            else:
                d.ellipse((x+40+i*115,y+11,x+118+i*115,y+89),fill=c)
                txt(d,(x+79+i*115,y+50),'ABCDE'[i],33,WHITE,True,'mm')
        txt(d,(x+300,y+132),'Choose '+('2 different toppings' if kind=='pairs' else '3 students'),24,MUTED,True,'mm')
    elif kind.startswith('code'):
        for i in range(int(kind[-1])):
            rr(d,(x+30+i*145,y,x+151+i*145,y+104),WHITE,BORDER,r=14)
            txt(d,(x+90+i*145,y+52),'?',45,INK,True,'mm')
        txt(d,(x+665,y+48),'0   1   2   3',34,TEAL,True,'mm',mono=True)
    elif kind=='level':
        tile_row(d,x+40,y,'LEVEL',w=86,h=93,gap=15)
    else:
        for i,l in enumerate('ACBDE' if kind=='notblock' else 'ABCDE'):
            c={'A':TEAL,'B':ORANGE,'C':BLUE,'D':PURPLE,'E':RED}[l];person(d,x+70+i*112,y+48,l,c,1.02)
        if kind=='block':rr(d,(x+23,y-12,x+228,y+116),None,ORANGE,r=18,width=5)
def question(i,remaining,answer=False):
    level,q,formula,why,result,kind=questions[i]
    im,d=base(0,'Question '+str(i+1)+' of 10',level.upper()+'    •    '+('WORKED SOLUTION' if answer else 'TRY IT YOURSELF'),True)
    card(d,45,225,1190,340,WHITE)
    if not answer:
        lines=wrap(d,q,39,930,True)
        for j,l in enumerate(lines):txt(d,(78,253+j*48),l,39,INK,True,display=True)
        qvisual(d,kind,78,380)
        # countdown
        d.ellipse((1050,369,1193,512),outline=BORDER,width=11)
        d.arc((1050,369,1193,512),-90,-90+360*remaining/20,fill=TEAL,width=11)
        txt(d,(1122,433),str(remaining),42,TEAL,True,'mm',mono=True);txt(d,(1122,472),'SEC',18,MUTED,True,'mm')
        footer(d,'Work it out before the answer appears.','Pause for extra time.')
    else:
        pill(d,78,246,200,48,'ANSWER',TEAL,WHITE,22)
        txt(d,(78,328),result,48,TEAL,True,display=True)
        txt(d,(78,399),formula,39,INK,True,display=True)
        para(d,78,474,why,26,1110,MUTED,gap=5)
        footer(d,'Check your reasoning, not just the answer.','Nice work!')
    return im
for i in range(len(questions)):
    for remaining in range(20,0,-1):save(question(i,remaining),1)
    save(question(i,0,True),18,'answer'+str(i+1))

def end():
    im,d=base(0,'You’re a counting detective!','You’ve learned how to count possibilities, from outfits to contest puzzles.')
    card(d,45,225,1190,338,WHITE)
    txt(d,(640,290),'Remember the big question:',29,MUTED,False,'mm')
    txt(d,(640,365),'DOES ORDER MATTER?',57,INK,True,'mm',display=True)
    pill(d,167,443,440,62,'YES  →  Permutation',PALEBLUE,BLUE,29)
    pill(d,673,443,440,62,'NO  →  Combination',TEAL2,TEAL,29)
    footer(d,'Think it through. Draw it. Count it.','Keep practicing!')
    return im
save(end(),12,'finish')
# timeline output for ffmpeg concat and narration offset
with open('timeline.ffconcat','w') as f:
    f.write('ffconcat version 1.0\n')
    for p,dur in manifest:f.write("file '"+p+"'\nduration "+str(dur)+"\n")
    f.write("file '"+manifest[-1][0]+"'\n")
Path('timeline.json').write_text(json.dumps({'starts':starts,'duration':elapsed,'scenes':manifest},indent=2))
print('Total seconds',elapsed,'frames',scount,'starts',starts)
