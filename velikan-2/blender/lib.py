import bpy,math,random,glob
from mathutils import Vector as V
R=random.Random(4); M={}; RIG={}
HZ={'c':(.7,.8,1),'d0':60,'D':400}; SG=''
FONT=next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if glob.glob(p)),None)
def reset(*a,**k):
    TP.clear(); RIG.clear(); return reset_(*a,**k)
def reset_(sky=(.35,.6,1),sky2=(.95,.75,.6),strength=.8,sun=4,sunrot=(.8,.25,-.6),suncol=(1,.9,.75),haze=None,D=420,d0=50):
    HZ.update(c=haze or sky2,d0=d0,D=D,s=strength)
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear()
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    t=w.node_tree; t.nodes.clear(); N=t.nodes.new
    g=N('ShaderNodeTexCoord'); x=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); b=N('ShaderNodeBackground'); o=N('ShaderNodeOutputWorld')
    t.links.new(g.outputs['Generated'],x.inputs[0]); t.links.new(x.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],b.inputs[0]); t.links.new(b.outputs[0],o.inputs[0])
    r.color_ramp.elements[0].color=(*sky2,1); r.color_ramp.elements[1].color=(*sky,1); r.color_ramp.elements[1].position=.55; b.inputs[1].default_value=strength
    bpy.ops.object.light_add(type='SUN',rotation=sunrot); l=bpy.context.object.data; l.energy=sun; l.angle=.03; l.color=suncol
