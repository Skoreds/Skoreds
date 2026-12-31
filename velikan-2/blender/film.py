import sys; S_=sys.argv[1]; sys.path.insert(0,S_+'/src')
import lib,sets; from lib import *; from sets import *
lib.SG=S_
sin,cos,pi=math.sin,math.cos,math.pi
SH=[]
def shot(t0,name): 
    def d(f): SH.append((t0,name,f)); return f
    return d
cl=lambda x,a=0,b=1:max(a,min(b,x)); ez=lambda x:(lambda q:q*q*(3-2*q))(cl(x)); lp=lambda a,b,u:tuple(x+(y-x)*u for x,y in zip(a,b)); seg=lambda t,a,b:cl((t-a)/(b-a))
def back(x): x=cl(x); return 1+2.7*(x-1)**3+1.7*(x-1)**2
def P(x,y,z=0,rz=0,**k): e=person((x,y,z),rz,**k); return RIG[e.name]
def F_(i,x,y,rz=0,a=.2,f='happy',z=0,sc=1): e=folk(i,x,y,rz,a,f,z); g=RIG[e.name]; e.scale=(sc,)*3; g['sc']=sc; return g
STATUE=dict(shirt=(.42,.4,.37),pants=(.38,.36,.34),skin=(.45,.43,.4),hair=(.38,.36,.33),trim=(.42,.4,.37),shoe=(.38,.36,.34),style='tall',belly=True)
CHEF=dict(shirt=(.8,.78,.72),style='chef',hair=(.03,.02,.02),belly=True)
PEOPLE=[dict(shirt=(.85,.25,.03),hair=(.85,.55,.05)),dict(shirt=(.3,.12,.6),hair=(.7,.05,.08),style='bun'),dict(shirt=(.6,.06,.05),style='hat',hatc=(.04,.25,.1),hair=(.1,.04,.02)),dict(shirt=(.03,.35,.3),style='straw',hair=(.6,.4,.1)),dict(shirt=(.06,.2,.65),hair=(.85,.55,.08)),dict(shirt=(.2,.27,.08),hair=(.85,.85,.82),extra='beard')]
def arms(p,l,r=None,o=.1):
    r=l if r is None else r
    for q,a,s in zip(p['arms'],(l,r),(-1,1)): q.rotation_euler=(-a,-s*o,0)
def idle(p,t,k=1):
    if p.get('giant'): return
    h=p['ph']; p['head'].rotation_euler=(.05*k*sin(2.1*t+h),.03*k*sin(1.3*t+h),.12*k*sin(1.6*t+h)); b=.1 if (t+h)%2.4<.12 else 1
    for e in p['eyes']: e.scale=(1,1,b)
    p['e'].scale=(p['sc'],p['sc'],p['sc']*(1+.012*sin(4*t+h)))
def talk(p,t):
    p['head'].rotation_euler.x+=.07*sin(t*13)
    if p['mouth']: s=p['mouth'].scale; p['mouth'].scale=(s[0],s[1],.05+.13*abs(sin(t*12.5)))
def pos(p,x,y,z=None,rz=None):
    p['e'].location=(x,y,p['base'][2] if z is None else z)
    if rz is not None: p['e'].rotation_euler.z=rz
def walk(p,t,a,b,D,f=2.7,arm=None,z=0,amp=.85,dly=0):
    u=cl((t-dly)/D); x,y=lp(a,b,u); on=0<u<1; h=t*f*2*pi+p['ph']; w=sin(h)*amp if on else 0
    pos(p,x,y,z+(abs(cos(h))*.4*p['sc'] if on else 0)); 
    if on: p['e'].rotation_euler=(.0,.05*sin(h),math.atan2(b[0]-a[0],-(b[1]-a[1])))
    p['legs'][0].rotation_euler.x=w; p['legs'][1].rotation_euler.x=-w
    if arm=='up': arms(p,2.7+.35*sin(h),2.7-.35*sin(h),.25)
    elif arm is None: arms(p,-w*1.1,w*1.1)
    return u
def cheer(p,t): h=p['ph']; arms(p,2.7+.35*sin(11*t+h),2.7+.35*sin(11*t+h+1),.25); p['e'].location.z=p['base'][2]+abs(sin(6*t+h))*.7*p['sc']
def shake(p,t,k=.06): p['e'].location=(p['base'][0]+k*sin(47*t),p['base'][1],p['base'][2]+k*.4*sin(61*t))
class C:
    def __init__(s,a,aa,b=None,bb=None,lens=30,l2=None): s.o=cam(a,aa,lens); s.k=(a,aa,b or a,bb or aa,lens,l2 or lens); s.ex=lambda t:0
    def __call__(s,t,u,q=0):
        a,aa,b,bb,l,l2=s.k; u=ez(u); q=q or .012; L=(V(bb)-V(b)).length*.02
        p=V(lp(a,b,u))+V((sin(39*t)*q,0,sin(53*t+1)*q)) if q>.012 else V(lp(a,b,u)); at=V(lp(aa,bb,u))+V((sin(1.1*t),0,cos(.9*t)))*L*.3
        if q>.012: at+=V((sin(33*t)*q,0,sin(47*t)*q))
        s.o.location=p; s.o.rotation_euler=(at-p).to_track_quat('-Z','Y').to_euler(); s.o.data.lens=l+(l2-l)*u
def reach(g,side,W,rot=None):
    s=g['sc']; L=V((W[0]-g['base'][0],W[1]-g['base'][1],W[2]-g['base'][2]))/s; h=g['hands'][side]
    if rot: h.rotation_euler=rot
    w=L+h.rotation_euler.to_matrix()@V((0,8.0*h.scale[0],.3)); t=w.copy(); hs=g['hsc']
    for _ in range(7): hp=g['set'][side](t); t+=w-(hp-(hp-t).normalized()*(7*hs-1.4))
    h.location=L
def G(*a,**k): g=RIG[giant(*a,**k)[0].name]; g['hsc']=k.get('handsc',1.0); return g
def gwalk(g,t,f=.9,amp=.5):
    h=t*f*2*pi; w=sin(h)*amp; g['legs'][0].rotation_euler.x=w; g['legs'][1].rotation_euler.x=-w; return abs(cos(h))
def gaze(g,x,z): 
    for q in g['gaze']: q.rotation_euler=(z,0,x)
def puffs(n,c,r,sz=1.5):
    B=[ball((0,0,-99),1,mat((.8,.72,.6),1,.2,.6),seg=16) for _ in range(n)]; A=[(i/n*2*pi+R.uniform(-.2,.2),R.uniform(.7,1.2),R.uniform(.6,1.3)) for i in range(n)]
    def f(t):
        for b,(a,q,s) in zip(B,A):
            u=t/.9; b.location=(c[0]+cos(a)*r*(.7+q*.7*u**.5),c[1]+sin(a)*r*(.7+q*.7*u**.5),c[2]+s*2.2*max(0,u)) if 0<u<1 else (0,0,-99); b.scale=(max(.01,sz*s*sin(pi*cl(u)**.6)),)*3
    return f
def rise(n,c,w,h,m=None,sp=1.0,sz=(.5,1),seg_=16):
    B=[(ball((0,0,-99),1,m or steam(),seg=seg_),R.random(),R.uniform(-1,1),R.uniform(-1,1),R.uniform(*sz)) for _ in range(n)]
    def f(t):
        for b,p,x,y,s in B: u=(p+t*sp/h*3)%1; b.location=(c[0]+x*w*(1+u*.6)+.3*sin(5*u+p*9),c[1]+y*w,c[2]+u*h); b.scale=(s*(.5+u)*min(1,(1-u)*4),)*3
    return f
def tears(p):
    m=mat((.12,.5,1),.05,0,emit=.25); B=[(ball((0,0,-9),(.075,.06,.11),m,p['head'],seg=12),g,k/3) for g in(-1,1) for k in range(3)]
    def f(t):
        for b,g,k in B: u=(k+t*1.7+p['ph'])%1; x=g*(.3+.12*u); b.location=(x,-math.sqrt(.5625-x*x)-.03,.6-.62*u)
    return f
def cloud(x,y,z,s=1): 
    e=empty((x,y,z)); [ball((R.uniform(-9,9)*s,R.uniform(-4,4)*s,R.uniform(-2,3)*s),(R.uniform(4,8)*s,R.uniform(4,6)*s,R.uniform(3,5)*s),mat((.96,.95,.97),1,.2,.3),e,seg=20) for _ in range(7)]; return e
