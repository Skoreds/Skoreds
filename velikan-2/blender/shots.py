import sys; sys.path.insert(0,sys.argv[1]+'/src')
from lib import *
out=sys.argv[1]+'/frames/'; which=sys.argv[2]; W2=int(sys.argv[3]); H2=W2*16//9; spp=int(sys.argv[4])
ROOF=[(.55,.06,.03),(.06,.14,.32),(.6,.1,.04)]; WALL=[(.85,.76,.58),(.85,.65,.3),(.35,.6,.5),(.8,.8,.75)]
def ground(c,c2=None,kind=None,z=0,scale=.35): bpy.ops.mesh.primitive_plane_add(size=900,location=(0,0,z)); fin(bpy.context.object,mat(c,.9,.35,scale,kind,c2))
def hills(c=(.13,.18,.08)):
    for i in range(14): a=-1.5+i*.23; ball((math.sin(a)*230,math.cos(a)*230,-14),(R.uniform(45,70),45,R.uniform(35,62)),mat(c,.95,1,.06))
def ring(r0=62,n=17,gap=0):
    for i in range(n):
        a=-1.55+i*3.1/(n-1)
        if abs(a)<gap: continue
        house((math.sin(a)*r0,math.cos(a)*r0*.9-6,0),-a,WALL[i%4],ROOF[i%3],w=9)
def square(): ground((.42,.38,.33),(.12,.1,.09),'stone',scale=.8)
KID=dict(shirt=(.04,.27,.75),extra='scarf')
def well(loc):
    st=mat((.35,.34,.32),.9,.8,2.2,'stone',(.12,.11,.1)); wd=mat((.25,.1,.04),.8,.4,4)
    e=empty(loc); cyl((0,0,1.3),2.3,2.6,st,e); cyl((0,0,2.65),2.45,.35,mat((.45,.43,.4),.9,.5),e,bev=.1); cyl((0,0,2.8),1.8,.1,mat((.2,.55,.7),.1,.4,3),e)
    for s in(-1,1): box((s*2.1,0,5),(.35,.35,5),wd,e); box((0,s*1.15,7.9),(6,2.9,.25),mat((.6,.08,.04),.7,.8,4),e,rot=(-s*.62,0,0))
    for i in range(12): ball((R.uniform(-1.3,1.3),R.uniform(-1,1),3.2+i*.55),(.35+i*.06,)*3,steam(),e,seg=16)
def steam():
    if 'st' in M: return M['st']
    m=bpy.data.materials.new('st'); m.use_nodes=True; b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(1,1,1,1); b.inputs['Alpha'].default_value=.1; b.inputs['Roughness'].default_value=1; M['st']=m; return m
if which=='hook':
    reset((.18,.3,.75),(1,.5,.35),.75,3.6,(.95,0,-.75),(1,.72,.5)); square(); hills(); ring(gap=.34)
    giant((0,66,0),0,1.15,armR=(-9,-28,12),handR=(0,0,.1),look=(0,.34),curl=.3)
    person((-2.2,-9,0),.5,arms=(2.6,2.6),face='fear',**KID)
    for i,(x,y) in enumerate(((9,6),(13,2),(-15,4),(-18,9),(17,12))): person((x,y,0),R.uniform(1.2,2)*(1 if x>0 else -1)+3.14*0,shirt=[(.75,.2,.03),(.05,.35,.15),(.3,.08,.45),(.75,.5,.05)][i%4],hair=[(.1,.04,.02),(.8,.55,.1)][i%2],style=['hat','messy'][i%2],arms=(2.7,2.7),face='fear',cheap=True)
    cam((1.5,-31,3.6),(-1,10,19),25)
