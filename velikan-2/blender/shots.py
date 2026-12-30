import sys; sys.path.insert(0,sys.argv[1]+'/src')
import lib; from lib import *
lib.SG=sys.argv[1]
out=sys.argv[1]+'/frames/'; which=sys.argv[2]; W2=int(sys.argv[3]); H2=W2*16//9; spp=int(sys.argv[4])
ROOF=[(.5,.055,.03),(.06,.14,.32),(.55,.1,.04)]; WALL=[(.85,.76,.58),(.85,.62,.28),(.35,.58,.48),(.8,.8,.75)]
def ground(c,c2=None,kind=None,z=0,scale=.35,bump=.35): bpy.ops.mesh.primitive_plane_add(size=1400,location=(0,0,z)); fin(bpy.context.object,mat(c,.8,bump,scale,kind,c2))
def hills(c=(.09,.2,.05),y=230):
    for i in range(14): a=-1.5+i*.23; ball((math.sin(a)*y,math.cos(a)*y,-14),(R.uniform(45,70),45,R.uniform(32,52)),mat(c,.95,1,.06))
def ring(r0=62,n=17,gap=0):
    for i in range(n):
        a=-1.55+i*3.1/(n-1)
        if abs(a)<gap: continue
        house((math.sin(a)*r0,math.cos(a)*r0*.9-6,0),-a,WALL[i%4],ROOF[i%3],w=9)
def square(): ground((.36,.3,.25),(.06,.05,.045),'cobble',scale=1.0,bump=.9)
KID=dict(hair=(.85,.17,.03),shoe=(.22,.025,.02),shirt=(.02,.24,.62),extra='scarf'); GR=dict(shoe=(.3,.12,.05),shirt=(.2,.06,.42),pants=(.13,.07,.24),hair=(.82,.82,.86),style='bun',extra='apron'); DED=dict(belly=True,shoe=(.3,.12,.05),shirt=(.03,.13,.6),pants=(.06,.08,.15),hair=(.7,.7,.7),style='straw',extra='beard')
CR=[(.75,.2,.03),(.05,.35,.15),(.3,.08,.45),(.75,.5,.05),(.1,.3,.6)]; HR=[(.1,.04,.02),(.75,.5,.1),(.3,.12,.04)]
def folk(i,x,y,rz=0,a=2.7,f='happy',z=0): return person((x,y,z),rz,shirt=CR[i%5],hair=HR[i%3],style=['hat','messy','straw'][i%3],belly=i%4==1,vest=i%4==2,skin=[SK,(.4,.2,.11),SK,(.62,.38,.24)][i%4],hatc=[None,None,None,(.1,.2,.6)][i%4],arms=(a+R.uniform(-.3,.2),a),face=f,cheap=True)
def steam():
    if 'st' in M: return M['st']
    m=bpy.data.materials.new('st'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); t=m.node_tree
    b.inputs['Base Color'].default_value=(1,1,1,1); b.inputs['Roughness'].default_value=1; lw=t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.5; mt=t.nodes.new('ShaderNodeMapRange'); mt.interpolation_type='SMOOTHERSTEP'; mt.inputs['From Max'].default_value=.8; mt.inputs['To Min'].default_value=.09; mt.inputs['To Max'].default_value=0; t.links.new(lw.outputs[1],mt.inputs['Value']); t.links.new(mt.outputs[0],b.inputs['Alpha']); M['st']=m; return m