DAY=dict(sky=(.1,.32,.85),sky2=(.72,.86,1),strength=.8,sun=4.4,sunrot=(.8,.2,.6),D=520); DUSK=dict(sky=(.15,.27,.72),sky2=(1,.52,.36),strength=.75,sun=4,sunrot=(.95,0,-.75),suncol=(1,.74,.52),haze=(.95,.55,.45),D=560)
FOG=dict(sky=(.45,.5,.62),sky2=(.72,.72,.76),strength=.85,sun=1.6,sunrot=(.7,.2,.5),suncol=(.9,.92,1),D=230,d0=18); SOFT=dict(sky=(.08,.28,.8),sky2=(.95,.8,.66),strength=.85,sun=4.3,sunrot=(.85,.1,-.6),D=500,d0=70)
FIRE=dict(sky=(.12,.06,.1),sky2=(.9,.28,.08),strength=.7,sun=3,sunrot=(.9,0,-.7),suncol=(1,.55,.3),haze=(.7,.25,.12),D=520)
def green(): ground((.05,.18,.025),(.09,.27,.04),'mottle',scale=1.2)
def town(k=DAY,gap=.34,r=62,n=17): reset(**k); square(); mountains(330,k is not DUSK); hills(); ring(r,n,gap)
GP=(-9,-28,12)
def LAVA():
    if 'lava' in M: return M['lava']
    m=bpy.data.materials.new('lava'); m.use_nodes=True; t=m.node_tree; N=t.nodes.new; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(.02,.004,.002,1); b.inputs['Roughness'].default_value=.9
    tc=N('ShaderNodeTexCoord'); g=N('ShaderNodeNewGeometry'); v=N('ShaderNodeTexNoise'); v.inputs['Scale'].default_value=.33; v.inputs['Detail'].default_value=5; v.inputs['Distortion'].default_value=1.5; r_=N('ShaderNodeValToRGB'); r_.color_ramp.elements[0].color=(.35,.012,0,1); r_.color_ramp.elements[1].color=(1,.3,.01,1); r_.color_ramp.elements[0].position=.36; r_.color_ramp.elements[1].position=.62
    t.links.new(g.outputs['Position'],v.inputs['Vector']); t.links.new(v.outputs[0],r_.inputs[0]); t.links.new(r_.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1.5; M['lava']=m; return m

@shot(0,'hook')
def f():
    town(DUSK); g=G((0,66,0),0,1.15,handR=(0,0,.1),look=(0,.34),curl=.3); k=P(-1.6,-9,0,.25,face='fear',arms=(2.6,2.6),**KID); fo=[F_(i,x,y,0,2.7,'fear') for i,(x,y) in enumerate(((8,6),(13,2),(-12,7),(-17,9),(16,12),(10,22),(-9,24)))]; lamp(-12.5,-1); lamp(13,14); c=C((1.5,-33,3.6),(-.4,10,19),(.8,-27,3.2),(-.8,10,17),25)
    def u_(t,u):
        reach(g,0,lp((-11,30,46),(-7,20,17),ez(u*1.1)),(0,pi*.0,.1)); reach(g,1,lp((26,40,34),(15,26,22),ez(u))); g['look'](.05*sin(t*2),.34); idle(k,t); arms(k,2.6+.2*sin(17*t),2.6-.2*sin(17*t)); shake(k,t,.03)
        for i,p in enumerate(fo): x,y=p['base'][:2]; walk(p,t,(x,y),(x+(14 if i%2 else -14),y-3),2.3,arm='up')
        c(t,u)
    return u_
def armhand(loc,rot,sc,curl,down=False,left=1):
    e=hand(None,loc,rot,sc,curl,left); red=mat((.52,.03,.02),.95,.8,1.7,'knit'); gr=mat((.075,.15,.055),.85,.5,1.0,'clay'); z=-1 if down else 1
    tube([(0,7.4,0),(0,11,z*.8)],[4.3,4.3],red,e,10); tube([(0,10,z*.6),(0,24,z*5),(0,52,z*24)],[4.0,4.6,5.2],gr,e,10); return e
@shot(2.3,'vybral')
def f():
    town(DUSK); h=armhand((.6,5,17),(-.35,pi,0),.85,.28,True); k=P(0,0,0,0,face='fear',**KID); c=C((1.2,-13,3.2),(0,0,6.4),(.6,-9.5,3.6),(0,0,6),30)
    def u_(t,u): h.location.z=17-5.6*ez(u*1.2); idle(k,t,.4); k['head'].rotation_euler.x=-.12; arms(k,1.9+.12*sin(21*t),1.9-.12*sin(21*t)); shake(k,t,.035); c(t,u)
    return u_
def fogwalk(y0,y1,cams,near=()):
    reset(**FOG); ground((.16,.22,.12),(.2,.27,.14),'mottle',scale=1.2); [tree(x,y,s) for x,y,s in((-13,14,1.4),(15,20,1.6),(-22,40,2),(26,52,2.2),(-9,58,1.4))]; [house((x,y,0),r,w=8) for x,y,r in near]; g=G((0,y0,0),0,1,look=(0,.2)); c=C(*cams); cs=[ball((R.uniform(-60,60),R.uniform(15,90),R.uniform(0,5)),(R.uniform(9,18),7,R.uniform(2,4)),steam(),seg=20) for _ in range(16)]
    def u_(t,u):
        b=gwalk(g,t+.2,.75,.45); g['e'].location=(0,y0+(y1-y0)*u,b*2); g['e'].rotation_euler.y=.03*sin(t*4.7); g['set'][0]((-17,-3-5*sin(t*4.7),23)); g['set'][1]((17,-3+5*sin(t*4.7),23)); 
        for i,q in enumerate(cs): q.location.x+=.12*(1 if i%2 else -1)
        c(t,u,.05*b)
    return u_
@shot(3.7,'tuman')
def f(): return fogwalk(120,66,((3,-20,4),(0,60,25),(2,-14,4),(0,60,34),25))
def palmsquare(cams,mode,sky=DAY):
    town(sky,.4); g=G((0,58,0),0,1.05,handsc=1.5,curl=.05,look=(0,.36)); fo=[F_(i,x,y,0,2.7,'fear' if mode!='wait' else 'happy') for i,(x,y) in enumerate(((-10,2),(9,3),(-7,-6),(7,-5),(-14,9),(13,8),(-3,-8),(4,-9)))] if mode!='empty' else []; c=C(*cams); pf=puffs(22,(0,10,.3),10,2)
    def u_(t,u):
        z=(2.2+22*(1-ez(t/.55))) if mode in('land','again') else 2.2; reach(g,0,(-1,10,z),(0,0,0)); g['look'](.06*sin(t*1.7),.36); pf(t-.45); q=.18*max(0,1-abs(t-.7)*3)
        for i,p in enumerate(fo):
            x,y=p['base'][:2]; s=1 if x>0 else -1
            if mode in('land','run'): walk(p,t,(x,y),(x+s*15,y-9),2.1,arm='up',dly=.1 if mode=='run' else .35+.05*i)
            else: idle(p,t); p['head'].rotation_euler.x=-.1; p['e'].rotation_euler.z=pi+s*.5
        c(t,u,q)
    return u_
@shot(5.5,'ladon')
def f(): return palmsquare(((13,-28,11),(0,14,9),(9,-24,8),(0,16,12),26),'land',FOG|dict(D=330))
@shot(7.6,'vtikach')
def f():
    town(gap=0,r=34,n=11); fo=[F_(i,0,0,0,2.7,'fear') for i in range(9)]; rt=[((-13,8),(12,-7)),((12,10),(-9,-9)),((-3,14),(3,-13)),((9,3),(-13,1)),((-9,-1),(13,5)),((2,9),(-12,-6)),((13,-3),(-4,12)),((-12,3),(6,-11)),((5,15),(9,-9))]; c=C((0,-21,4),(0,4,4.6),(0,-18,3.4),(0,4,4.6),26); lamp(-8,7); lamp(8,8)
    def u_(t,u):
        for p,(a,b) in zip(fo,rt): walk(p,t+.15,a,b,1.25,3.4,'up')
        c(t,u)
    return u_
@shot(8.4,'pekar')
def f():
    town(gap=0,r=30,n=11); wd=mat((.4,.19,.07),.7,.6,2.2,'wood'); ir=mat((.09,.09,.1),.4,.2); X=1.4
    for i in range(18): a=i/18*2*pi; box((X+cos(a)*2,sin(a)*2,1.9),(.42,.72,3.8),wd,rot=(0,0,a),bev=.06)
    for z in(.7,3.1): torus((X,0,z),2.17,.13,ir)
    cyl((X,0,.3),1.9,.5,mat(K)); k=P(-7,0,0,0,face='fear',sc=.82,**CHEF); sign('pekar',(-4.2,3.4,8.2),5.4); [box((x,3.8,4.4),(.35,.35,8.8),wd) for x in(-6,-2.4)]; pf=puffs(9,(X,0,3.6),1.2,.6); c=C((.5,-17,5),(-.6,0,4.6),(1,-13.5,5.2),(.4,0,4.4),30); lamp(7,4)
    def u_(t,u):
        if t<.42: walk(k,t+.05,(-8,0),(-2.2,0),.5,3.4,'up')
        else: v=seg(t,.42,.85); pos(k,-2.2+3.6*v,0,4.6*sin(pi*v*.72)*1.0-(.0)+(-1.6)*v*v+(.0 if v<1 else .25*max(0,sin((t-.85)*9))*(t>1)),0 if v>.5 else 1.2); arms(k,3.0)
        pf(t-.8); idle(k,t,.5); c(t,u)
    return u_
def bush(x,y,s=1): return [ball((x+R.uniform(-1.8,1.8)*s,y+R.uniform(-.9,.9)*s,R.uniform(.7,2.2)*s),R.uniform(1,1.5)*s,mat([(.07,.24,.04),(.11,.33,.05)][i%2],.9,1,2.5),seg=20) for i in range(12)]
@shot(9.7,'sapozhnik')
def f():
    reset(**DAY); green(); hills(); mountains(330); [house((x,15,0),0,WALL[i%4],ROOF[i%3]) for i,x in enumerate((-13,0,13))]; grass(-14,14,-9,9,26000); b=bush(2.4,0,1.15); wd=mat((.24,.1,.04),.8,.5,2.2,'wood'); box((-4,3.6,4),(.4,.4,8),wd); sign('sapozhnik',(-4,3,7.6),5.2); k=P(-8,0,0,0,face='fear',shirt=(.45,.2,.06),hair=(.12,.05,.02),vest=True,belly=True); c=C((.6,-17,4.6),(-.5,0,4.3),(1.4,-13,3.8),(1,0,3.3),30); B=[tuple(q.location) for q in b]
    def u_(t,u):
        if t<.5: walk(k,t,(-9,-.6),(-3.4,-.6),.52,3.4,'up')
        else:
            v=ez(seg(t,.5,.9)); k['e'].rotation_euler=(1.45*v,0,pi/2); pos(k,-3.4+2.6*v,-.6,.2+1.6*sin(pi*v)*.7+.8*v); arms(k,3)
            w=sin(t*22)*.5*(t>.9); k['legs'][0].rotation_euler.x=w; k['legs'][1].rotation_euler.x=-w
        for i,(q,l) in enumerate(zip(b,B)): a=.13*(t>.75)*sin(31*t+i); q.location=(l[0]+a,l[1],l[2]+a*.5)
        c(t,u)
    return u_
@shot(11.2,'mer')
def f():
    town(gap=0,r=34,n=11); st=mat((.42,.4,.37),.85,.8,2.5); box((0,0,1.6),(4.6,4,3.2),st,bev=.15); box((0,0,3.3),(5.1,4.5,.4),st); sign('meru',(0,-2.4,1.65),3.6); k=P(0,0,3.5,0,face='open',**STATUE); fo=[F_(i,0,0,0,2.7,'fear') for i in range(3)]; lamp(-8,7); lamp(8,7); c=C((2.6,-17,4.6),(0,0,5.4),(.8,-11.5,6.6),(0,0,7.2),30)
    def u_(t,u):
        v=seg(t,0,.45); pos(k,-6*(1-v),0,3.5*ez(v*1.3)+2*sin(pi*v),(1-v)*1.3); a=ez(seg(t,.45,.65)); arms(k,2.8-2.5*a,2.8-.2*a,.1+.1*a)
        for e in k['eyes']: e.scale=(1,1,.1 if 1.5<t<1.6 or 1.75<t<1.83 else 1)
        k['head'].rotation_euler=(0,0,.35*ez(seg(t,1.25,1.4))*(1-ez(seg(t,1.9,2.0)))) ; k['mouth'].scale=(.23,.06,.15 if t<.6 else .06)
        for i,p in enumerate(fo): walk(p,t,(-15,7+i*3),(17,8+i*3),1.7,3.2,'up',dly=.25*i)
        c(t,u)
    return u_
def bank(s):
    reset(**DAY); green(); mountains(330); hills(); w=mat((.04,.3,.5),.08,.6,.5,'mottle',(.08,.45,.62)); bpy.ops.mesh.primitive_plane_add(size=1,location=(0,30,.08)); o=bpy.context.object; o.scale=(9,140,1); fin(o,w); st=mat((.4,.37,.33),.9,.8,2); [box((x*4.8,-16+i*2.1,.25),(1.3,2,.8),st,bev=.2) for i in range(26) for x in(-1,1)]
    for i in range(5):
        for x in(-1,1): house((x*(17),7+i*11,0),-x*pi/2,WALL[(i+x)%4],ROOF[(i+x)%3],w=9)
    n='pravye' if s<0 else 'levye'; wd=mat((.24,.1,.04),.8,.5,2.2,'wood'); X=s*8.2; box((X,2.2,4.6),(.4,.4,9.2),wd); sign(n,(X,1.7,9.3),7.6); fo=[F_(i+(s>0)*2,X+dx,y,-s*.75,.2,'open') for i,(dx,y) in enumerate(((-2.6,-3),(1.6,-4),(-.6,-.4),(3.6,-1)))]; far=[F_(i+4,-s*(7+i*2.4),6+i,s*.8,.3,'open') for i in range(3)]; c=C((X-s*5,-20,5),(X-s*1.8,0,5.6),(X-s*4,-16.5,4.8),(X-s*1.2,0,5.7),28)
    def u_(t,u):
        for i,p in enumerate(fo+far): idle(p,t); talk(p,t+i*.13); a=1.55+.2*sin(13*t+p['ph']); arms(p,*((a,.3) if s>0 else (.3,a)),.25); p['e'].location.z=abs(sin(7*t+p['ph']))*.35
        c(t,u)
    return u_
@shot(13.5,'livyi')
def f(): return bank(-1)
@shot(15.3,'pravyi')
def f(): return bank(1)
@shot(16.9,'unosyt')
def f():
    town(DUSK,.4); g=G((0,58,0),0,1.05,handsc=1.4,curl=.1,look=(0,.36)); p=F_(3,0,0,0,2.7,'fear',sc=1.4); fo=[F_(i,x,y,pi+.2,.3,'fear') for i,(x,y) in enumerate(((-9,-3),(8,-2),(-5.5,-6)))]; c=C((13,-22,10),(0,10,8),(11,-26,13),(-1,16,31),27)
    def u_(t,u): z=2.4+34*ez(u*1.05)**1.3; y=8+13*ez(u); reach(g,0,(-1,y,z),(0,0,0)); g['look'](0,.36-.1*u); pos(p,-.6,y-1.5,z+2.7); arms(p,2.6+.4*sin(19*t),2.6-.4*sin(19*t),.3); w=.7*sin(20*t); p['legs'][0].rotation_euler.x=w; p['legs'][1].rotation_euler.x=-w; [idle(q,t) for q in fo]; c(t,u)
    return u_
def stena(cams):
    reset((.4,.5,.68),(.75,.76,.8),.85,3.2,(.75,.15,.55),D=420); square(); mountains(330); hills()
    for i in range(24): h_=12.3+R.uniform(-.5,.5); box((-13.8+i*1.2,3,h_/2),(1.14,.35,h_),mat((.33,.16,.07) if i%2 else (.27,.125,.055),.85,.8,1.2,'wood'),rot=(0,R.uniform(-.008,.008),0),bev=.08)
    for z in(1.4,11): box((0,2.7,z),(29,.35,.6),mat((.2,.085,.035),.8,.6,1.5,'wood'))
    sign('unesennye',(0,2.2,13.1),11); sw=[]
    for n,x,z in(('petya',-4.8,9.4),('marfa',-1.5,9.4),('fedor',1.5,9.25),('klim',4.8,9.35),('zina',-5.6,6),('savva',5.6,6)): sw.append(sign(n,(x,2.4,z),2.6,tilt=R.uniform(-.06,.06),depth=.18))
    sw.append(sign('dedushka',(1.7,2.3,5.4),3.9,depth=.25)); k=P(-2.6,-2.2,0,pi-.45,arms=(.2,.2),**KID)
    for i in range(40): flower(R.uniform(-7.5,7.5),R.uniform(-.4,1.9),[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8)][i%4],R.uniform(1,1.5))
    fl=[]
    for x in(-5.6,-3.6,3.4,5.4): cyl((x,.2,.5),.24,1,mat((.93,.9,.8),.5,.05),seg=20); fl.append(ball((x,.2,1.2),(.09,.09,.2),mat((1,.5,.08),emit=12),seg=12))
    lamp(-8.2,.6); lamp(8.2,.6); c=C(*cams)
    def u_(t,u):
        idle(k,t); arms(k,.2,.2+1.6*ez(u*1.4)); [setattr(q,'scale',(.09,.09,.2*(1+.25*sin(17*t+i)))) for i,q in enumerate(fl)]
        for i,q in enumerate(sw): q.rotation_euler.y=.035*sin(2.4*t+i)
        c(t,u)
    return u_