def haze(m):
    t=m.node_tree; N=t.nodes.new; L=t.links.new; out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket
    cd=N('ShaderNodeCameraData'); mr=N('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=HZ['d0']; mr.inputs['From Max'].default_value=HZ['d0']+HZ['D']; mr.inputs['To Max'].default_value=.88; mr.interpolation_type='SMOOTHSTEP'; L(cd.outputs['View Distance'],mr.inputs['Value'])
    em=N('ShaderNodeEmission'); em.inputs[0].default_value=(*HZ['c'],1); em.inputs[1].default_value=HZ['s']; mx=N('ShaderNodeMixShader'); L(mr.outputs[0],mx.inputs[0]); L(src,mx.inputs[1]); L(em.outputs[0],mx.inputs[2]); L(mx.outputs[0],out.inputs[0])
def mat(c,rough=.65,bump=.15,scale=6,kind=None,c2=None,emit=0):
    k=(c,rough,bump,scale,kind,c2,emit)
    if k in M: return M[k]
    m=bpy.data.materials.new('m'); m.use_nodes=True; t=m.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); N=t.nodes.new; L=t.links.new
    b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=rough
    if emit: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=emit
    tc=N('ShaderNodeTexCoord'); n=N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale; L(tc.outputs['Object'],n.inputs['Vector'])
    h=n.outputs[0]
    if kind=='stripe':
        a=N('ShaderNodeSeparateXYZ'); L(tc.outputs['Object'],a.inputs[0]); at=N('ShaderNodeMath'); at.operation='ARCTAN2'; L(a.outputs[0],at.inputs[0]); L(a.outputs[1],at.inputs[1])
        mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=17; L(at.outputs[0],mu.inputs[0]); si=N('ShaderNodeMath'); si.operation='SINE'; L(mu.outputs[0],si.inputs[0])
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.6; r.color_ramp.elements[1].position=.7; L(si.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if kind=='stone':
        v=N('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; L(tc.outputs['Object'],v.inputs['Vector'])
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c2,1); r.color_ramp.elements[1].color=(*c,1); r.color_ramp.elements[0].position=.03; r.color_ramp.elements[1].position=.09; L(v.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color']); h=r.outputs[0]
    if kind=='cobble':
        v=N('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=scale; v2=N('ShaderNodeTexVoronoi'); v2.inputs['Scale'].default_value=scale
        for q in(v,v2): L(tc.outputs['Object'],q.inputs['Vector']); q.inputs['Randomness'].default_value=.75
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.02; r.color_ramp.elements[1].position=.13; r.color_ramp.interpolation='EASE'; L(v.outputs[0],r.inputs[0])
        sp=N('ShaderNodeSeparateColor'); L(v2.outputs['Color'],sp.inputs[0]); cr=N('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*[a*.55 for a in c],1); cr.color_ramp.elements[1].color=(*[min(1,a*1.45) for a in c],1); L(sp.outputs[0],cr.inputs[0])
        mx=N('ShaderNodeMix'); mx.data_type='RGBA'; L(r.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*c2,1); L(cr.outputs[0],mx.inputs[7]); L(mx.outputs[2],b.inputs['Base Color'])
        n.inputs['Scale'].default_value=scale*9; n.inputs['Detail'].default_value=6; ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(n.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.18; L(r.outputs[0],ad.inputs[2]); h=ad.outputs[0]
    if kind=='knit' or kind=='stripe':
        wv=N('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.inputs['Scale'].default_value=scale*(1 if kind=='knit' else 2.2); wv.inputs['Distortion'].default_value=1.2; L(tc.outputs['Object'],wv.inputs['Vector']); n.inputs['Detail'].default_value=8; ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(wv.outputs[1],ad.inputs[0]); ad.inputs[1].default_value=.55 if kind=='knit' else .06; L(n.outputs[0],ad.inputs[2]); h=ad.outputs[0]
        if kind=='knit':
            r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[a*.45 for a in c],1); r.color_ramp.elements[1].color=(*c,1); r.color_ramp.elements[1].position=.6; L(wv.outputs[1],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if kind=='clay':
        n.inputs['Detail'].default_value=3; n.inputs['Distortion'].default_value=1.1; n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*9; n2.inputs['Detail'].default_value=5; L(tc.outputs['Object'],n2.inputs['Vector']); ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(n2.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.22; L(n.outputs[0],ad.inputs[2]); h=ad.outputs[0]
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[a*.72 for a in c],1); r.color_ramp.elements[1].color=(*[min(1,a*1.12) for a in c],1); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[1].position=.62; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if kind=='wood':
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(6,6,.5); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); n.inputs['Detail'].default_value=8
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[a*.4 for a in c],1); r.color_ramp.elements[1].color=(*[min(1,a*1.35) for a in c],1); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if kind=='skin':
        n.inputs['Detail'].default_value=5; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.53; r.color_ramp.elements[1].position=.585; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
        v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale*9; L(tc.outputs['Object'],v.inputs['Vector']); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*4; n2.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n2.inputs['Vector']); ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(v.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.35; L(n2.outputs[0],ad.inputs[2]); h=ad.outputs[0]
    if kind=='mottle':
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.62; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if bump:
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value={'cobble':.5,'skin':.25,'stripe':.35,'knit':.22,'clay':.16}.get(kind,.1); L(h,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    haze(m); M[k]=m; return m
def fin(o,m,par=None,smooth=True):
    if m: o.data.materials.append(m)
    if smooth and o.type=='MESH':
        for p in o.data.polygons: p.use_smooth=True
    if par: o.parent=par
    return o
def empty(loc=(0,0,0),rz=0,sc=1,par=None):
    e=bpy.data.objects.new('e',None); bpy.context.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rz); e.scale=(sc,)*3
    if par: e.parent=par
    return e
import bmesh
from mathutils import Matrix
TP={}
def _tpl(key,fn,smooth):
    if key not in TP:
        b=bmesh.new(); fn(b); me=bpy.data.meshes.new('t'); b.to_mesh(me); b.free()
        for p in me.polygons: p.use_smooth=smooth(p)
        TP[key]=me
    return TP[key]
def _inst(me,m,loc,rot,scale,par):
    k=(me.name,m.name if m else None)
    if m:
        if k not in TP: c=me.copy(); c.materials.append(m); TP[k]=c
        me=TP[k]
    o=bpy.data.objects.new('o',me); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=scale
    if par: o.parent=par
    return o
def box(loc,size,m,par=None,rot=(0,0,0),bev=.12):
    size=tuple(round(a,3) for a in size); w=min(bev,min(size)*.45)
    def f(b):
        bmesh.ops.create_cube(b,size=1,matrix=Matrix.Diagonal((*size,1)))
        if bev: bmesh.ops.bevel(b,geom=b.edges[:],offset=w,segments=2,affect='EDGES',profile=.5)
    return _inst(_tpl(('b',size,w if bev else 0),f,lambda p:bool(bev)),m,loc,rot,(1,1,1),par)
def ball(loc,size,m,par=None,rot=(0,0,0),seg=32):
    me=_tpl(('s',seg),lambda b:bmesh.ops.create_uvsphere(b,u_segments=seg,v_segments=seg//2,radius=1),lambda p:True)
    return _inst(me,m,loc,rot,size if hasattr(size,'__len__') else (size,)*3,par)
def cyl(loc,r,h,m,par=None,rot=(0,0,0),r2=None,seg=32,bev=0):
    r2=r if r2 is None else r2
    def f(b):
        bmesh.ops.create_cone(b,cap_ends=True,segments=seg,radius1=r,radius2=max(r2,.001),depth=h)
        if bev: bmesh.ops.bevel(b,geom=[e for e in b.edges if any(len(q.verts)>4 for q in e.link_faces)],offset=min(bev,h*.45,r*.45),segments=3,affect='EDGES',profile=.5)
    return _inst(_tpl(('c',round(r,3),round(h,3),round(r2,3),seg,bev),f,lambda p:len(p.vertices)<=4),m,loc,rot,(1,1,1),par)
def tube(pts,rad,m,par=None,res=8):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=res; c.use_fill_caps=True; sp=c.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=min(4,len(pts))
    rad=rad if hasattr(rad,'__len__') else [rad]*len(pts)
    for p,q,r in zip(sp.points,pts,rad): p.co=(*q,1); p.radius=r
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); return fin(o,m,par)
def text(s,loc,size,m,par=None,rot=(math.pi/2,0,0),ext=.04):
    c=bpy.data.curves.new('x','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'
    if FONT: c.font=bpy.data.fonts.load(FONT,check_existing=True)
    o=bpy.data.objects.new('x',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return fin(o,m,par)
def sign(name,loc,w,par=None,rz=0,tilt=0,depth=.3):
    im=bpy.data.images.load(SG+'/signs/'+name+'.png',check_existing=True); h=w*im.size[1]/im.size[0]; e=empty(loc,rz,1,par); e.rotation_euler=(0,tilt,rz)
    def m(dark):
        k=('sg',name,dark)
        if k in M: return M[k]
        x=bpy.data.materials.new(name); x.use_nodes=True; t=x.node_tree; b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED'); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; b.inputs['Roughness'].default_value=.5
        t.links.new(i.outputs[1],b.inputs['Alpha'])
        if dark: b.inputs['Base Color'].default_value=(.07,.03,.015,1)
        else: t.links.new(i.outputs[0],b.inputs['Base Color']); t.links.new(i.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.12
        haze(x); M[k]=x; return x
    for j in range(7):
        me=bpy.data.meshes.new('s'); y=depth*j/6; me.from_pydata([(-w/2,y,-h/2),(w/2,y,-h/2),(w/2,y,h/2),(-w/2,y,h/2)],[],[(0,1,2,3)]); u=me.uv_layers.new()
        for q,uv in zip(u.data,((0,0),(1,0),(1,1),(0,1))): q.uv=uv
        o=bpy.data.objects.new('s',me); bpy.context.collection.objects.link(o); fin(o,m(j>0),e,False)
    return e
def post(name,x,y,w,z=4.6,rz=0):
    wd=mat((.24,.1,.04),.8,.5,3,'wood'); box((x,y+.35,z/2),(.4,.4,z),wd); return sign(name,(x,y,z+w*.2),w,rz=rz,tilt=R.uniform(-.05,.05))
def mesh(vs,fs,m,smooth=False):
    me=bpy.data.meshes.new('m'); me.from_pydata(vs,[],fs); o=bpy.data.objects.new('m',me); bpy.context.collection.objects.link(o); return fin(o,m,None,smooth)
def grass(x0,x1,y0,y1,n=45000,hh=.42):
    for c in((.045,.2,.02),(.1,.3,.03),(.03,.13,.015)):
        vs=[];fs=[]
        for i in range(n//3):
            x,y=R.uniform(x0,x1),y0+(y1-y0)*R.random()**1.5; a=R.uniform(0,6.28); h=hh*R.uniform(.5,1.3); dx,dy=math.cos(a)*.05,math.sin(a)*.05; k=len(vs); lx,ly=R.uniform(-.2,.2),R.uniform(-.2,.2)
            vs+=[(x-dx,y-dy,0),(x+dx,y+dy,0),(x+lx*.4+dx*.6,y+ly*.4+dy*.6,h*.6),(x+lx*.4-dx*.6,y+ly*.4-dy*.6,h*.6),(x+lx,y+ly,h)]; fs+=[(k,k+1,k+2,k+3),(k+3,k+2,k+4)]
        mesh(vs,fs,mat(c,.6,0))
def flower(x,y,c,s=1):
    e=empty((x,y,0),R.uniform(0,6),s); g=mat((.04,.22,.03),.6); cyl((0,0,.4),.045,.8,g,e,seg=8)
    for k in(-1,1): ball((k*.2,0,.25),(.22,.07,.05),g,e,rot=(0,-k*.5,0),seg=8)
    for i in range(6): a=i*math.tau/6; ball((math.sin(a)*.17,math.cos(a)*.17-.04,.86),(.13,.13,.06),mat(c,.5,0),e,rot=(.3,0,0),seg=8)
    ball((0,-.04,.9),.1,mat((1,.65,.05),.5,0),e,seg=8)
def lamp(x,y):
    k=mat((.025,.03,.035),.35,.1); cyl((x,y,.3),.45,.6,k,bev=.1); cyl((x,y,3.6),.13,6.4,k); cyl((x,y,7.5),.35,1.3,mat((1,.75,.35),emit=5),r2=.5,seg=6); cyl((x,y,8.45),.75,.7,k,r2=.08,seg=6); cyl((x,y,6.85),.42,.16,k,seg=6)
def mountains(y=420,snow=True):
    for i in range(9):
        cx=-330+i*82+R.uniform(-20,20); H=R.uniform(95,190); n=30; q=16; vs=[]; fs=[]
        for j in range(q+1):
            for k in range(n):
                a=k/n*math.tau; t=j/q; rr=(1-t)**1.15*H*.8*(1+.22*math.sin(a*3+i)+.12*math.sin(a*7+j*.8)+R.uniform(-.05,.05)); vs.append((cx+math.sin(a)*rr,y+math.cos(a)*rr,t*H-6))
        for j in range(q):
            for k in range(n): fs.append((j*n+k,j*n+(k+1)%n,(j+1)*n+(k+1)%n,(j+1)*n+k))
        o=mesh(vs,fs,mat((.16,.17,.2),.95,.8,.08)); o.data.materials.append(mat((.92,.94,1),.7,.3,.1))
        if snow:
            for p in o.data.polygons:
                if p.center.z>H*(.56+.09*math.sin(p.center.x*.3)): p.material_index=1
def tree(x,y,s=1):
    cyl((x,y,1.6*s),.45*s,3.4*s,mat((.18,.08,.035),.9,.5,3,'wood'),r2=.3*s)
    for i in range(9): ball((x+R.uniform(-1.6,1.6)*s,y+R.uniform(-1.3,1.3)*s,(4.6+R.uniform(-1,1.9))*s),R.uniform(1.1,1.7)*s,mat([(.07,.24,.04),(.1,.3,.05)][i%2],.9,1,2.5),seg=20)
SK=(.86,.6,.42); K=(.02,.015,.015); W=(.92,.92,.9)
def lock(p0,p1,p2,w,th,m,par=None,N=(0,-1,0),base=.6,n=9,k=8):
    """flattened tapered strand along a bezier; N = facing normal"""
    p0,p1,p2,N=V(p0),V(p1),V(p2),V(N); vs=[]; fs=[]
    for i in range(n+1):
        t=i/n; c=p0*(1-t)**2+p1*2*t*(1-t)+p2*t*t; T=((p1-p0)*(1-t)+(p2-p1)*t); T.normalize(); X=T.cross(N)
        if X.length<.05: X=T.cross(V((.3,.2,1)))
        X.normalize(); Y=X.cross(T); f=(base+(1-base)*math.sin(min(t/.4,1)*math.pi/2)) if t<.4 else max(.02,(1-((t-.4)/.6)**2.1))
        for q in range(k): a=q/k*math.tau; vs.append(c+X*math.cos(a)*w*f+Y*math.sin(a)*th*f)
    for i in range(n):
        for q in range(k): fs.append((i*k+q,i*k+(q+1)%k,(i+1)*k+(q+1)%k,(i+1)*k+q))
    fs+=[tuple(range(k))[::-1],tuple(n*k+q for q in range(k))]
    o=mesh(vs,fs,m,True); o.parent=par; return o
def locks(L,m,par): # merge many strands into one mesh
    vs=[];fs=[]
    for a in L:
        o=lock(*a[0],m=None,**a[1]); k=len(vs); vs+=[tuple(v.co) for v in o.data.vertices]; fs+=[tuple(q+k for q in p.vertices) for p in o.data.polygons]; me=o.data; bpy.data.objects.remove(o); bpy.data.meshes.remove(me)
    o=mesh(vs,fs,m,True); o.parent=par; return o
def person(loc,rz=0,shirt=(.05,.28,.75),pants=(.1,.06,.04),skin=SK,hair=(.65,.16,.03),style='messy',arms=(0,0),face='happy',extra=None,sc=1,cheap=False,trim=(.86,.78,.6),belly=False,hatc=None,vest=False,out=(.1,.1),shoe=(.16,.055,.025)):
    e=empty(loc,rz,sc); c=mat(shirt,.62,.3,2.4,'clay'); s=mat(skin,.5,.18,5,'clay'); p=mat(pants,.7,.28,3,'clay'); h=mat(hair,.42,.25,6); tr=mat(trim,.7,.4,5,'clay'); wh=mat((.88,.87,.83),.6); sh=mat(shoe,.5,.15,5); k=mat(K,.12,0)
    rg=RIG[e.name]=dict(e=e,legs=[],arms=[],a0=arms,eyes=[],mouth=None,base=tuple(loc),rz=rz,sc=sc,ph=R.uniform(0,6))
    for x in(-.505,.505):
        lg=empty((x,0,2),0,1,e); rg['legs'].append(lg)
        box((0,0,-.72),(.99,1.0,1.5),p,lg,bev=.05); box((0,-.06,-1.62),(1.02,1.16,.42),sh,lg,bev=.07); box((0,-.07,-1.89),(1.07,1.24,.2),wh,lg,bev=.04)
        for q in(0,1): box((0,-.42-q*.17,-1.4),(.52,.07,.045),wh,lg,bev=.015)
    box((0,0,3),(2.02,1.04,2),c,e,bev=.09)
    if belly: ball((0,-.36,2.85),(1.02,.86,.98),c,e)
    if vest: box((0,-.5,3.0),(.5,.1,1.95),tr,e,bev=.03); [cyl((.0,-.57,2.4+q*.4),.055,.06,wh,e,rot=(math.pi/2,0,0),seg=10) for q in range(4)]
    for sg,a,ou in((-1,arms[0],out[0]),(1,arms[1],out[1])):
        q=empty((sg*1.52,0,3.8),0,1,e); q.rotation_euler=(-a,-sg*ou,0); rg['arms'].append(q)
        box((0,0,-.42),(1,1.03,1.3),c,q,bev=.1); box((0,0,-1.12),(1.08,1.1,.2),tr,q,bev=.06); box((0,0,-1.5),(.93,.95,.62),s,q,bev=.17)
    hd=empty((0,0,4),0,1,e); rg['head']=hd; cyl((0,0,.7),.75,1.36,s,hd,bev=.24)
    F=lambda x,z,o=0:(x,-math.sqrt(max(.01,.75**2-x*x))-o,z)
    for g in(-1,1):
        x=g*.27; ey=empty((0,0,.74),0,1,hd); rg['eyes'].append(ey); FE=lambda x_,z_,o_:(F(x_,0,o_)[0],F(x_,0,o_)[1],z_-.74); ball(FE(x,.74,-.03),(.115,.06,.2),k,ey,rot=(0,0,g*.36),seg=20); ball(FE(x-.035,.83,.02),.045,mat(W,emit=1.6),ey,seg=8); ball(FE(x+.035,.66,.02),.025,mat(W,emit=1.6),ey,seg=8)
        t={'happy':.03,'sad':-.07,'fear':.09}.get(face,0); tube([F(g*.16,1.06+t,.01),F(g*.28,1.1+abs(t)*.3,.01),F(g*.43,1.05-t,.01)],[.02,.034,.012],mat(tuple(a*.45 for a in hair)),hd,3)
        for q in(0,1): tube([F(g*(.36),.84-q*.07,.0),F(g*(.43),.89-q*.07,.01)],[.016,.005],k,hd,2)
    if extra!='beard':
        if face=='happy': tube([F(-.2,.42,.005),F(-.1,.34,.01),F(.1,.34,.01),F(.2,.42,.005)],.024,k,hd,3)
        elif face=='fear': rg['mouth']=ball(F(0,.36,-.02),(.12,.05,.16),mat((.09,.005,.01),.3),hd,seg=20); ball(F(0,.29,.0),(.07,.045,.06),mat((.6,.1,.1),.4),hd,seg=12)
        elif face=='open': rg['mouth']=ball(F(0,.38,-.03),(.23,.06,.15),mat((.12,.005,.01),.3),hd,seg=20); box(F(0,.47,.0),(.32,.05,.06),wh,hd,bev=.02)
        else: tube([F(-.17,.36,.005),F(-.06,.42,.01),F(.06,.36,.01),F(.17,.41,.005)],.024,k,hd,3)
    # hair: grooved strands radiating from the crown
    n=22 if cheap else 38; L=[]; tidy=style in('bun','straw','hat','tall','chef'); hat=style in('straw','hat','tall','chef')
    ball((0,.05,1.12),(.78,.78,.42 if not hat else .1),h,hd)
    for lay in range(1 if cheap else 2):
        for i in range(n):
            a=(i+lay*.5)/n*math.tau+R.uniform(-.05,.05); f=math.cos(a); ze=(1.02 if f>.72 else .78 if f>.35 else .5 if f>-.2 else .15)+R.uniform(-.08,.06)+(lay*.12); r=(.76 if hat else .8)+lay*(.02 if hat else .05)+(0 if tidy else R.uniform(0,.12)); d=V((math.sin(a),-math.cos(a),0))
            ht=-.42 if hat else 0; L.append(((V((0,.05,1.5+lay*.07+ht))+d*.12,d*(r+(.02 if hat else .1))+V((0,0,1.6+lay*.05+ht)),d*r+V((R.uniform(-.09,.09)*(0 if tidy else 1),0,ze))),dict(w=.125 if not cheap else .19,th=.07,N=tuple(d+V((0,0,.5))),n=7,k=6,base=.5)))
    if style=='messy':
        for i in range(7): a=R.uniform(0,6.28); d=V((math.sin(a),-math.cos(a),0)); L.append(((d*.2+V((0,0,1.45)),d*.35+V((0,0,1.75)),d*.75+V((0,0,1.68+R.uniform(-.1,.12)))),dict(w=.13,th=.07,N=(0,0,1),n=6,k=6)))
    locks(L,h,hd)
    if style=='bun': ball((0,.22,1.78),.36,mat(tuple(a*.6 for a in hair),.5,.4,7),hd); bpy_t=torus((0,.2,1.55),.2,.06,mat((.45,.1,.55),.6),hd)
    if style=='straw':
        hc=mat(hatc or (.82,.56,.17),.75,.7,9,'knit'); cyl((0,0,1.27),1.36,.1,hc,hd,bev=.045,seg=48); ball((0,0,1.33),(.8,.8,.56),hc,hd); cyl((0,0,1.42),.815,.2,mat((.02,.32,.2),.6,.3,4),hd,bev=.03,seg=48)
        for q in(1.36,1.12): torus((0,0,1.33),q-.06,.03,hc,hd)
    if style=='hat':
        hc=mat(hatc or (.62,.07,.05),.85,.6,4,'knit'); cyl((0,0,1.26),1.1,.12,hc,hd,bev=.05,seg=40)
        for q in range(6): cyl((R.uniform(-.02,.02)+q*q*.006,0,1.42+q*.2),.76-q*.115,.24,hc,hd,r2=.68-q*.115,bev=.03,seg=28)
        torus((0,0,1.36),.74,.06,mat((.9,.6,.1),.6),hd)
    if style=='tall': hc=c; cyl((0,0,1.32),1.12,.12,hc,hd,bev=.04,seg=40); cyl((0,0,1.95),.78,1.2,hc,hd,r2=.84,bev=.05,seg=40); cyl((0,0,1.5),.81,.22,mat(tuple(a*.6 for a in shirt),.7),hd,seg=40)
    if style=='chef': cyl((0,0,1.5),.76,.6,wh,hd,bev=.05); [ball((math.sin(q)*.45,math.cos(q)*.45,1.98),(.5,.5,.38),wh,hd,seg=20) for q in range(6)]; ball((0,0,2.1),(.6,.6,.4),wh,hd)
    if extra=='beard':
        b=mat((.9,.89,.86),.55,.3,6); B=[]
        for i in range(13): u=(i-6)/6; x=u*.6; B.append((((x,-math.sqrt(.75**2-x*x)-.0,.5+abs(u)*.12),(x*1.08,-math.sqrt(.75**2-x*x)-.2,.15),(x*.8,-math.sqrt(.75**2-x*x)-.05,-.32+abs(u)**2*.35)),dict(w=.085,th=.09,N=(0,-1,0),base=.8)))
        for g in(-1,1):
            for q in range(3): B.append((((0,-.84,.54-q*.03),(g*.3,-.92,.54-q*.05),(g*.66,-.62,.44+q*.05)),dict(w=.1,th=.07,N=(0,-1,0),base=.8)))
        locks(B,b,hd)
        for g in(-1,1): tube([F(g*.12,1.02,.02),F(g*.28,1.08,.05),F(g*.46,.98,.01)],[.05,.07,.02],b,hd,4)
    if extra=='scarf':
        for z in(2.72,3.12): box((0,0,z),(2.05,1.07,.13),wh,e,bev=.02); [box((g*1.52,0,z),(.01,.01,.01),wh,e,bev=0) for g in(-1,1)]
        o=mat((.95,.5,.04),.75,.5,5,'knit'); rd=mat((.85,.2,.02),.75,.4,5); torus((0,-.02,4.06),.66,.17,o,e); torus((0,-.04,4.2),.6,.13,o,e)
        for q in range(5): box((.42,-.6,3.78-q*.26),(.42,.13,.24),o if q%2==0 else o,e,bev=.03); box((.42,-.64,3.66-q*.26),(.43,.1,.05),rd,e,bev=.01)
    if extra=='apron':
        ap=mat((.87,.84,.76),.7,.6,3,'clay'); box((0,-.55,2.95),(1.35,.08,1.75),ap,e,bev=.03); box((.25,-.61,2.5),(.6,.05,.5),ap,e,bev=.02)
        for g in(-1,1): box((g*.52,-.5,3.9),(.24,.2,.3),ap,e,bev=.03); [box((g*.86,-.53,2.35+q*.3),(.36,.06,.1),wh,e,bev=.02) for q in range(5)]
        go=mat((.75,.5,.08),.2,0)
        for g in(-1,1): o=torus((g*.27,-.79,.72),.225,.022,go,hd); o.rotation_euler=(math.pi/2,0,g*.25)
        tube([(-.06,-.83,.75),(0,-.85,.78),(.06,-.83,.75)],.02,go,hd,3)
        # short pleated skirt
        n_=56; vs=[];fs=[]
        for j_ in range(5):
            for i in range(n_): a=i/n_*math.tau; t=j_/4; r=(1.0+.42*t)*(1+.045*t*math.sin(a*14)); sx=abs(math.sin(a))**.6*(1 if math.sin(a)>0 else -1); cy=abs(math.cos(a))**.6*(1 if math.cos(a)>0 else -1); vs.append((sx*r*1.03,-cy*r*.62,2.25-t*1.05))
        for j_ in range(4):
            for i in range(n_): fs.append((j_*n_+i,j_*n_+(i+1)%n_,(j_+1)*n_+(i+1)%n_,(j_+1)*n_+i))
        mesh(vs,fs,c,True).parent=e
    return e
def torus(loc,R1,r,m,par=None,n=40,k=12):
    vs=[((R1+r*math.cos(b))*math.cos(a),(R1+r*math.cos(b))*math.sin(a),r*math.sin(b)) for a in(i/n*math.tau for i in range(n)) for b in(j/k*math.tau for j in range(k))]
    o=mesh(vs,[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+(j+1)%k,i*k+(j+1)%k) for i in range(n) for j in range(k)],m,True); o.location=loc; o.parent=par; return o
def house(loc,rz,wall=(.85,.76,.58),roof=(.6,.07,.04),w=8,h=9,d=8,sign_=None,cheap=False):
    e=empty(loc,rz); wm=mat(wall,.9,.3,3); wd=mat((.23,.095,.04),.75,.6,2.2,'wood'); rm=mat(roof,.7,.8,4); wm=mat(wall,.9,.5,1.6,'mottle',tuple(a*.78 for a in wall)); st=mat((.33,.29,.25),.9,.9,1.3,'cobble',(.1,.09,.08))
    box((0,0,h/2),(w,d,h),wm,e,bev=.05); f=-d/2-.05; rh=w*.75
    me=bpy.data.meshes.new('g'); me.from_pydata([(-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+rh),(-w/2,d/2,h),(w/2,d/2,h),(0,d/2,h+rh)],[],[(0,1,2),(4,3,5),(0,2,5,3),(1,4,5,2)]); o=bpy.data.objects.new('g',me); bpy.context.collection.objects.link(o); fin(o,wm,e,False)
    L=math.hypot(w/2,rh)+1; a=math.atan2(rh,w/2)
    for s in(-1,1): box((s*(w/4+.25),0,h+rh/2-.1),(L,d+1.6,.4),rm,e,rot=(0,s*a,0)); 
    for s in(-1,1):
        vs=[];fs=[];ca,sa=math.cos(a),math.sin(a); rows=max(6,int(L/.85)); cols=int((d+1.6)/.8)
        for i in range(rows):
            for j in range(cols):
                u=L/2-(i+.5)*L/rows; v=-(d+1.5)/2+(j+.5+(i%2)*.5-.25)*(d+1.5)/cols; l=L/rows*.66; ww=(d+1.5)/cols*.48; zz=.27+R.uniform(0,.09); k=len(vs)
                for du,dv,dz in((-l,-ww,-.04),(-l,ww,-.04),(l,ww,.1),(l,-ww,.1),(-l,-ww,-.16),(-l,ww,-.16),(l,ww,-.12),(l,-ww,-.12)):
                    X=u+du; Z=zz+dz; vs.append((s*(w/4+.25+X*ca+Z*sa),v+dv,h+rh/2-.1-X*sa+Z*ca))
                fs+=[tuple(k+q for q in f_) for f_ in((0,1,2,3),(3,2,6,7),(0,3,7,4),(1,5,6,2),(4,5,1,0))]
        for c_i in(0,1):
            o=mesh(vs,[f_ for q,f_ in enumerate(fs) if (q//5*7919%5<2)==bool(c_i)],mat(tuple(min(1,x_*(1.5 if c_i else .95)) for x_ in roof),.65,.5,4)); o.parent=e
        box((s*(w/4+.3),-d/2-.72,h+rh/2-.05),(L+.1,.28,.62),wd,e,rot=(0,s*a,0),bev=.06)
    box((0,0,h+rh+.42),(.7,d+1.7,.35),wd,e); box((0,0,1),(w+.35,d+.35,2),st,e,bev=.1)
    for x in(-w/2+.2,0,w/2-.2) : box((x,f,h/2+1),(.42,.25,h-2),wd,e,bev=.05)
    for z in(3.2,h*.62,h): box((0,f,z),(w+.3,.28,.42),wd,e,bev=.05)
    box((0,f,h+rh*.45),(.38,.25,rh*.85),wd,e,bev=.05); box((0,f,h+rh*.42),(w*.56,.25,.36),wd,e,bev=.05)
    for s in(-1,1): box((s*w/4,f,h*.8),(.3,.22,h*.42),wd,e,rot=(0,s*.7,0),bev=.05)
    gl=mat((1,.72,.2),emit=2.2)
    for x,z in((-w/4,h*.48),(w/4,h*.48),(-w/4,h*.82),(w/4,h*.82),(0,h+rh*.25)):
        box((x,f-.08,z),(1.35,.2,1.5),wd,e,bev=.05); box((x,f-.17,z),(1.05,.12,1.2),gl,e,bev=0); box((x,f-.24,z),(.1,.08,1.2),wd,e,bev=0); box((x,f-.24,z),(1.05,.08,.1),wd,e,bev=0)
    sh=mat([(.03,.3,.24),(.08,.22,.42),(.45,.1,.06)][int(abs(loc[0]))%3],.6,.5,2,'wood')
    for x,z in((-w/4,h*.48),(w/4,h*.48),(-w/4,h*.82),(w/4,h*.82)):
        for q in(-1,1):
            box((x+q*.93,f-.12,z),(.5,.16,1.5),sh,e,bev=.04)
            for y_ in(-.45,-.15,.15,.45): box((x+q*.93,f-.21,z+y_),(.38,.06,.1),sh,e,bev=.02)
        if z<h*.6:
            box((x,f-.4,z-.92),(1.7,.55,.35),wd,e)
            for q in range(7): ball((x-.7+q*.23,f-.45,z-.64+R.uniform(0,.14)),.17,mat([(.85,.05,.12),(1,.6,.1),(.9,.9,.95),(.07,.25,.04)][q%4],.6,0),e,seg=10)
    box((0,f-.18,1.75),(2.3,.25,3.5),wd,e,bev=.08); box((0,f-.28,1.6),(1.8,.25,3.1),sh,e,bev=.06); ball((.6,f-.48,1.6),.11,mat((.9,.6,.1),.25,0),e,seg=10); box((0,f-.7,.15),(2.6,1.1,.3),st,e)
    for q in(-.45,0,.45): box((q,f-.42,1.6),(.05,.03,2.9),mat(K),e,bev=0)
    box((w*.28,1,h+rh*.8),(1,1,3),mat((.4,.12,.07),.9,.5),e)
    if sign_: sign(sign_,(0,f-.75,h*.76),w*.56,e)
    return e
def hand(par,loc,rot,sc,curl=.35,left=1):
    """palm up, fingers toward -Y, palm ~10 wide"""
    e=empty(loc,0,sc,par); e.rotation_euler=rot; obs=[]; sk=None
    obs.append(ball((0,0,0),(5.2,5.8,1.7),sk)); obs.append(ball((0,3.5,.1),(3.6,4,1.8),sk)); obs.append(ball((3.2*left,1.5,.7),(2.3,3.6,1.6),sk))
    for i,(x,l) in enumerate(((-3.8,6),(-1.3,7.4),(1.2,7.8),(3.6,7))):
        p=[V((x,-3.6,.1))]; a=.05
        for j in range(3): a+=curl*(.8+.25*j); p.append(p[-1]+V((x*.03,-math.cos(a),math.sin(a)))*l/3)
        for j in range(3):
            for t in(0,.25,.5,.75): obs.append(ball(p[j].lerp(p[j+1],t),1.35-.09*(j+t),sk,seg=16))
        obs.append(ball(p[3],1.12,sk,seg=16)); d=(p[3]-p[2]).normalized(); nn=ball(p[3]+d*.35-V((0,-d.z,d.y))*-.0+V((0,-math.sin(a),-math.cos(a)))*.72,(.72,.9,.5),mat((.95,.8,.68),.25,0),e,rot=(-a,0,0),seg=16)
    q=[V((4.2*left,1,.8)),V((7*left,-1.2,1.8)),V((8.6*left,-3.8,2.5))]
    for j in range(2):
        for t in(0,.25,.5,.75,1): obs.append(ball(q[j].lerp(q[j+1],t),1.65-.2*(j+t),sk,seg=16))
    ball(q[2]+V((.35*left,-.75,-.7)),(.85,1,.5),mat((.95,.8,.68),.25,0),e,seg=16)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.data=o.data.copy(); o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.2; r.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.iterations=9; s.factor=.6
    o.data.materials.clear(); o.data.materials.append(mat((.74,.45,.3),.45,.45,.4,'skin',(.6,.33,.21))); o.parent=e; return e
def fuse(P,m,par,vox):
    obs=[]
    for c_,r_ in P: o=ball(c_,r_,None,seg=32); o.data=o.data.copy(); obs.append(o)
    bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=vox; r.use_smooth_shade=True; q=o.modifiers.new('s','SMOOTH'); q.iterations=7; q.factor=.6
    o.data.materials.clear(); o.data.materials.append(m); o.parent=par; return o
def giant(loc,rz=0,sc=1,armR=None,armL=None,handR=(0,0,0),handL=(0,0,0),look=(0,0),curl=.35,mood='kind',handsc=1.0):
    """height ~74, faces -Y; arm targets in local coordinates"""
    e=empty(loc,rz,sc); g=mat((.06,.13,.05),.9,.55,1.2,'stripe',(.13,.21,.075)); gp=mat((.075,.15,.055),.85,.5,1.0,'clay'); red=mat((.52,.03,.02),.95,.8,1.7,'knit'); br=mat((.16,.07,.03),.8,.5,.6,'wood'); sk=mat((.8,.52,.36),.42,.4,.42,'skin',(.5,.26,.155)); hr=mat((.085,.036,.017),.38,.2,1.2)
    rg=RIG[e.name]=dict(e=e,legs=[],gaze=[],hands=[],set=[],giant=1,ph=0,base=tuple(loc),rz=rz,sc=sc)
    for s in(-1,1): lg=empty((0,0,24),0,1,e); rg['legs'].append(lg); tube([(s*5,0,-1),(s*5.4,0,-12),(s*5.4,0,-21)],[4.6,4.2,4],br,lg); ball((s*5.6,-3,-22),(4.6,7.6,3.2),mat((.07,.03,.02),.5,.2),lg); cyl((s*5.4,0,-18),5,2,mat((.75,.62,.45),.9,.5),lg,bev=.8)
    # coat profile
    prof=[(14.6,13),(14.0,20),(12.7,27.4),(13.9,33),(14.4,41),(12.4,48),(6,52.5),(0,53)]
    me=bpy.data.meshes.new('b'); n=64; vs=[(math.sin(i/n*math.tau)*r,-math.cos(i/n*math.tau)*r*.72,z) for r,z in prof for i in range(n)]; fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; me.from_pydata(vs,[],fs); o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); u=o.modifiers.new('s','SUBSURF'); u.levels=2; u.render_levels=2; fin(o,g,e)
    bpy.ops.mesh.primitive_torus_add(major_radius=12.6,minor_radius=.95,location=(0,0,28)); o=bpy.context.object; o.scale=(1.03,.76,1); fin(o,mat((.2,.07,.03),.5,.2),e); box((0,-10.2,28),(3.6,1,3),mat((.8,.5,.08),.3,.1),e,bev=.4)
    for x,z,c,r in((-6,41,(.8,.25,.03),.12),(6.4,35.5,(.07,.2,.4),-.1),(-6,22,(.5,.05,.03),.1),(6,20.5,(.8,.5,.08),-.15)): box((x,-9.45 if z>30 else -9.35,z),(3.8,.7,3.8),mat(c,.95,.7,1.6,'knit'),e,rot=(0,r,x*.05),bev=.2); [box((x+a_*1.75,(-9.45 if z>30 else -9.35)-.38,z+b_*1.75),(.5 if b_ in(-1,1) and abs(a_)<1 else .16,.12,.16 if b_ in(-1,1) and abs(a_)<1 else .5),mat((.9,.8,.6)),e,bev=0) for a_,b_ in((-.6,1),(0,1),(.6,1),(-.6,-1),(0,-1),(.6,-1),(-1,-.5),(-1,.4),(1,-.5),(1,.4))]
    for z in(33,38,43): cyl((0,-10.5,z),1.1,.7,br,e,rot=(math.pi/2,0,0),bev=.2); [ball((dx,-10.9,z+dz),.13,mat(K),e,seg=8) for dx in(-.3,.3) for dz in(-.3,.3)]
    torus((0,.6,50.2),8.0,2.5,red,e,64,20); torus((.3,1.0,53.2),7.2,2.2,red,e,64,20)
    box((4.6,-11.3,43.5),(4.4,1.1,14.5),red,e,rot=(.0,-.04,0),bev=.4)
    for i in range(5): box((3.4+i*.8,-11.3,35.4),(.45,.6,2.2),mat((.85,.75,.5)),e)
    h=empty((0,-1-abs(look[1])*5,56+abs(look[1])*6),look[0],1,e); h.rotation_euler=(look[1],0,look[0])
    # sculpted potato head, fused with a voxel remesh
    P=[((0,0,11),(6.7,6.5,7.6)),((0,-.3,5),(7.2,6.5,5.4)),((0,-2.6,1.7),(4,3.5,2.7)),((0,-8.5,6.7),(2.05,2.0,2.0))]
    for t in range(7): P.append(((0,-5.7-t*.38,12-t*.75),(.72+t*.1,1.2,1.2)))
    for g in(-1,1): P+=[((g*4.2,-4.3,4.7),(2.9,2.3,2.3)),((g*1.6,-7.6,6.0),(1.05,1.3,1.0)),((g*3.3,-5,12.3),(2.7,1.3,1.0)),((g*7,.2,8),(1,1.7,2.3))]
    fuse(P,sk,h,.28)
    for g in(-1,1):
        E=V((g*3.3,-4.75,9.6)); er=(2.55,2.0,2.3); ball(E,er,mat((.95,.93,.86),.12,0),h,seg=48); lx,lz=(g*-.25,0)
        gz=empty(tuple(E),0,1,h); rg['gaze'].append(gz); f=lambda o:(lx,o,lz)
        ball(f(-1.52),(1.2,.45,1.22),mat((.35,.12,.01),.15,0),gz); ball(f(-1.64),(1.08,.42,1.1),mat((.95,.42,.015),.15,0,emit=.12),gz); ball(f(-1.78),(.72,.35,.74),mat((1,.62,.06),.15,0,emit=.2),gz); ball(f(-1.86),(.5,.34,.52),mat(K,.08,0),gz)
        ball(tuple(E+V((lx-.42,-2.2,.5))),.27,mat(W,emit=2.5),h,seg=16); ball(tuple(E+V((lx+.35,-2.2,-.42))),.13,mat(W,emit=2),h,seg=12)
        ls=mat((.66,.38,.25),.45,.3,1.2,'clay'); up=.17 if mood=='kind' else .5
        for top,cov in((1,up),(-1,.13)): # eyelids: partial shells
            vs=[];fs=[];n_=28;m_=8; zc=1-2*cov
            for i in range(m_+1):
                z=1-(1-zc)*i/m_; r=math.sqrt(max(0,1-z*z))
                for q_ in range(n_): a=q_/n_*math.tau; vs.append((math.sin(a)*r*er[0]*1.09,-math.cos(a)*r*er[1]*1.09,top*z*er[2]*1.09))
            for i in range(m_):
                for q_ in range(n_): fs.append((i*n_+q_,i*n_+(q_+1)%n_,(i+1)*n_+(q_+1)%n_,(i+1)*n_+q_))
            o=mesh(vs,fs,ls,True); o.location=E; o.rotation_euler=(0,g*.1*top,0); o.parent=h; sd=o.modifiers.new('s','SOLIDIFY'); sd.thickness=.22
        ball((g*3.5,-6.05,6.55),(1.75,.75,.52),mat((.42,.19,.12),.5,.4,1.2,'clay'),h,rot=(0,g*.12,0))
        ball((g*.85,-8.95,4.95),(.42,.5,.3),mat((.16,.04,.025),.5,0),h,seg=16)
        # brows: overlapping plump strands
        locks([(((g*(1.0+k*.52),-6.55+k*k*.035,14.0+math.sin(k/7*2.6)*.75),(g*(1.6+k*.52),-7+k*k*.04,14.7+math.sin(k/7*2.6)*.7),(g*(2.4+k*.52),-6.6+k*k*.055,14.2+math.sin(k/7*2.6)*.65)),dict(w=.52,th=.45,N=(0,-1,0),base=.75)) for k in range(8)],hr,h)
        # handlebar moustache: one solid horn plus a ragged lower fringe
        lock((g*-.3,-8.2,4.0),(g*4.0,-9.6,1.3),(g*6.9,-5.4,5.9),.95,.8,hr,h,base=.75,n=18,k=14)
        locks([(((g*(1.2+k*.5),-7.7+k*.2,3.2),(g*(1.6+k*.55),-7.9+k*.24,2.3),(g*(2.2+k*.55),-7.3+k*.25,1.9+k*.12)),dict(w=.36,th=.3,N=(0,-1,0))) for k in range(8)],hr,h)
    ball((0,-6.0,1.25),(1.75,.42,.42),mat((.36,.05,.045),.35,.1),h)
    ball((0,.5,1.2),(6.7,5.2,4.6),hr,h)
    B=[]
    for lay in range(2):
        N_=25-lay*2
        for i in range(N_):
            u=(i-(N_-1)/2)/((N_-1)/2); th=u*1.72; X=7.15*math.sin(th); Y=-.5-6.0*math.cos(th); z0=-.4+6.8*abs(u)**2.3; ln=11.4-2.6*abs(u)**1.5+R.uniform(-1.6,1.1)+lay*1.2; f_=math.cos(th)
            B.append((((X,Y+.35+lay*.5,z0+.5),(X*1.1,Y-6.6*max(f_,.3)+lay*.7,z0-ln*.45),(X*.66+R.uniform(-.3,.3),Y-4.6*max(f_,.12),z0*.4-ln)),dict(w=.62+R.uniform(0,.2),th=.55,N=(math.sin(th),-math.cos(th),0),base=.7,n=14,k=10)))
    bd=empty((0,0,0),0,1,h); bd.rotation_euler=(-look[1]*1.05,0,0); locks(B,hr,bd)
    H=[]
    def tuft(a,t,ln,w,up):
        c_=V((math.sin(a)*math.sin(t)*6.7,-math.cos(a)*math.sin(t)*6.5,11+math.cos(t)*7.6)); n_=V((c_.x/6.7,c_.y/6.5,(c_.z-11)/7.6)).normalized(); d=V((math.sin(a),-math.cos(a),0)); 
        H.append(((c_-n_*.4,c_+n_*1.5+d*ln*.42+V((0,0,up)),c_+n_*.7+d*ln*.85+V((R.uniform(-.8,.8),0,-ln*.42+up*.4))),dict(w=w,th=w*.42,N=tuple(n_),base=.55,n=10,k=8)))
    for i in range(15): tuft(-1.5+i*3/14+R.uniform(-.12,.12),.33+abs(i-7)*.035+R.uniform(-.08,.06),R.uniform(2.6,5.2),R.uniform(.9,1.5),R.uniform(.2,2.6))
    for i in range(14): tuft(R.uniform(-3.1,3.1),R.uniform(.05,.4),R.uniform(3.6,5),1.3,R.uniform(.6,1.7))
    for g in(-1,1):
        for i in range(9): tuft(g*(1.42+R.uniform(-.1,.35)),.75+i*.11,R.uniform(2.6,4.6),R.uniform(.9,1.5),R.uniform(-.6,1.5))
        for i in range(24): tuft(g*R.uniform(1.8,3.14),R.uniform(.4,1.9),R.uniform(3,4.6),1.35,R.uniform(-.6,.5))
    locks(H,hr,h)
    def setlook(yaw,pitch): h.location=(0,-1-abs(pitch)*5,56+abs(pitch)*6); h.rotation_euler=(pitch,0,yaw); bd.rotation_euler=(-pitch*1.05,0,0)
    rg['look']=setlook; rg['head']=h; rg['hands']=hands=[]
    for s,t,hr_ in((-1,armR,handR),(1,armL,handL)):
        t=V(t) if t else V((s*17,-3,23)); sh=V((s*11.5,0,46)); ball(sh,(4.9,4.6,5),gp,e)
        def pts(t,s=s,sh=sh):
            t=V(t); mid=(sh+t)/2+V((s*4,3.5,1)); d=(t-mid).normalized(); return [sh,sh.lerp(mid,.6),mid,mid.lerp(t,.45),t],[t-d*1.2,t+d*1.8],t+d*7.0*handsc
        A,Cf,hp=pts(t); a_=tube(A,[4.7,4.6,4.2,3.9,3.6],gp,e,10); c_=tube(Cf,[4.1,4],red,e,10); hd=hand(e,hp,hr_,handsc,curl,left=s); hands.append(hd)
        def seta(t,rot=None,a_=a_,c_=c_,hd=hd,pts=pts):
            A,Cf,hp=pts(t)
            for o_,P_ in((a_,A),(c_,Cf)):
                for q,p_ in zip(o_.data.splines[0].points,P_): q.co=(*p_,1)
                o_.data.update_tag()
            hd.location=hp
            if rot: hd.rotation_euler=rot
            return hp
        rg['set'].append(seta)
    return e,h,hands
def cam(loc,at,lens=32,fstop=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=3000
    if fstop: c.dof.use_dof=True; c.dof.focus_distance=(V(at)-V(loc)).length; c.dof.aperture_fstop=fstop
    bpy.context.scene.camera=o; return o
def setup(w,h,spp):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=3; s.cycles.transparent_max_bounces=32; c=s.cycles; c.max_bounces=2; c.diffuse_bounces=1; c.glossy_bounces=1; c.transmission_bounces=0; c.volume_bounces=0; c.caustics_reflective=False; c.caustics_refractive=False; c.use_adaptive_sampling=False; c.denoising_prefilter='FAST'; s.render.use_persistent_data=True; s.render.resolution_x=w; s.render.resolution_y=h; s.view_settings.look='AgX - Medium High Contrast' if s.view_settings.view_transform=='AgX' else 'None'; s.render.image_settings.file_format='PNG'; return s
def render(path,w=540,h=960,spp=32):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.cycles.transparent_max_bounces=48; s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=path; s.view_settings.look='AgX - Medium High Contrast' if s.view_settings.view_transform=='AgX' else 'None'
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1))