elif which=='well':
    reset((.12,.35,.85),(.7,.8,.95),.8,4.2,(.8,.2,.6)); square(); hills(); ring(34,11)
    well((-1.6,0,0)); person((2.7,-1.6,0),.55,shirt=(.22,.06,.4),hair=(.75,.75,.78),style='bun',extra='apron',arms=(1.5,1.9))
    for x,z in((-2.2,4.3),(-1.1,5.1),(-.6,3.9)): ball((x,-2,z),(.36,.36,.48),mat((.97,.95,.9),.3,0),rot=(.3,.4*x,0))
    box((0,3,12.2),(12.5,.3,3.1),mat((.75,.06,.03),.8,.4)); text('БЕСПЛАТНОЕ',(0,2.8,12.9),1.45,mat(W,emit=.5)); text('ОТОПЛЕНИЕ',(0,2.8,11.4),1.45,mat((1,.7,.1),emit=.5))
    for s in(-1,1): box((s*5.9,3.1,6),(.35,.35,12),mat((.25,.1,.04)))
    for i,x in enumerate((-8,-5.8,6.2,8.4)): person((x,4.5+i%2,0),-.03*x,shirt=[(.75,.2,.03),(.05,.35,.15),(.75,.5,.05),(.1,.3,.6)][i],hair=[(.1,.04,.02),(.8,.55,.1)][i%2],style=['hat','messy'][i%2],arms=(2.8,2.8),cheap=True)
    cam((.5,-20,5),(.1,0,6.3),36)
elif which=='palm':
    reset((.08,.25,.8),(.85,.75,.65),.85,4.2,(.85,.1,-.6)); ground((.9,.9,.95),z=-60)
    for i in range(110): a=R.uniform(-1.3,1.3); r=R.uniform(35,220); ball((math.sin(a)*r,math.cos(a)*r-20,-7+R.uniform(-5,2)),(R.uniform(7,13),R.uniform(7,11),R.uniform(4,7)),mat((.95,.95,.98),1,.1,.3),seg=24)
    g,h,hs=giant((3,40,-52),0,1.15,armR=(-6,-24,41),handR=(-.12,0,1.25),look=(-.12,.42),curl=.1)
    bpy.context.view_layer.update(); p=hs[0].matrix_world.translation; print('PALM',p)
    person((p.x+.2,p.y-.6,p.z+1.7),.3,arms=(.9,1.2),face='happy',**KID)
    cam((p.x+2.2,p.y-19,p.z+5.4),(p.x+2.0,p.y+6,p.z+8.4),25)
elif which=='final':
    reset((.1,.32,.85),(.7,.85,1),.8,4.2,(.8,.15,-.5)); ground((.07,.22,.035),(.1,.3,.05),'mottle',scale=1.2); hills((.08,.2,.05))
    house((0,12,0),0,w=12,h=11,sign='БАБУШКА')
    house((-14,16,0),.1,WALL[1],ROOF[1]); house((14,16,0),-.1,WALL[3],ROOF[0]); giant((0,88,0),0,1.0,armR=(-19,1,20),armL=(17,-24,58),handL=(-1.45,0,0),look=(0,.3),curl=.08)
    person((-3.4,0,0),-.25,arms=(1.4,2.7),**KID)
    person((-.9,.8,0),-.1,shirt=(.05,.2,.6),pants=(.06,.08,.15),hair=(.7,.7,.7),style='straw',extra='beard',arms=(.3,1.7))
    person((2.3,0,0),.15,shirt=(.22,.06,.4),hair=(.75,.75,.78),style='bun',extra='apron',arms=(.2,2.0),face='sad'); ball((3.95,-1.9,4.3),(.42,.42,.58),mat((.97,.95,.9),.3,0))
    for i in range(60): x,y=R.uniform(-16,16),R.uniform(-8,8); 
    for i in range(50):
        x,y=R.uniform(-14,14),R.uniform(-9,9)
        if abs(x)<5 and y>-3: continue
        cyl((x,y,.3),.05,.6,mat((.05,.25,.03))); ball((x,y,.7),.22,mat([(.9,.05,.15),(1,.7,.05),(.95,.95,.95),(.4,.1,.8)][i%4]),seg=12)
    cam((0,-25,4.2),(0,2,9.6),27)
render(out+which+'.png',W2,H2,spp)