@shot(18.5,'stena')
def f(): return stena(((.4,-24,6),(0,3,7.6),(.4,-20,5.8),(0,3,7.5),28))
@shot(19.7,'dedportret')
def f(): return stena(((-.2,-13.5,5.4),(.2,3,5.4),(1.2,-8,5.3),(1.6,3,5.3),32))
def wellset(cams,mode,sky=DAY):
    town(sky,gap=0,r=34,n=11); M['st']=None; del M['st']; x=-1.6; w0=len(bpy.data.objects); well((x,0,0)); lo=LAVA() if mode=='boil' else None
    for o in list(bpy.data.objects):
        if o.type=='MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('st') and o.data.materials[0]==M.get('st'): bpy.data.objects.remove(o)
    s=rise(26 if mode!='boil' else 40,(x,-.6,3),1.2,6,sp=1 if mode!='boil' else 2.4,sz=(.5,.95)); bb=rise(16,(x,0,2.6),1.3,.9,mat((.3,.75,.9),.05,.1) if not lo else lo,sp=.35 if not lo else .8,sz=(.12,.3)); gr=P(2.9,-1.6,0,-.55 if mode!='kazhe' else 0,face='open',**GR); c=C(*cams); eg=mat((.97,.94,.88),.35,.05); E=[ball((0,0,0),(.38,.38,.5),eg) for _ in range(3)] if mode in('wide','cheer','znak') else []
    wd=mat((.25,.1,.04),.8,.5,2.2,'wood'); cyl((5.4,-3.2,.45),.75,.9,mat((.55,.33,.12),.9,.9,5,'knit'),r2=1); [ball((5.4+sin(i*1.3)*.5,-3.2+cos(i*1.3)*.45,1),(.3,.3,.4),eg,rot=(i,0,0),seg=16) for i in range(6)]
    if mode in('wide','cheer','boil'): [box((q*6.1,3.2,6.6),(.45,.45,13.2),wd) for q in(-1,1)]; sign('otoplenie',(0,2.7,12.4),12.2)
    S2=[]
    if mode=='znak': S2=[sign('pyat',(3.6,-2.8,9.4),6.2),sign('minuta',(3.6,-3.2,9.4),6.8)]; box((5.2,-1.6,4.6),(.4,.4,9.2),wd)
    fo=[F_(i,q,4.6+i%2,-.04*q,.2,'open') for i,q in enumerate((-8.3,-5.9,6.5,8.8))]+([F_(i+4,q,-3.4,0,.2,'open',) for i,q in enumerate((-7.3,7.9))] if mode=='cheer' else [])
    gr['e'].rotation_euler.z=-.9 if mode not in('cheer',) else 0
    def u_(t,u):
        s(t); bb(t); idle(gr,t)
        if mode=='cheer': cheer(gr,t); [cheer(p,t) for p in fo]
        else: arms(gr,1.45+.12*sin(6*t),1.6-.12*sin(6*t)); [idle(p,t) for p in fo]
        for i,e in enumerate(E): e.location=(x-.9+i*.8,-1.2-.2*(i%2),4.0+.5*i%1+.5*sin(5*t+i*2)); e.rotation_euler=(t*2+i,t+i,0)
        if S2: a=back(t/.3) if t<1.6 else 0; b=back((t-1.6)/.3) if t>=1.6 else 0; S2[0].scale=(max(a,.001),)*3; S2[1].scale=(max(b,.001),)*3; S2[1].rotation_euler.y=.08*sin(17*t)
        if mode=='boil': arms(gr,2.3+.2*sin(15*t),2.3-.2*sin(15*t))
        c(t,u,.05 if mode=='boil' else 0)
    return u_