def well(loc):
    wd=mat((.28,.12,.05),.8,.6,2.2,'wood'); e=empty(loc); sc=[mat(c,.9,.7,3) for c in((.36,.33,.29),(.27,.25,.23),(.44,.4,.35))]
    cyl((0,0,1.3),2.12,2.6,mat((.05,.045,.04)),e)
    for r in range(5):
        for i in range(14): a=(i+r%2*.5)/14*math.tau; box((math.sin(a)*2.2,math.cos(a)*2.2,.3+r*.52),(.93,.5,.47),sc[(i*5+r*3)%3],e,rot=(0,0,-a),bev=.12)
    for i in range(16): a=i/16*math.tau; box((math.sin(a)*2.25,math.cos(a)*2.25,2.78),(.84,.85,.34),sc[(i*7)%3],e,rot=(0,0,-a),bev=.1)
    cyl((0,0,2.72),1.85,.1,mat((.12,.5,.7),.08,.5,3),e)
    for s in(-1,1): box((s*2.35,0,4.7),(.42,.42,6.2),wd,e); box((s*1.95,0,7),(.25,.25,1.6),wd,e,rot=(0,s*.8,0))
    cyl((0,0,6.4),.22,4.9,wd,e,rot=(0,math.pi/2,0)); cyl((.6,0,4.9),.05,2.9,mat((.7,.55,.3)),e,seg=8)
    for s in(-1,1):
        for r in range(5):
            for i in range(9): box((-3+i*.75,s*(.18+r*.42),8.75-r*.38),(.7,.58,.16),mat([(.55,.07,.035),(.68,.13,.05),(.45,.05,.03)][(i*3+r*5+s)%3],.7,.6,4),e,rot=(-s*.75,0,R.uniform(-.03,.03)),bev=.06)
    box((0,0,9.0),(6.9,.4,.3),wd,e)
    for i in range(44): z=R.uniform(3,8); ball((R.uniform(-1.1,1.1)*(1+z*.05),R.uniform(-1.6,.2),z),(R.uniform(.5,.95),R.uniform(.5,.9),R.uniform(.7,1.4)),steam(),e,seg=20)
if which=='hook':
    reset((.15,.27,.72),(1,.52,.36),.75,4,(.95,0,-.75),(1,.74,.52),haze=(.95,.55,.45),D=560); square(); mountains(330,False); hills((.12,.16,.06)); ring(gap=.34)
    giant((0,66,0),0,1.15,armR=(-9,-28,12),handR=(0,0,.1),look=(0,.34),curl=.3)
    person((-2.2,-9,0),.5,arms=(2.6,2.6),face='fear',**KID)
    for i,(x,y) in enumerate(((8.4,6),(14,2),(-13,7),(-18,9),(17,12),(12,22),(-10,26))): folk(i,x,y,R.uniform(1.2,2)*(1 if x>0 else -1),f='fear')
    st=mat((.42,.4,.37),.85,.8,2.5); box((7.2,-3,1.6),(4.4,4,3.2),st,bev=.15); box((7.2,-3,3.3),(4.9,4.5,.4),st); sign('meru',(7.2,-5.35,1.65),3.5)
    person((7.2,-3,3.5),-.3,shirt=(.42,.4,.37),pants=(.38,.36,.34),skin=(.45,.43,.4),hair=(.38,.36,.33),trim=(.42,.4,.37),shoe=(.38,.36,.34),style='tall',belly=True,arms=(.3,2.4),face='fear',cheap=True,sc=.95)
    lamp(-12.5,-1); lamp(13,14)
    cam((1.5,-31,3.6),(-.6,10,18.6),25)
elif which=='well':
    reset((.1,.32,.85),(.7,.85,1),.8,4.4,(.8,.2,.6),D=520); square(); mountains(330); hills(); ring(34,11)
    well((-1.6,0,0)); person((2.9,-1.6,0),.55,arms=(1.5,1.9),**GR)
    for x,z in((-2.4,4.2),(-1.2,5.1),(-.5,3.9)): ball((x,-2.9,z),(.38,.38,.5),mat((.97,.94,.88),.35,.05),rot=(.3,.4*x,0))
    cyl((5.4,-3.2,.45),.75,.9,mat((.55,.33,.12),.9,.9,5,'knit'),r2=1); [ball((5.4+math.sin(i*1.3)*.5,-3.2+math.cos(i*1.3)*.45,1),(.3,.3,.4),mat((.97,.94,.88),.35,.05),rot=(i,0,0),seg=16) for i in range(6)]
    wd=mat((.25,.1,.04),.8,.5,2.2,'wood')
    for s in(-1,1): box((s*6.1,3.2,6.6),(.45,.45,13.2),wd); ball((s*6.1,3.2,13.4),.45,mat((.95,.65,.1),.3,0))
    sign('otoplenie',(0,2.7,12.4),12.2)
    for i,x in enumerate((-8.3,-5.9,6.5,8.8)): folk(i,x,4.6+i%2,-.04*x)
    lamp(-9,1.5); cam((.5,-20,5.2),(.1,0,6.7),35)