@shot(21.9,'kolodets')
def f(): return wellset(((2,-23,5.5),(.1,0,6.9),(1.2,-19.5,5),(.9,0,6.4),32),'wide')
@shot(24.8,'pyat')
def f(): return wellset(((2,-20,6),(1.5,0,6.3),(2,-17.5,6),(1.9,0,6.5),30),'znak')
@shot(27.2,'raduyutsya')
def f(): return wellset(((-1,-21,3.6),(.1,0,6.9),(1,-22.5,4),(.1,0,7),31),'cheer')
@shot(29.1,'znovtuman')
def f(): return fogwalk(150,112,((-1,-14,5),(0,60,23),(0,-10,5),(0,60,28),27),((-12,16,.5),(13,18,-.5),(-15,32,.8),(16,34,-.8)))
@shot(30.5,'dzvin')
def f():
    reset(**(FOG|dict(D=300))); green(); hills(); wd=mat((.25,.1,.04),.8,.5,2.2,'wood'); [box((x,y,8),(.7,.7,16),wd) for x in(-4,4) for y in(0,5)]; box((0,0,15.6),(9.4,.8,.8),wd); box((0,2.5,17),(10,7.5,.5),mat((.5,.055,.03),.7,.7,3)); [house((x,26,0),0,WALL[i],ROOF[i%3]) for i,x in enumerate((-14,-1,12))]
    go=mat((1,.47,.05),.3,.12,1); piv=empty((0,0,15)); pr=[(.01,-.6),(1.2,-.8),(1.6,-1.8),(1.9,-3.5),(2.6,-5),(3,-5.5),(2.7,-5.5),(1.7,-3.4)]; n=40; vs=[(cos(i/n*2*pi)*r,sin(i/n*2*pi)*r,z) for r,z in pr for i in range(n)]; mesh(vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(pr)-1) for i in range(n)],go,True).parent=piv; cl_=empty((0,0,-1),par=piv); ball((0,0,-4.6),.6,wd,cl_); cyl((0,0,-2.2),.12,4.5,wd,cl_)
    r=tube([(0,-.4,10.5),(1,-.6,7),(1.9,-1,4)],.09,mat((.7,.55,.3)),); k=P(2.6,-1,0,-.5,face='open',shirt=(.6,.4,.05),hair=(.3,.12,.04),style='hat'); sign('zvonar',(-4,-.6,5.4),4); c=C((1.6,-20,4.2),(0,0,9),(.6,-18,4),(0,0,9.4),28)
    def u_(t,u): a=.55*sin(t*9); piv.rotation_euler.y=a; cl_.rotation_euler.y=-a*1.5; idle(k,t); talk(k,t); k['e'].location.z=max(0,sin(t*9))*1.1; arms(k,2.7+.2*sin(9*t)); c(t,u,.05)
    return u_
def street(cams,sky=DAY,signs=True):
    reset(**sky); green(); mountains(420); bpy.ops.mesh.primitive_plane_add(size=1,location=(0,40,.05)); o=bpy.context.object; o.data.transform(Matrix.Diagonal((11,150,1,1))); fin(o,mat((.36,.31,.26),.8,.9,.85,'cobble',(.06,.05,.045)))
    for s in(-1,1): grass(s*5.6 if s>0 else -16,16 if s>0 else -5.6,-14,30,24000)
    for i in range(6):
        for s in(-1,1): house((s*15.5,6+i*11,0),-s*pi/2,WALL[(i+s)%4],ROOF[(i*2+s)%3],w=9)
    if signs:
        for s_ in(-1,1): box((s_*5.6,2.4,5.4),(.45,.45,10.8),mat((.24,.1,.04),.8,.5,2.2,'wood')); ball((s_*5.6,2.4,11),.42,mat((.95,.65,.1),.3,0))
        SG_=[sign(n,(x,1.9,z),w,tilt=R.uniform(-.05,.05)) for n,x,z,w in(('shnurok',-5.4,9.7,4.6),('pekar',-5.4,7.2,4.4),('sapozhnik',-5.4,4.6,4.3),('mer',5.5,9,4.2),('zvonar',5.5,5.3,3.7))]
    for i in range(60): s=R.choice((-1,1)); flower(s*R.uniform(5.9,9.5),R.uniform(-13,24),[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8)][i%4],R.uniform(.8,1.3))
    for y in(4,24): lamp(-6,y+2); lamp(6,y+3)
    return C(*cams)
@shot(31.4,'bizhat')
def f():
    c=street(((0,-20,4),(0,10,6),(0,-22,3.4),(0,10,5.4),27),FOG|dict(D=260),False); k=P(0,0,0,0,face='fear',**KID); fo=[F_(i,0,0,0,2.7,'fear') for i in range(8)]
    def u_(t,u):
        walk(k,t+.1,(.3,8),(0,-10),1.35,3.3)
        for i,p in enumerate(fo): x=-4+(i*2.7)%8.5; walk(p,t+.1,(x,13+i*2.6),(x*.9,-13+i*2.2),1.35,3.2+.1*i,'up')
        c(t,u,.05)
    return u_
@shot(32.6,'shnurok')
def f():
    reset(**(FOG|dict(D=260))); square(); [house((x,24,0),0,WALL[i%4],ROOF[i%3]) for i,x in enumerate((-14,-2,10))]; k=P(.3,0,0,.75,face='fear',**KID); rd=mat((.85,.04,.04),.5,.2); T=[tube([(0,0,0)]*4,.075,rd) for _ in(0,1)]; cyl((-2.6,-2.5,.06),.33,.1,mat(K)); bw=[torus((-1.4,-1.6,.55),.33,.07,rd),torus((-.9,-1.6,.55),.33,.07,rd)]; [setattr(b,'rotation_euler',(pi/2,0,i*.5)) for i,b in enumerate(bw)]; c=C((-5.5,-9,1.5),(-.7,0,2.2),(-4.6,-7.6,1.2),(-.8,0,1.5),30)
    def u_(t,u):
        w=max(0,sin(t*12)); k['e'].rotation_euler=(-.12-.16*w,0,.75); k['e'].location=(.5+.25*w,.3*w,0); k['legs'][0].rotation_euler.x=-.55-.12*w; arms(k,1.1+.3*w); idle(k,t,.5); f0=V((-.35-.12*w,-1.35,.75+.1*w))
        for j,q in enumerate(T):
            pt=[f0+V((j*.12,0,0)),f0+V((-.6,-.3,.15+.1*j)),V((-1.8,-2-.2*j,.35+.3*w*(1-j))),V((-2.6,-2.5,.1))]
            for a,b in zip(q.data.splines[0].points,pt): a.co=(*b,1)
            q.data.update_tag()
        for i,b in enumerate(bw): b.location=f0+V((-.25+.5*i,-.1,.12))
        c(t,u,.03)
    return u_
@shot(34.2,'nadimnoyu')
def f():
    reset(**(FOG|dict(D=420,sky=(.3,.4,.62)))); square(); ring(48,11,.3); g=G((0,44,0),0,1.05,look=(0,.5),curl=.25,handsc=1.4); k=P(0,-3,0,pi,face='fear',**KID); c=C((1.6,-13,1.5),(0,4,7),(1.2,-11.5,1.3),(0,6,14),23)
    def u_(t,u): reach(g,0,(-1,8,30-13*ez(u)),(-.15,pi,0)); g['look'](0,.5); idle(k,t,.3); k['head'].rotation_euler.x=-.45*ez(t/.6); arms(k,.3+1.8*ez((t-.8)/.5)); shake(k,t,.03*(t>.8)); c(t,u)
    return u_
def onhand(cams,curls,sky=SOFT,sc=.9,kid=(0,-.3,0),kf='fear',clouds=True):
    reset(**sky); mountains(420); ground((.9,.88,.95),z=-70); H=[armhand((0,0,0),(0,0,0),sc,cu) for cu in curls]; ch=[[o for o in h.children_recursive] for h in H]; k=P(kid[0],kid[1],1.5*sc,kid[2],face=kf,**KID); cs=[cloud(R.uniform(-70,70),R.uniform(28,120),R.uniform(-22,14),R.uniform(.7,1.4)) for _ in range(16)] if clouds else []; c=C(*cams)
    def show(i):
        for j,q in enumerate(ch):
            for o in q: o.hide_render=j!=i
    return k,show,cs,c
@shot(36.2,'paltsi')
def f():
    N=9; k,show,cs,c=onhand(((9,-17,12),(0,-1,4),(6,-13,9),(0,-1,3.6),30),[.1+.13*i for i in range(N)],FOG|dict(D=420))
    def u_(t,u): show(min(N-1,int(ez(t/.75)*N))); idle(k,t,.4); arms(k,1.4+1.2*ez(t/.4)); shake(k,t,.05); k['base']=(0,-.3,1.35); c(t,u)
    return u_
@shot(37.9,'kusav')
def f():
    k,show,cs,c=onhand(((-12,-13,10),(0,-2.4,4),(-8.5,-11,9),(.4,-2.4,4),30),[.36],kid=(1.0,-1.6,0),sc=.8)
    def u_(t,u):
        for q in cs: q.location.y+=1.1
        idle(k,t,.4)
        if t<.8: arms(k,2.6+.3*sin(19*t),2.6-.3*sin(19*t)); talk(k,t); k['e'].rotation_euler.x=0
        else: w=abs(sin((t-.8)*9)); k['e'].rotation_euler.x=.12+.2*w; k['head'].rotation_euler.x=.35*w; arms(k,1.5); k['mouth'].scale=(.14,.05,.05+.13*(1-w)); k['e'].location.y=-1.6-.35*w
        c(t,u)
    return u_
def skyG(cams,crowd=0,shield=False,wind=1.0,sky=SOFT,kf='happy',sc=1):
    reset(**sky); ground((.9,.88,.95),z=-90); mountains(420); g=G((3,40,-52),0,1.15,look=(-.1,.36),curl=.13,handsc=1.0 if not crowd else 1.5); cs=[cloud(R.uniform(-120,120),R.uniform(60,220),R.uniform(-32,6),R.uniform(.8,1.7)) for _ in range(20)]+[cloud(s*R.uniform(22,50),R.uniform(-4,30),R.uniform(-22,-8),.7) for s in(-1,1) for _ in range(3)]; H=(-3,6,-6); k=P(H[0],H[1]-1,H[2]+1.7,.25,face=kf,sc=sc,**KID); c=C(*cams)
    def u_(t,u):
        b=abs(sin(t*4)); g['e'].location=(3,40,-52+b*.8); h=(H[0],H[1],H[2]+b*.6); reach(g,0,h,(.1,0,.35)); g['look'](-.12+.05*sin(t),.36)
        if shield: v=ez(t/1.6); reach(g,1,lp((28,14,-10),(10.5,4,2),v),(-1.3,0,-.5))
        for i,q in enumerate(cs): q.location.y+=.5*wind; q.location.x+=.12*(1 if q.location.x>0 else -1)
        idle(k,t); pos(k,H[0],H[1]-1,h[2]+1.55); arms(k,1.2+.2*sin(5*t),1.3-.2*sin(5*t),.3); c(t,u)
    return u_,k
@shot(39.9,'hmary')
def f(): return skyG(((4,-27,4),(1,10,5),(-3,-24,2),(1,10,6),26),shield=True)[0]
@shot(42.9,'dyvno')
def f():
    U,k=skyG(((-1.5,-9.5,-.6),(-2.6,6,.3),(-2.2,-6.5,-.8),(-2.8,6,.1),31),kf='sad'); q=text('?',(0,0,0),2.6,mat((1,.7,.05),.3,0,emit=.6),ext=.18)
    def u_(t,u): U(t,u); arms(k,.2,2.15); k['head'].rotation_euler=(0,.18*sin(3*t),.25*sin(2*t)); e=k['e'].location; q.location=(e.x+1.7,e.y,e.z+6.6+.15*sin(5*t)); s=max(.001,back((t-.25)/.3)); q.scale=(s,)*3; q.rotation_euler=(pi/2,0,.35*sin(4*t))
    return u_
def newtown(k=DAY,sg=True):
    reset(**k); green(); mountains(210); hills(y=250); [house((x,y,0),r,WALL[i%4],ROOF[i%3],w=9) for i,(x,y,r) in enumerate(((-15,17,.35),(-4.5,24,.1),(6.5,24,-.1),(16.5,17,-.35),(-26,30,.4),(27,30,-.4)))]; grass(-20,20,-16,14,40000); tree(-10,11,1); tree(11.5,12,1.1)
    for i in range(46): flower(R.uniform(-13,13),R.uniform(-10,8),[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8),(.95,.35,.6)][i%5],R.uniform(.8,1.2))
    if sg: wd=mat((.24,.1,.04),.8,.5,2.2,'wood'); [box((x,9.4,5.3),(.5,.5,10.6),wd) for x in(-5.6,5.6)]; sign('mesta',(0,9,9.6),12.6)
@shot(44.5,'misto')
def f():
    newtown(); h=armhand((-2,3,16),(0,0,0),.75,.1); k=P(-2,2,17,0,face='open',**KID); c=C((3,-24,9),(0,6,9),(.5,-20,5),(0,6,7),28); fo=[F_(i,x,y,0,.2) for i,(x,y) in enumerate(((-9,3),(8,4),(10.5,1)))]
    def u_(t,u):
        z=1.2+13*(1-ez(t/.8)); h.location=(-2,3+9*ez(seg(t,1.25,1.9)),z+8*ez(seg(t,1.25,1.9))); v=seg(t,.85,1.2); pos(k,-2+.6*v,2.4-4.6*v,(z+1.2)*(1-v)+1.6*sin(pi*v)); arms(k,.3+1.6*sin(pi*v)+1.2*ez((t-1.3)/.3)); idle(k,t); [arms(p,.2,2.6+.4*sin(10*t+p['ph'])) for p in fo]; c(t,u)
    return u_
@shot(46.4,'zhyvi')
def f():
    newtown(sg=False); X=((-5.2,0),(-3.0,3),(-.2,0),(2.6,3),(5.0,0),(0,5.6)); fo=[P(x,y,0,-.03*x,face='open' if i<5 else 'happy',**q) for i,((x,y),q) in enumerate(zip(X,PEOPLE))]; c=C((-7,-22,5),(-1,0,4.8),(5,-21,4.4),(.6,0,4.8),30)
    def u_(t,u):
        for i,p in enumerate(fo): idle(p,t); arms(p,.2,2.65+.4*sin(10*t+i)); p['e'].location.z=abs(sin(5*t+i))*.35
        if t>1.65: [cheer(p,t) for p in fo]
        c(t,u)
    return u_
@shot(48.6,'did')
def f():
    newtown(); k=P(2.6,0,0,-.75,face='open',**KID); d=P(-9,0,0,0,**DED); c=C((0,-18,4.8),(-.4,0,4.9),(-.3,-12.5,4.9),(-.2,0,4.9),31)
    def u_(t,u):
        w=walk(d,t,(-9.5,-.2),(-2.3,-.2),1.35,1.9); idle(k,t); idle(d,t)
        if w>=1: d['e'].rotation_euler.z=.75; arms(d,.9+.15*sin(7*t),1.3+.2*sin(8*t),.3); d['head'].rotation_euler.x=.06*sin(13*t)
        k['mouth'].scale=(.2,.06,.05+.12*ez((t-1.2)/.2)); arms(k,.2+.5*ez((t-1.4)/.3)); c(t,u)
    return u_
def crater(at,s=1,lava=0,n=150,little=True):
    e=empty(at,0,s); pr=lambda r:(0 if r<44 else 34*ez((r-44)/20) if r<64 else 34-((r-64)**.93)*.72); vs=[];fs=[];m=72;J=60
    for j in range(J):
        r=j/(J-1)*190+.01
        for i in range(m): a=i/m*2*pi; q=(1+.10*sin(a*5+1)+.06*sin(a*11)) if r>46 else 1; vs.append((cos(a)*r,sin(a)*r,pr(r)*(q if r<90 else 1)+(R.uniform(-.8,.8) if r>46 else 0)))
    for j in range(J-1):
        for i in range(m): fs.append((j*m+i,j*m+(i+1)%m,(j+1)*m+(i+1)%m,(j+1)*m+i))
    o=mesh(vs,fs,mat((.16,.09,.055),.95,.9,.12,'mottle',(.26,.16,.1)),True); o.data.materials.append(mat((.08,.24,.04),.95,.5,.2)); o.data.materials.append(mat((.36,.31,.26),.8,.9,.3,'cobble',(.06,.05,.045))); o.parent=e
    for p in o.data.polygons: r=math.hypot(*p.center[:2]); p.material_index=2 if r<20 else 1 if r<48 or r>120 else 0
    if little:
        for r_,k in((26,10),(37,15)):
            for i in range(k): a=i/k*2*pi+r_; h=house((cos(a)*r_,sin(a)*r_,0),a-pi/2,WALL[i%4],ROOF[i%3],w=9); h.parent=e
    return e
@shot(51.3,'zverhu')
def f():
    reset(**(DAY|dict(D=900,d0=120))); mountains(560); ground((.07,.2,.04),(.1,.27,.05),'mottle',z=-100,scale=.1); crater((0,150,-70),1).rotation_euler=(.32,0,0); ro=mat((.3,.26,.22),.95,1,.5); [ball((x,1.5+abs(x)*.1,-7.2),(5,7,7.2),ro) for x in(-10,-4,2,8)]; grass(-9,9,-6,4,14000); k=P(1.7,1,0,.4,face='open',**KID); d=P(-1.7,1,0,.3,**DED); c=C((1,-13,7),(0,14,4),(.4,-11,13.5),(0,30,1),27)
    def u_(t,u): v=ez(t/.8); k['e'].rotation_euler.z=.4+(pi-.4)*v; d['e'].rotation_euler.z=.3+(pi-.3)*v; idle(k,t); idle(d,t); arms(d,1.7*ez((t-.8)/.3),.7*(1-v)); arms(k,.2+.9*ez((t-2)/.3)); c(t,u)
    return u_
@shot(54.7,'krater')
def f():
    reset(**(DAY|dict(D=1100,d0=200))); mountains(560); ground((.07,.2,.04),(.1,.27,.05),'mottle',z=-60,scale=.1); crater((0,0,0)); s=rise(12,(0,50,34),12,40,sp=3,sz=(4,8)); c=C((14,-78,74),(0,2,2),(36,-190,118),(0,0,2),33)
    def u_(t,u): s(t); c(t,u)
    return u_
@shot(56.1,'kypit')
def f(): return wellset(((2,-16,6.5),(.6,0,4.9),(1.4,-13.5,6.5),(.5,0,4.5),31),'boil')
@shot(57.4,'lava')
def f():
    reset(**(DAY|dict(D=900))); ro=mat((.13,.075,.05),.95,1,.35,'mottle',(.2,.12,.08)); box((0,20,-24),(130,40,30),ro,bev=.5); box((0,20,-5),(130,40,9),mat((.24,.14,.08),.95,1,.4),bev=.4); box((0,20,-.3),(130,40,1),mat((.07,.24,.04),.95,.6,1),bev=.3); [house((x,8,0),0,WALL[i%4],ROOF[i%3],w=9) for i,x in enumerate((-22,-11,11,22))]; well((0,4,0)); box((0,-.3,-9),(3.4,1.2,18),mat((.03,.02,.02)),bev=0)
    b=mat((.05,.02,.015),.95); L=LAVA(); ball((0,.6,-29),(21,3.4,12),b,seg=48); la=ball((0,-2.2,-36),(19.5,3.4,10),L,seg=48); bb=rise(26,(0,-4,-31),13,6,L,sp=1.6,sz=(.4,1.3)); st=rise(18,(0,1,3),1.3,8,sp=2,sz=(.6,1.2)); co=box((0,-1.2,-20),(1.9,.8,1),L,bev=.2); mountains(420); c=C((0,-70,-8),(0,0,-6),(0,-52,-14),(0,0,-14),32)
    def u_(t,u): v=ez(u); la.location.z=-37+5.5*v; h=1+13*v; co.scale=(1,1,h); co.location.z=-24+h/2; bb(t); st(t); c(t,u,.12)
    return u_