elif which=='palm':
    reset((.07,.24,.8),(.95,.78,.62),.85,4.4,(.85,.1,-.6),D=500,d0=70); ground((.9,.88,.95),z=-70)
    mountains(420)
    for i in range(150):
        a=R.uniform(-1.3,1.3); r=R.uniform(48,260); x,y=math.sin(a)*r,math.cos(a)*r-10
        for q in range(4): ball((x+R.uniform(-8,8),y+R.uniform(-5,5),-19+R.uniform(-5,3)),(R.uniform(4,9),R.uniform(4,8),R.uniform(3,6)),mat((.96,.95,.97),1,.2,.3),seg=20)
    g,h,hs=giant((3,40,-52),0,1.15,armR=(-6,-24,38),handR=(.22,0,.62),look=(-.1,.36),curl=.13)
    bpy.context.view_layer.update(); p=hs[0].matrix_world.translation
    person((p.x+.6,p.y-2.2,p.z+1.45),.25,arms=(1.1,1.4),face='happy',**KID)
    cam((p.x+4.2,p.y-30,p.z+9.5),(p.x+3.9,p.y+6,p.z+11.6),26)
elif which=='final':
    reset((.08,.3,.85),(.7,.87,1),.8,4.4,(.8,.15,-.5),D=560); ground((.05,.18,.025),(.09,.27,.04),'mottle',scale=1.2); mountains(330); hills(); grass(-22,22,-23,16,90000)
    house((0,12,0),0,w=12,h=11,sign_='babushka')
    house((-14,16,0),.1,WALL[1],ROOF[1]); house((14,16,0),-.1,WALL[3],ROOF[0]); giant((0,88,0),0,1.0,armR=(-19,1,20),armL=(17,-24,58),handL=(-1.45,0,0),look=(0,.3),curl=.08)
    person((-4.2,0,0),.15,arms=(2.7,.3),**KID); person((-.6,.3,0),0,arms=(.2,.3),**DED)
    person((3.1,0,0),-.1,arms=(.2,2.2),face='sad',**GR); ball((4.75,-1.75,4.85),(.42,.42,.58),mat((.97,.94,.88),.35,.05))
    for i in range(22):
        for s in(-1,1):
            x=s*(6.5+i*.62)
            if abs(x)<20: box((x,5,1.1),(.42,.16,2.2),mat(W,.7,.3,4),bev=.07)
    for s in(-1,1):
        for z in(.8,1.6): box((s*13.3,5.12,z),(13.8,.12,.22),mat(W,.7,.3,4),bev=.04)
    for i in range(70):
        x,y=R.uniform(-13,13),R.uniform(-13,4)
        if abs(x)<4.7 and y>-3: continue
        flower(x,y,[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8),(.95,.35,.6)][i%5],R.uniform(.8,1.25))
    tree(-12,8,1.15); tree(11.5,9,1)
    cam((0,-25,4.2),(0,2,9.6),27)
elif which=='stena':
    reset((.4,.5,.68),(.75,.76,.8),.85,3.2,(.75,.15,.55),D=420); square(); mountains(330); hills()
    for i in range(7): house((-30+i*10,34,0),0,WALL[i%4],ROOF[i%3],w=9)
    for i in range(24):
        h_=12.3+R.uniform(-.5,.5); box((-13.8+i*1.2,3,h_/2),(1.14,.35,h_),mat((.33,.16,.07) if i%2 else (.27,.125,.055),.85,.8,1.2,'wood'),rot=(0,R.uniform(-.008,.008),0),bev=.08)
    for z in(1.4,11): box((0,2.7,z),(29,.35,.6),mat((.2,.085,.035),.8,.6,1.5,'wood'))
    sign('unesennye',(0,2.2,13.1),11)
    for n,x,z in(('petya',-4.8,9.4),('marfa',-1.5,9.4),('fedor',1.5,9.25),('klim',4.8,9.35),('zina',-5.6,6),('savva',5.6,6)): sign(n,(x,2.4,z),2.6,tilt=R.uniform(-.06,.06),depth=.18); ball((x,2.3,z+1.55),.1,mat((.8,.8,.8),.2,0),seg=12)
    sign('dedushka',(1.7,2.3,5.4),3.9,depth=.25)
    person((-2.6,-2.6,0),math.pi-.45,arms=(.2,1.9),**KID)
    for i in range(46): x=R.uniform(-7.5,7.5); y=R.uniform(-.4,1.9); flower(x,y,[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8)][i%4],R.uniform(1,1.5))
    for x in(-5.6,-3.6,3.4,5.4): cyl((x,.2,.5),.24,1,mat((.93,.9,.8),.5,.05),seg=20); ball((x,.2,1.2),(.09,.09,.2),mat((1,.5,.08),emit=12),seg=12)
    lamp(-8.2,.6); lamp(8.2,.6); cam((.4,-20.5,5.8),(0,3,7.6),28)