@shot(59.1,'pytaye')
def f():
    newtown(); k=P(1.4,0,0,-.35,face='open',**KID); d=P(-2.2,1.6,0,.6,**DED); c=C((-1,-13,5),(.2,0,5),(.6,-8.6,5.1),(.9,0,5.1),31)
    def u_(t,u): idle(k,t); idle(d,t); (talk(k,t) if t<1.75 else setattr(k['mouth'],'scale',(.12,.05,.05))); arms(k,.7+.5*sin(5*t),.9-.5*sin(4*t),.35) if t<1.8 else arms(k,.2); c(t,u)
    return u_
@shot(62.1,'zithav')
def f():
    newtown(sg=False); d=P(0,0,0,.15,**DED); k=P(3.3,2,0,-.7,face='sad',**KID); c=C((.4,-11.5,5.2),(.4,0,5.1),(.2,-9.5,5.2),(.2,0,5),31)
    def u_(t,u): idle(d,t); idle(k,t); v=sin(pi*seg(t,.1,1.0)); d['head'].rotation_euler=(.25*v,0,.22*sin(6*t)*(t>.4)); d['e'].scale=(1,1,1+.05*v); arms(d,.15+.2*v); c(t,u)
    return u_
@shot(63.2,'vsim')
def f(): return palmsquare(((-15,-17,14),(0,10,7),(-11,-20,13),(0,12,10),26),'wait',DUSK)
@shot(65.3,'rozbih')
def f(): return palmsquare(((7,-28,9),(0,10,7),(5,-26,8),(0,10,8),25),'run',DUSK)
def volc(at,s,n=70,big=1):
    crater(at,s,little=False); L=LAVA(); X,Y,Z=at; ball((X,Y,Z+27*s),(47*s,47*s,6*s),L,seg=48); B=[(ball((0,0,-999),1,L if i%3 else mat((.09,.05,.04),.9),seg=10),R.uniform(0,2*pi),R.uniform(.15,1),R.uniform(.8,1.3),R.random(),R.uniform(1.5,5)*s) for i in range(n)]; sm=[(ball((0,0,-999),1,mat((.13,.1,.1),1,1,.12) if i%3 else mat((.5,.13,.03),1,1,.12,emit=.25),seg=20),R.uniform(-1,1),R.uniform(-1,1),R.random(),R.uniform(6,14)*s) for i in range(110)]
    def f(t,k=1):
        for b,a,r,v,p,z in B: q=(p+t*.6)%1 if k<1 else ((t*.75-p*.35)%1 if t*.75>p*.35 else 0); T=q*2.4; b.location=(X+cos(a)*r*62*T*s,Y+sin(a)*r*30*T*s,Z+(30+v*(120*T-52*T*T)*k)*s) if q>0 else (0,0,-999); b.scale=(z,z,z*1.3)
        for b,x,y,p,z in sm: q=(p+t*.35)%1; b.location=(X+x*(16+75*q)*s,Y+y*20*s,Z+(26+170*q*k)*s); b.scale=(z*(.5+1.5*q)*min(1,t*4+.3)*k**.5,)*3
    return f
@shot(66.2,'trus')
def f():
    reset(**(DUSK|dict(D=900,d0=100))); green(); mountains(560); hills(y=160); v=volc((40,330,-10),.75,40); grass(-12,12,-9,10,16000); k=P(2,0,0,-.2,face='fear',**KID); d=P(-2,0,0,.2,**DED); wd=[tree(-9,12,1.2),tree(11,16,1.2)]; c=C((0,-15,4),(.4,0,7),(0,-13.5,4),(.6,0,7.6),25)
    def u_(t,u): v(t+.5,.35+.3*u); idle(k,t); shake(k,t,.09); shake(d,t+.3,.09); arms(k,1.9+.2*sin(20*t)); arms(d,1.5+.2*sin(21*t),1.5,.35); c(t,u,.13)
    return u_
@shot(67.6,'pleche')
def f():
    reset(**SOFT); green(); mountains(330); hills(); g=G((0,0,0),0,1,look=(.22,.05)); k=P(12.6,-1.5,50.6,-.15,face='open',sc=1.35,**KID); tr=[ball((R.uniform(-120,120),R.uniform(30,220),0),(R.uniform(12,26),R.uniform(12,20),R.uniform(12,30)),mat((.09,.2,.05),.95,1,.06)) for _ in range(20)]; cs=[cloud(R.uniform(-90,90),R.uniform(50,130),R.uniform(40,80)) for _ in range(9)]; c=C((14,-56,62),(3,0,60),(4,-60,57),(3,0,58),31)
    def u_(t,u):
        run=ez((t-.75)/.3); b=gwalk(g,t,1.7,.7*run); z=b*3.2*run; g['e'].location.z=z; g['e'].rotation_euler.y=.045*sin(t*10.7)*run; w=sin(t*10.7)*run; g['set'][0]((-17,-6-9*w,26)); g['set'][1]((17,-6+9*w,26)); g['look'](.22*(1-run),.05); v=ez(t/.6)
        k['e'].location=(12.6+3*(1-v)+(z*.02),-1.5-7*(1-v),50.6+z+7*(1-v)); idle(k,t); arms(k,.5+2*run+.25*sin(17*t),2.5+.3*sin(15*t)); 
        for q in tr+cs: q.location.y+=1.7*run
        c(t,u,.15*run)
    return u_
@shot(69.6,'hory')
def f():
    reset(**SOFT); green(); mountains(260); g=G((-60,60,0),pi/2,1,look=(0,0)); k=P(-60,48,51,pi/2,face='open',sc=1.4,**KID)
    st,sn=mat((.2,.2,.23),.95,.9,.1),mat((.93,.95,1),.7,.3,.1)
    for x,y,h in((-34,34,25),(-8,30,31),(18,36,24),(42,32,29)): cyl((x,y,h/2),h*.62,h,st,r2=.4,seg=9); cyl((x,y,h*.83),h*.23,h*.37,sn,r2=.3,seg=9)
    c=C((-4,-62,17),(-6,40,36),(8,-62,17),(8,40,36),27)
    def u_(t,u):
        b=gwalk(g,t+.1,1.25,.95); x=-42+66*u; z=b*7; g['e'].location=(x,58,z); w=sin((t+.1)*7.8); g['set'][0]((-15,-9*w-4,28)); g['set'][1]((15,9*w-4,28)); k['e'].location=(x+1.5,58-12.6,50.6+z); arms(k,2.6+.3*sin(15*t)); c(t,u,.2*(1-b))
    return u_
@shot(70.7,'katapulty')
def f():
    town(DUSK,.42); g=G((0,150,0),0,1.2,look=(0,.2)); wd=mat((.35,.16,.06),.8,.6,2.2,'wood'); K_=[]
    for i,(x,y) in enumerate(((-7,0),(0,3),(7,0))):
        e=empty((x,y,0)); [box((s*1.3,0,1),(.4,5.5,.6),wd,e) for s in(-1,1)]; [box((s*1.3,.4,2.3),(.4,.4,3),wd,e) for s in(-1,1)]; [cyl((s*1.7,q,.8),.8,.35,wd,e,rot=(0,pi/2,0)) for s in(-1,1) for q in(-1.8,1.8)]; cyl((0,.4,3.6),.25,3,wd,e,rot=(0,pi/2,0)); a=empty((0,.4,3.6),par=e); box((0,-2.4,0),(.35,5.4,.35),wd,a); ball((0,-5,.1),(.95,.95,.45),wd,a); pj=ball((0,0,0),.95,mat((.35,.33,.3),.9,1,1.5) if i!=1 else mat((.2,.55,.08),.7,1,2.5)); K_.append((e,a,pj,x,y,.15+i*.28))
    fo=[F_(i,x,y,pi+.2,.3,'open') for i,(x,y) in enumerate(((-3.6,-2),(3.6,-1.5),(10.8,-2),(-10.8,-2)))]; c=C((3,-25,5),(0,20,13),(1,-22,4),(0,20,16),26)
    def u_(t,u):
        b=gwalk(g,t,1.1,.5); g['e'].location=(0,150-34*u,b*3)
        for e,a,pj,x,y,t0 in K_:
            v=seg(t,t0,t0+.16); a.rotation_euler.x=-1.65*v+.35*(1-v); q=t-t0-.13
            if q<0: an=.35; pj.location=(x,y+.4-5*cos(an)*1,3.6-5*sin(an)+1)
            else: pj.location=(x*(1-q*.45),y+3+75*q,9+34*q-9*q*q)
            pj.rotation_euler=(t*8,0,0)
        for p in fo: idle(p,t); arms(p,2.4+.3*sin(12*t+p['ph']),1.4)
        c(t,u,.05)
    return u_
@shot(72.5,'lob')
def f():
    reset(**DUSK); mountains(330,False); g=G((0,0,0),0,1,look=(0,.05)); ro=ball((0,0,0),2.5,mat((.35,.33,.3),.9,1,.8)); ca=empty((0,0,0)); [ball((R.uniform(-.7,.7),R.uniform(-.7,.7),R.uniform(-.7,.7)),(1.7,1.5,1.7),mat([(.2,.55,.08),(.35,.7,.15),(.12,.4,.05)][i%3],.7,1,1.4),ca,seg=20) for i in range(9)]; lv=[(ball((0,0,-99),(1,.25,.8),mat((.3,.65,.12),.7,.6,1.4),seg=14),R.uniform(-1,1),R.uniform(-.3,1),R.uniform(.5,1)) for _ in range(16)]; k=P(12.6,-1.5,50.6,-.15,face='fear',sc=1.35,**KID); pf=puffs(8,(0,-7,72),1.5,1); c=C((3,-66,62),(.6,0,62),(1,-50,64),(.2,0,64),40)
    def fly(o,t,t0,tg):
        q=t-t0
        if q<0: v=1+q/.4; o.location=lp((tg[0]+7,-60,tg[2]-12),tg,v) if v>0 else (0,0,-99)
        else: o.location=(tg[0]-7*q,tg[1]-14*q,tg[2]+9*q-32*q*q)
        o.rotation_euler=(t*7,t*4,0)
    def u_(t,u):
        fly(ro,t,.45,(0,-8.4,71.5)); fly(ca,t,1.5,(0,-12.5,63.2)); pf(t-.45); q=t-1.5; ca.scale=(1 if q<0 else .001,)*3
        for b,x,z,s in lv: b.location=(x*9*q*2,-13-6*q,63+z*13*q-26*q*q) if q>0 else (0,0,-99); b.rotation_euler=(q*9*s,q*7*x,0)
        im=.12*max(0,1-abs(t-.52)*7)+.1*max(0,1-abs(t-1.57)*7); g['look'](0,.05-im); idle(k,t); arms(k,1.5+.2*sin(16*t)); c(t,u,.35*im/.12 if im>0 else 0)
    return u_
@shot(75.3,'znov')
def f(): return palmsquare(((12,-22,13),(0,12,7),(9,-24,11),(0,13,13),25),'again',DUSK)
@shot(77.5,'strybnuv')
def f():
    town(DUSK,.4); g=G((0,58,0),0,1.05,handsc=1.5,curl=.03,look=(0,.36)); k=P(0,-9,0,0,face='open',**KID); c=C((11,-15,12),(-1,7,6),(7,-10,10.5),(-1,8,7.6),28)
    def u_(t,u):
        reach(g,0,(-1,10,2.2),(0,0,0)); v=seg(t,.1,.75); pos(k,3-4*v,-7+15.5*v,4.4*v+4*sin(pi*v),0 if v>=1 else pi*(1-v)); idle(k,t)
        if v>=1: talk(k,t); arms(k,2.5+.45*sin(10*t),2.2-.5*sin(9*t),.35); k['e'].location.z=4.4+abs(sin(8*t))*.35
        c(t,u)
    return u_
@shot(80.8,'mowchat')
def f():
    town(gap=0,r=34,n=11); fo=[F_(i,x,y,0,.1,'sad') for i,(x,y) in enumerate(((-7,0),(-4.4,1.6),(-2.2,0),(2.4,0),(4.7,1.6),(7.1,0)))]+[P(0,1.4,0,0,face='sad',**CHEF)]; e=empty((9,-4,1)); tw=mat((.45,.3,.12),.9); 
    for i in range(16): o=torus((0,0,0),.95,.05,tw,e,20,5); o.rotation_euler=(R.uniform(0,3),R.uniform(0,3),0)
    c=C((0,-20,4.6),(0,0,4.5),(0,-18.5,4.6),(0,0,4.5),30)
    def u_(t,u): e.location=(9-15*u,-4,1+abs(sin(t*6))*.7); e.rotation_euler.y=-t*6; [setattr(q,'scale',(1,1,.1 if .55<t<.67 else 1)) for p in fo for q in p['eyes']]; c(t,u)
    return u_
def eggwell(cams,mode):
    town(DUSK,gap=0,r=34,n=11); well((0,0,0)); st=M['st']; [bpy.data.objects.remove(o) for o in list(bpy.data.objects) if o.type=='MESH' and o.data.materials and o.data.materials[0]==st]; s=rise(26,(0,-.5,3),1.2,7,sp=1.8,sz=(.5,.9)); b=rise(14,(0,0,2.6),1.3,1,LAVA(),sp=.8,sz=(.1,.28)); gr=P(3.4,-1.9,0,-1.15,face='sad' if mode=='in' else 'open',**GR); eg=ball((0,0,0),(.45,.45,.6),mat((.97,.94,.88),.35,.05)); fr=empty((0,0,-50)); 
    for i in range(9): a=i/9*2*pi; ball((cos(a)*1.0,sin(a)*1.0,0),(.95,.95,.16),mat((.97,.96,.92),.3,.1),fr,seg=20)
    ball((0,0,0),(1.4,1.4,.2),mat((.97,.96,.92),.3,.1),fr); ball((0,0,.25),(.75,.75,.45),mat((1,.55,.02),.15,0,emit=.25),fr); fo=[F_(i,x,4.8,-.05*x,.2,'open') for i,x in enumerate((-7.8,-5.2,6.4))]; pf=puffs(14,(0,0,3.4),1.6,1.2); c=C(*cams)
    def u_(t,u):
        s(t); b(t); idle(gr,t); [idle(p,t) for p in fo]
        if mode=='in': v=ez(seg(t,.9,1.9)); arms(gr,.3,1.35+.35*(1-v)); eg.location=(1.0-.4*v,-1.2+.3*v,5.5-3.6*v**2); eg.scale=(.45,.45,.6)
        else:
            eg.location=(0,0,-50); q=t-.12; pf(q); arms(gr,2.2+.2*sin(16*t))
            if q>0: fr.location=(-.4*q,-1.6*q,3+15.5*q-7.6*q*q); fr.rotation_euler=(1.0+.45*sin(q*5),.3*sin(q*4),q*4); 
            [arms(p,2.3) for p in fo]
        c(t,u,.08*(mode=='out' and t<.7))
    return u_
@shot(82.0,'yaitse')
def f(): return eggwell(((2.4,-14,6.2),(1.2,0,4.8),(1.9,-11.5,6.4),(1.7,0,4.5),30),'in')
@shot(84.4,'yaeshnia')
def f(): return eggwell(((1,-19,4.6),(.2,0,6.8),(0,-20,4),(0,0,8.4),28),'out')
def crowdpalm(cams,mode,sky=DUSK):
    if mode=='up': reset(**SOFT); mountains(330); ground((.9,.88,.95),z=-60); cs=[cloud(R.uniform(-110,110),R.uniform(70,200),R.uniform(10,70)) for _ in range(16)]
    else: town(sky,.4); cs=[]
    B0=(0,58,-20 if mode=='up' else 0); g=G(B0,0,1.05,handsc=1.7,curl=.03,look=(0,.36)); sc=.62; X=[(-4.6,2),(-2.6,3.6),(-.6,2.6),(1.6,3.8),(3.6,2.4),(5,4),(-3.6,-.6),(-1.4,-1),(.8,-.6),(3.0,-1),(-5.4,-2.6),(5.2,-.4)]; fo=[F_(i,x,y,-.05*x,.2,'open',sc=sc) for i,(x,y) in enumerate(X)]; sp=[P(-2.6,-3.6,0,0,face='open',sc=sc,**KID),P(0,-3.8,0,0,face='open',sc=sc,**GR),P(2.5,-3.6,0,0,sc=sc,face='open',**CHEF)]; m=P(0,0,0,0,face='open',sc=sc if mode!='mer' else 1,**STATUE); al=fo+sp; XY=X+[(-2.6,-3.6),(0,-3.8),(2.5,-3.6)]; c=C(*cams)
    def u_(t,u):
        z=2.6 if mode!='up' else 6+34*ez(u); H=(-1,10 if mode!='up' else 14,z); reach(g,0,H,(0,0,0)); g['look'](.05*sin(2*t),.36)
        for i,(p,(x,y)) in enumerate(zip(al,XY)):
            v=1 if mode!='all' else seg(t,.04*i,.04*i+.45); idle(p,t); pos(p,H[0]+x*(1+(1-v)*1.6),H[1]+y-(1-v)*13,H[2]+(2.45 if abs(x)<4 and y>-3 else 2.0)*v+5*sin(pi*v)); arms(p,2.6+.3*sin(11*t+i),2.6-.3*sin(11*t+i),.2) if v<1 or i%2 or mode=='up' else arms(p,.4)
        if mode=='mer': 
            a=seg(t,0,1.5); walk(m,t,(-15,-15),(2,-14),1.5,3.2) if a<1 else None; v=seg(t,1.5,2.0)
            if a>=1: pos(m,2-3*v,-14+16*v,4.8*v+5*sin(pi*v)); arms(m,2.7 if v<1 else .3,2.6); m['legs'][0].rotation_euler.x=0; m['legs'][1].rotation_euler.x=0; m['e'].rotation_euler=(0,0,.4*(1-v))
        else: pos(m,H[0]+.4,H[1]+1,H[2]+2.5 if mode=='up' or t>1 else H[2]+2.5+16*(1-ez(t))); arms(m,.3,2.4); m['e'].scale=(.62,)*3
        for q in cs: q.location.z-=.35
        c(t,u)
    return u_