elif which=='ulitsa':
    reset((.1,.32,.85),(.75,.87,1),.8,4.4,(.75,.3,.55),D=560); ground((.05,.18,.025),(.09,.27,.04),'mottle',scale=1.2); mountains(420)
    bpy.ops.mesh.primitive_plane_add(size=1,location=(0,40,.05)); o=bpy.context.object; o.data.transform(__import__('mathutils').Matrix.Diagonal((11,150,1,1))); fin(o,mat((.36,.31,.26),.8,.9,.85,'cobble',(.06,.05,.045)))
    for s in(-1,1): grass(s*5.6 if s>0 else -16,16 if s>0 else -5.6,-14,30,40000)
    for i in range(7):
        for s in(-1,1): house((s*15.5,6+i*11,0),-s*math.pi/2,WALL[(i+s)%4],ROOF[(i*2+s)%3],w=9)
    giant((0,120,0),0,1.0,look=(0,.25),armL=(17,-24,58),handL=(-1.45,0,0),curl=.08)
    for s_ in(-1,1): box((s_*5.6,2.4,5.4),(.45,.45,10.8),mat((.24,.1,.04),.8,.5,2.2,'wood')); ball((s_*5.6,2.4,11),.42,mat((.95,.65,.1),.3,0))
    for n,x,z,w in(('shnurok',-5.4,9.7,4.6),('pekar',-5.4,7.2,4.4),('sapozhnik',-5.4,4.6,4.3),('mer',5.5,9,4.2),('zvonar',5.5,5.3,3.7)): sign(n,(x,1.9,z),w,tilt=R.uniform(-.05,.05))
    for i in range(80): s=R.choice((-1,1)); flower(s*R.uniform(5.9,9.5),R.uniform(-13,24),[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8)][i%4],R.uniform(.8,1.3))
    for y in(4,24): lamp(-6,y+2); lamp(6,y+3)
    for i in range(5):
        y=16+i*13
        for j in range(15): t=j/14; x=-10+20*t; z=12.5-4*math.sin(t*math.pi)*.55; mesh([(x-.45,y,z),(x+.45,y,z),(x,y,z-1.25)],[(0,1,2)],mat([(.85,.08,.06),(.95,.65,.06),(.08,.3,.7),(.1,.5,.2)][j%4],.8,.1))
    person((-1.3,-3.5,0),.3,arms=(.4,2.5),**KID); person((1.5,-3,0),-.2,arms=(.5,1.2),**DED)
    cam((0,-23,5.6),(0,10,10),27)
if which=='liudy':
    reset((.1,.32,.85),(.8,.85,.95),.85,4.2,(.8,.15,-.5),D=520); ground((.05,.18,.025),(.09,.27,.04),'mottle',scale=1.2); hills()
    person((-4.5,0,0),.12,arms=(.15,.15),face='happy',**KID); person((-.1,0,0),0,arms=(.1,.1),**DED); person((4.4,0,0),-.12,arms=(.2,2.2),face='open',**GR); ball((6.05,-1.75,4.85),(.42,.42,.58),mat((.97,.94,.88),.35,.05))
    person((-2.4,4,0),0,shirt=(.42,.4,.37),pants=(.38,.36,.34),skin=(.45,.43,.4),hair=(.38,.36,.33),trim=(.42,.4,.37),shoe=(.38,.36,.34),style='tall',belly=True,face='open'); person((2.3,4,0),0,shirt=(.8,.78,.72),style='chef',hair=(.03,.02,.02),belly=True,face='open'); folk(2,-6.8,4,a=.2); folk(5,6.9,4,a=.2)
    cam((0,-33,5.5),(0,0,4.6),52)
elif which=='lytse':
    reset((.12,.3,.75),(.95,.72,.55),.8,4.2,(.85,.15,-.55),(1,.85,.68),D=520,d0=120); mountains(330); hills()
    giant((0,0,0),0,1,look=(.08,.05)); cam((3,-72,55),(.4,0,53.5),42)
import time; print('BUILT',round(time.process_time()),len(bpy.data.objects))
render(out+which+'.png',W2,H2,spp)