@shot(86.3,'vsi')
def f(): return crowdpalm(((13,-15,17),(-1,8,4),(9,-13,14),(-1,8,5),29),'all')
@shot(88.2,'merbizhyt')
def f(): return crowdpalm(((3,-34,6),(-4,-10,5),(9,-27,12),(0,2,6),28),'mer')
@shot(90.8,'pidniav')
def f(): return crowdpalm(((11,-16,19),(-1,14,10),(9,-17,50),(-1,16,45),29),'up')
@shot(92.4,'vybuh')
def f():
    reset(**(FIRE|dict(D=1100,d0=150))); green(); hills((.07,.06,.03),y=210); v=volc((40,300,0),1.3,110); g=G((-15,95,0),0,1.0,handsc=1.5,look=(.15,.3),curl=.16); fo=[F_(i,0,0,0,2.6,'open',sc=.7) for i in range(6)]; c=C((8,-30,56),(8,95,56),(8,-48,58),(6,95,60),25)
    def u_(t,u):
        b=gwalk(g,t,1.6,.6); y=95-24*u; g['e'].location=(-15,y,b*3); g['base']=(-15,y,b*3); H=(-13,y-34,40+b*3); reach(g,0,H,(0,0,0)); g['look'](.15,.3)
        for i,p in enumerate(fo): pos(p,H[0]-4+(i%3)*3.6,H[1]-2+3.4*(i//3),H[2]+2.3); arms(p,2.6+.3*sin(12*t+i))
        v(t+.05,1); c(t,u,.35*max(.2,1-t))
    return u_
@shot(94.0,'novemisce')
def f():
    c=street(((0,-32,12),(0,12,10),(0,-23,5.6),(0,10,9.6),27)); g=G((0,120,0),0,1,look=(0,.25),armL=(17,-24,58),handL=(-1.45,0,0),curl=.08); k=P(-1.3,-3.5,0,.3,face='open',**KID); d=P(1.6,-3,0,-.2,**DED); fo=[F_(i,x,y,0,.2,'open') for i,(x,y) in enumerate(((-3.4,6),(3.2,7),(-1,13),(1.8,18)))]
    for i in range(4):
        y=16+i*13
        for j in range(15): t=j/14; x=-10+20*t; z=12.5-4*sin(t*pi)*.55; mesh([(x-.45,y,z),(x+.45,y,z),(x,y,z-1.25)],[(0,1,2)],mat([(.85,.08,.06),(.95,.65,.06),(.08,.3,.7),(.1,.5,.2)][j%4],.8,.1))
    def u_(t,u): idle(k,t); idle(d,t); arms(k,.3,2.5+.3*sin(9*t)); arms(d,.4,1.4); g['hands'][1].rotation_euler=(-1.45,.35*sin(6*t),0); [cheer(p,t) for p in fo]; c(t,u)
    return u_
def finalset(cams,ppl=True):
    reset(**(DAY|dict(sunrot=(.8,.15,-.5),D=560))); green(); mountains(330); hills(); grass(-22,22,-20,10,46000); house((0,12,0),0,w=12,h=11,sign_='babushka'); house((-14,16,0),.1,WALL[1],ROOF[1]); house((14,16,0),-.1,WALL[3],ROOF[0]); g=G((0,88,0),0,1,look=(0,.3),armL=(17,-24,58),handL=(-1.45,0,0),curl=.08)
    for i in range(22):
        for s in(-1,1):
            x=s*(6.5+i*.62)
            if abs(x)<20: box((x,5,1.1),(.42,.16,2.2),mat(W,.7,.3,4),bev=.07)
    for s in(-1,1): [box((s*13.3,5.12,z),(13.8,.12,.22),mat(W,.7,.3,4),bev=.04) for z in(.8,1.6)]
    for i in range(50): x,y=R.uniform(-13,13),R.uniform(-13,4); (abs(x)>4.7 or y<-5) and flower(x,y,[(.9,.05,.15),(1,.6,.05),(.95,.95,.95),(.4,.1,.8),(.95,.35,.6)][i%5],R.uniform(.8,1.25))
    tree(-12,8,1.15); tree(11.5,9,1); return g,C(*cams)
@shot(96.1,'imya')
def f():
    g,c=finalset(((1.5,-14,6),(0,7,7.6),(.4,-7,7.6),(0,7,8.4),33)); k=P(-3.6,2,0,2.7,face='happy',**KID)
    def u_(t,u): idle(k,t); arms(k,.2,2.4); g['hands'][1].rotation_euler=(-1.45,.35*sin(6*t),0); c(t,u)
    return u_
@shot(97.0,'buduvaly')
def f():
    newtown(sg=False); wd=mat((.45,.24,.09),.8,.6,2.2,'wood'); st=mat((.33,.29,.25),.9,.9,1.3); box((0,5,.5),(12,6,1),st)
    for x in(-5.4,-1.8,1.8,5.4): box((x,2.4,4.6),(.45,.45,7.6),wd); box((x,7.4,4.6),(.45,.45,7.6),wd)
    for z in(4.4,8.3): box((0,2.35,z),(11.6,.4,.45),wd); box((0,7.4,z),(11.6,.4,.45),wd)
    for s in(-1,1): [box((s*2.9,y,10.3),(7.4,.4,.45),wd,rot=(0,s*.65,0)) for y in(2.4,5,7.4)]
    [box((-7.9+R.uniform(-.2,.2),-1.6,.3+i*.36),(3.6,1,.32),wd,rot=(0,0,R.uniform(-.1,.1))) for i in range(5)]; hm=[]; fo=[]
    for i,(x,y,z,q) in enumerate(((-3.6,.6,0,0),(0,.6,0,1),(3.7,.6,0,3),(-1.8,5,8.4,4),(2.4,5,8.4,2))): p=P(x,y,z,pi if z==0 else 0,face='open',**PEOPLE[q]); fo.append(p); a=p['arms'][1]; box((0,-.5,-1.7),(.18,1.9,.18),wd,a); box((0,-1.4,-1.7),(.4,.5,1.0),mat((.25,.26,.28),.3,.1),a)
    c=C((-8,-22,6),(0,3,6.2),(4,-21,6.6),(0,3,6.4),29)
    def u_(t,u): [(idle(p,t),arms(p,.4,1.5+.7*sin(14*t+i*1.7))) for i,p in enumerate(fo)]; c(t,u)
    return u_
@shot(98.9,'obniav')
def f():
    g,c=finalset(((1.2,-14,5),(0,0,5),(.2,-10.5,5),(0,0,5),31)); d=P(-3.4,0,0,1.0,**DED); b=P(2.7,0,0,-1.0,face='happy',**GR); T=[tears(d),tears(b)]
    def u_(t,u): v=ez(t/.5); idle(d,t); idle(b,t); pos(d,-3.4+1.85*v,0,0,1.0+.3*v); pos(b,2.7-1.35*v,-.1,0,-1-.3*v); arms(d,1.5*v,1.5*v,-.1); arms(b,1.5*v,1.5*v,-.1); d['e'].rotation_euler.y=.05*sin(4*t); b['e'].rotation_euler.y=.05*sin(4*t); [f(t) for f in T]; c(t,u)
    return u_
@shot(100.3,'plachut')
def f():
    g,c=finalset(((0,-17,4.6),(0,0,4.8),(0,-15,4.6),(0,0,4.8),30)); fo=[F_(i,x,y,-.03*x,.2,'open') for i,(x,y) in enumerate(((-6.6,1),(-4.2,3),(4.2,3),(6.6,1),(0,3.6)))]+[P(-2.2,0,0,0,face='open',**KID),P(2.2,0,0,0,face='open',**CHEF)]; T=[tears(p) for p in fo]
    def u_(t,u): [(idle(p,t),talk(p,t+p['ph']),arms(p,1.9+.2*sin(9*t+p['ph']),.3)) for p in fo]; [f(t) for f in T]; c(t,u)
    return u_
@shot(101.1,'velplache')
def f():
    reset(**SOFT); mountains(330); hills(); g=G((0,0,0),0,1,look=(0,.03)); m=mat((.1,.5,1),.05,0,emit=.25); B=[(ball((0,0,-99),(.7,.55,1.0),m,g['head'],seg=20),s,k/3) for s in(-1,1) for k in range(3)]; c=C((2,-60,63),(0,0,63),(.5,-50,64),(0,0,64),40)
    def u_(t,u):
        for b,s,k in B: v=(k+t*1.2)%1; b.location=(s*(3.6+2.6*v),-7.3+1.2*v,8.0-7*v)
        g['look'](.06*sin(5*t),.03+.03*sin(9*t)); c(t,u)
    return u_
def grfin(cams,mode):
    g,c=finalset(cams); b=P(0,-1,0,0,face='open',**GR); eg=ball((0,-.55,-2.05),(.42,.42,.58),mat((.97,.94,.88),.35,.05),b['arms'][1]); k=P(-4.6,1.4,0,.3,face='happy',**KID); d=P(4.7,1.4,0,-.3,**DED)
    def u_(t,u):
        for p in(b,k,d): idle(p,t)
        if mode=='look': b['head'].rotation_euler.z=.75*sin(t*3.2); b['e'].rotation_euler.z=.25*sin(t*3.2); b['mouth'].scale=(.1,.05,.04); arms(b,.2,1.3)
        else:
            (talk(b,t) if t<1.5 else setattr(b['mouth'],'scale',(.12,.05,.04))); arms(b,.7+.4*sin(6*t),1.75+.12*sin(7*t),.25); w=ez((t-1.6)/.25); k['head'].rotation_euler=(0,0,.9*w); d['head'].rotation_euler=(0,0,-.9*w)
            if t>1.6: b['head'].rotation_euler=(0,.14*w,0); g['look'](0,.3+.05*sin(3*t))
        g['hands'][1].rotation_euler=(-1.45,.35*sin(6*t),0); c(t,u)
    return u_
@shot(102.1,'babusia')
def f(): return grfin(((0,-19,4.6),(0,2,7.4),(0,-15.5,4.6),(0,2,6.6),28),'look')
@shot(104.2,'kinets')
def f(): return grfin(((.3,-12.5,5),(0,0,5.6),(0,-9.6,5.1),(0,0,5.7),28),'talk')
END=107.6
if __name__=='__main__':
    import os,time
    W2,spp,fps=int(sys.argv[2]),int(sys.argv[3]),float(sys.argv[4]); out=sys.argv[5]; sel=sys.argv[6]; one=len(sys.argv)>7
    names=[n for _,n,_ in SH]; assert len(set(names))==len(names)
    i=names.index(sel); t0=SH[i][0]; t1=SH[i+1][0] if i+1<len(SH) else END; f0=math.ceil(t0*fps-1e-6); f1=math.ceil(t1*fps-1e-6); fr=[n for n in range(f0,f1)]
    if one: fr=[f0+int((f1-f0-1)*float(x)) for x in sys.argv[7].split(',')]
    todo=[n for n in fr if one or not os.path.exists(f'{out}/{n:05d}.png')]
    if todo:
        a=time.time(); U=SH[i][2](); s=setup(W2,W2*16//9,spp); s.render.threads_mode='FIXED'; s.render.threads=int(os.environ.get('TH','2')); b=time.time()
        for n in todo:
            t=n/fps-t0; U(t,t/(t1-t0)); s.render.filepath=(f'{out}/{sel}_{n:05d}.png' if one else f'{out}/tmp_{sel}.png'); bpy.ops.render.render(write_still=True)
            if not one: os.replace(s.render.filepath,f'{out}/{n:05d}.png')
        print('OK',sel,len(todo),'build',round(b-a,1),'per frame',round((time.time()-b)/len(todo),2),flush=True)
