import bpy,math,random,glob
from mathutils import Vector as V
R=random.Random(4); M={}
HZ={'c':(.7,.8,1),'d0':60,'D':400}; SG=''
FONT=next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if glob.glob(p)),None)
def reset(*a,**k):
    TP.clear(); return reset_(*a,**k)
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
        mu=N('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=22; L(at.outputs[0],mu.inputs[0]); si=N('ShaderNodeMath'); si.operation='SINE'; L(mu.outputs[0],si.inputs[0])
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
        wv=N('ShaderNodeTexWave'); wv.bands_direction='Z'; wv.inputs['Scale'].default_value=scale*(1 if kind=='knit' else 2.2); wv.inputs['Distortion'].default_value=1.2; L(tc.outputs['Object'],wv.inputs['Vector']); n.inputs['Detail'].default_value=8; ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(wv.outputs[1],ad.inputs[0]); ad.inputs[1].default_value=.55 if kind=='knit' else .25; L(n.outputs[0],ad.inputs[2]); h=ad.outputs[0]
        if kind=='knit':
            r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[a*.45 for a in c],1); r.color_ramp.elements[1].color=(*c,1); r.color_ramp.elements[1].position=.6; L(wv.outputs[1],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if kind=='wood':
        mp=N('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(6,6,.5); L(tc.outputs['Object'],mp.inputs[0]); L(mp.outputs[0],n.inputs['Vector']); n.inputs['Detail'].default_value=8
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[a*.4 for a in c],1); r.color_ramp.elements[1].color=(*[min(1,a*1.35) for a in c],1); r.color_ramp.elements[0].position=.32; r.color_ramp.elements[1].position=.68; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if kind=='skin':
        n.inputs['Detail'].default_value=5; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.44; r.color_ramp.elements[1].position=.66; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
        v=N('ShaderNodeTexVoronoi'); v.inputs['Scale'].default_value=scale*9; L(tc.outputs['Object'],v.inputs['Vector']); n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=scale*4; n2.inputs['Detail'].default_value=6; L(tc.outputs['Object'],n2.inputs['Vector']); ad=N('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; L(v.outputs[0],ad.inputs[0]); ad.inputs[1].default_value=.35; L(n2.outputs[0],ad.inputs[2]); h=ad.outputs[0]
    if kind=='mottle':
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.62; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if bump:
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value={'cobble':.5,'skin':.25,'stripe':.35,'knit':.22}.get(kind,.1); L(h,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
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
def person(loc,rz=0,shirt=(.05,.28,.75),pants=(.1,.06,.04),skin=SK,hair=(.65,.16,.03),style='messy',arms=(0,0),face='happy',extra=None,sc=1,cheap=False):
    """faces -Y. height ~5.2"""
    e=empty(loc,rz,sc); c=mat(shirt,.85,.35,7,'knit') if not cheap else mat(shirt,.8,.3,9); s=mat(skin,.5,.12,30); p=mat(pants,.8,.4,14); h=mat(hair,.45,.5,9)
    for x in(-.5,.5): box((x,0,1.05),(.96,1,1.9),p,e); box((x,-.12,.14),(1,1.3,.3),mat((.3,.03,.02)),e); box((x,-.12,.03),(1.03,1.34,.12),mat(W),e)
    box((0,0,3),(2,1.05,2),c,e,bev=.18)
    for sgn,a in((-1,arms[0]),(1,arms[1])):
        q=empty((sgn*1.45,0,3.75),0,1,e); q.rotation_euler=(-a,sgn*-.12,0); box((0,0,-.55),(.92,.96,1.45),c,q,bev=.2); box((0,0,-1.5),(.88,.92,.6),s,q,bev=.2)
    if not cheap:
        bt=mat((.9,.75,.4),.3,0)
        if extra not in('scarf','apron'):
            for z in(2.4,2.9,3.4): cyl((0,-.55,z),.09,.08,bt,e,rot=(math.pi/2,0,0),seg=12)
        box((0,0,2.08),(2.06,1.1,.2),mat((.12,.05,.02),.5),e,bev=.05); box((0,-.57,2.08),(.36,.08,.3),bt,e,bev=.03)
        for x in(-.5,.5):
            for q in range(3): box((x,-.74,.26+q*.0),(.42,.05,.05),mat(W),e,rot=(0,0,0),bev=0) if q==0 else box((x,-.5+q*-.1,.34),(.4,.05,.05),mat(W),e,bev=0)
    hd=empty((0,0,4),0,1,e); cyl((0,0,.72),.74,1.35,s,hd,bev=.28)
    k=mat(K,.2,0)
    for x in(-.27,.27):
        ball((x,-.7,.82),(.1,.07,.17),k,hd,seg=16); ball((x-.03,-.765,.9),.045,mat(W,emit=1.5),hd,seg=8); ball((x+.03,-.77,.74),.022,mat(W,emit=1),hd,seg=8); ball((x*1.65,-.61,.5),(.12,.04,.07),mat((.95,.35,.25),.7,0),hd,seg=12)
        box((x,-.72,1.1),(.24,.06,.06),h,hd,rot=(0,(.3 if x<0 else -.3)*(1 if face=='sad' or face=='fear' else -.4),0),bev=.02)
    if face=='happy': tube([(-.22,-.72,.48),(0,-.79,.36),(.22,-.72,.48)],.035,k,hd,3)
    elif face=='fear': ball((0,-.72,.42),(.14,.06,.18),mat((.2,.01,.01)),hd,seg=16)
    else: tube([(-.2,-.72,.38),(0,-.78,.5),(.2,-.72,.38)],.035,k,hd,3)
    if style in('messy','bun'):
        ball((0,.08,1.1),(.84,.82,.52),h,hd)
        for i in range(10 if cheap else 26):
            a=i/26*math.tau*(2.6 if cheap else 1); r=.62; ball((math.sin(a)*r,-math.cos(a)*r+.06,1.18+R.uniform(-.08,.14)),(.2,.2,.32),h,hd,rot=(math.cos(a)*.9,math.sin(a)*.9,0),seg=12)
        if style=='bun': ball((0,.3,1.75),.4,h,hd)
    if style in('straw','hat'):
        hc=mat((.85,.6,.15) if style=='straw' else extra or (.7,.1,.05),.8,.5,14); cyl((0,0,1.3),1.25,.12,hc,hd,bev=.05); cyl((0,0,1.6),.72,.62,hc,hd,r2=.55 if style=='straw' else .12,bev=.08); cyl((0,0,1.4),.76,.18,mat((.05,.3,.15)),hd)
    if extra=='beard':
        b=mat(W,.7,.5,10); ball((0,-.52,.2),(.62,.36,.6),b,hd)
        for x in(-.2,.2): ball((x,-.8,.5),(.27,.12,.12),b,hd,seg=16)
    if extra=='scarf':
        for z in(2.7,3.2): box((0,0,z),(2.04,1.09,.13),mat(W),e,bev=.03)
        bpy.ops.mesh.primitive_torus_add(major_radius=.66,minor_radius=.2,location=(0,0,4.05)); o=bpy.context.object; fin(o,mat((.95,.48,.05),.9,.6,8,'knit'),e); box((.45,-.62,3.4),(.4,.16,1.2),mat((.95,.48,.05),.9,.6,8,'knit'),e)
    if extra=='apron': box((0,-.56,2.7),(1.4,.1,2),mat(W),e); tube([(-.27,-.8,.82),(0,-.82,.84),(.27,-.8,.82)],.03,mat((.5,.35,.05),.3),hd,3)
    if style=='bun': cyl((0,0,1.35),1.35,1.8,c,e,r2=1.0,bev=.1)
    return e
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
def giant(loc,rz=0,sc=1,armR=None,armL=None,handR=(0,0,0),handL=(0,0,0),look=(0,0),curl=.35,mood='kind',handsc=1.0):
    """height ~74, faces -Y; arm targets in local coordinates"""
    e=empty(loc,rz,sc); g=mat((.06,.13,.05),.9,.55,1.2,'stripe',(.17,.25,.09)); gp=mat((.075,.15,.06),.9,.55,1.1,'knit'); red=mat((.5,.03,.02),.95,.8,1.0,'knit'); br=mat((.16,.07,.03),.8,.5,.6,'wood'); sk=mat((.74,.45,.3),.45,.45,.33,'skin',(.55,.29,.18)); hr=mat((.12,.05,.02),.55,.6,1.5)
    for s in(-1,1): tube([(s*5,0,22),(s*5.4,0,12),(s*5.4,0,3)],[4.6,4.2,4],br,e); ball((s*5.6,-3,2),(4.6,7.6,3.2),mat((.07,.03,.02),.5,.2),e); cyl((s*5.4,0,6),5,2,mat((.75,.62,.45),.9,.5),e,bev=.8)
    # coat profile
    prof=[(13.5,14),(13.2,20),(11.6,28),(12.2,36),(12.8,43),(10.5,49),(5,52.5),(0,53)]
    me=bpy.data.meshes.new('b'); n=64; vs=[(math.sin(i/n*math.tau)*r,-math.cos(i/n*math.tau)*r*.72,z) for r,z in prof for i in range(n)]; fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; me.from_pydata(vs,[],fs); o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); u=o.modifiers.new('s','SUBSURF'); u.levels=2; u.render_levels=2; fin(o,g,e)
    bpy.ops.mesh.primitive_torus_add(major_radius=11.8,minor_radius=.95,location=(0,0,28)); o=bpy.context.object; o.scale=(1.03,.76,1); fin(o,mat((.2,.07,.03),.5,.2),e); box((0,-9.6,28),(3.6,1,3),mat((.8,.5,.08),.3,.1),e,bev=.4)
    for x,z,c,r in((-6,41,(.8,.25,.03),.12),(6.4,35.5,(.07,.2,.4),-.1),(-6,22,(.5,.05,.03),.1),(6,20.5,(.8,.5,.08),-.15)): box((x,-8.3 if z>30 else -8.9,z),(3.8,.7,3.8),mat(c,.95,.7,1.6,'knit'),e,rot=(0,r,x*.05),bev=.2); [box((x+a_*1.75,(-8.3 if z>30 else -8.9)-.38,z+b_*1.75),(.5 if b_ in(-1,1) and abs(a_)<1 else .16,.12,.16 if b_ in(-1,1) and abs(a_)<1 else .5),mat((.9,.8,.6)),e,bev=0) for a_,b_ in((-.6,1),(0,1),(.6,1),(-.6,-1),(0,-1),(.6,-1),(-1,-.5),(-1,.4),(1,-.5),(1,.4))]
    for z in(33,38,43): cyl((0,-9.2,z),1,.7,br,e,rot=(math.pi/2,0,0),bev=.2); [ball((dx,-9.65,z+dz),.13,mat(K),e,seg=8) for dx in(-.3,.3) for dz in(-.3,.3)]
    for z,r in((51.5,7.2),(54,6.4)): bpy.ops.mesh.primitive_torus_add(major_radius=r-1.2,minor_radius=2.1,location=(0,-.4,z)); fin(bpy.context.object,red,e)
    box((4.6,-9.6,44),(4,1.1,14),red,e,rot=(.06,-.04,0),bev=.4)
    for i in range(5): box((3.3+i*.75,-10.1,36.4),(.45,.6,2.2),mat((.85,.75,.5)),e)
    h=empty((0,-1,56),look[0],1,e); h.rotation_euler=(look[1],0,look[0])
    ball((0,0,7.6),(7,6.8,8.4),sk,h,seg=48); ball((0,-7,6.6),(2.1,2.6,2.1),sk,h); ball((0,-5.9,8.6),(1.2,1.6,2.6),sk,h)
    for s in(-1,1):
        ball((s*1.5,-6.7,6),(1.1,1.4,1.1),sk,h); ball((s*7,0,7.2),(1.1,1.8,2.4),sk,h); ball((s*4,-4.7,4.9),(2.2,1.9,1.8),sk,h)
        ball((s*2.9,-5.4,9.7),(1.85,1.5,1.75),mat((.95,.93,.85),.15,0),h); ball((s*2.75,-6.62,9.5),(1,.42,1.02),mat((.85,.42,.02),.15,0,emit=.25),h); ball((s*2.7,-6.98,9.45),(.5,.18,.54),mat(K,.1,0),h); ball((s*2.7-.35,-7.1,9.9),.2,mat(W,emit=2),h,seg=12)
        ball((s*2.9,-5.2,10.7),(2.1,1.75,1.1),sk,h,rot=(.25,0,0)); q=.18 if mood=='kind' else -.25
        tube([(s*1,-7,11.9+q*2),(s*2.9,-6.9,12.6),(s*5,-5.4,11.8-q)],[.45,.7,.35],hr,h,5)
        tube([(s*.1,-7.9,4.7),(s*2.4,-7.8,4.2),(s*4.7,-6.5,3.9),(s*6.4,-4.9,5.3)],[1.05,1.1,.75,.2],hr,h,6)
    ball((0,-6.6,2.9),(1.9,.7,.5),mat((.45,.1,.07)),h)
    for k,z in enumerate((13.2,14.4,15.6)): tube([(-3.4+k*.4,-5.2+k*.75,z),(0,-5.6+k*.75,z+.35),(3.4-k*.4,-5.2+k*.75,z)],[.12,.34,.12],sk,h,4)
    for s in(-1,1):
        for k in range(3): tube([(s*(4.9+k*.35),-4.7+k*.3,9.6-k*.5),(s*(6.1+k*.2),-3.2,9.8-k*1.1)],[.22,.08],sk,h,3)
        tube([(s*1.4,-6.1,7.9),(s*3,-6.2,7.55),(s*4.8,-5,8.2)],[.15,.42,.15],sk,h,4)
        for k in range(12): t_=k/11; x_=1+t_*4.1; tube([(s*x_,-7.05+t_*t_*1.6,12.1+math.sin(t_*3)*.5+q*(1-t_)*1.5),(s*(x_+.9),-7.2+t_*t_*1.7,12.9+math.sin(t_*3)*.35)],[.3,.06],hr,h,3)
        for k in range(16): t_=k/15; x_=.3+t_*5.6; tube([(s*x_,-8.7+t_*t_*3,4.9-t_*.8),(s*(x_+.7),-8.6+t_*t_*3,3.6-t_*.3+t_**4*1.2)],[.42,.1],hr,h,3)
    for i in range(16): ball((R.uniform(-5,5),0,0),.01,sk,h,seg=8)
    for i in range(44):
        x=R.uniform(-1,1); X=6.2*math.sin(x*1.25); y=-7*math.cos(x*1.25); top=1.6+abs(x)*3.4; l=12-abs(x)*6+R.uniform(-2,1.5)
        tube([(X,y+.2,top),(X*1.04+R.uniform(-.4,.4),y-1.4,top-l*.45),(X*.7+R.uniform(-.8,.8),y-.6,top-l)],[.42,.5,.05],hr,h,3)
    for i in range(34):
        x=(i%17-8)/8; ry=i//17; y=-6.2*math.cos(x*1.25)+ry*1.2; X=6.3*math.sin(x*1.25); l=11-abs(x)*5.5+R.uniform(-1,1); top=2.4+abs(x)*3.6
        tube([(X,y,top),(X*1.05,y-1.1,top-l*.4),(X*.72,y-.5,top-l)],[.95,1.05,.15],hr,h,4)
    for i in range(150):
        a=R.uniform(.6,math.tau-.6) if i%3 else R.uniform(0,math.tau); t=R.uniform(.1,1.05); p=V((math.sin(a)*math.sin(t)*7,-math.cos(a)*math.sin(t)*6.8+.3,7.8+math.cos(t)*8.3)); d=V((p.x*.4+R.uniform(-1,1),p.y*.4,1.6-t*1.9)); d.normalize()
        tube([p,p+d*1.8+V((0,0,.3)),p+d*3.6+V((R.uniform(-1,1),0,-.6))],[1.0,.72,.05],hr,h,3)
    hands=[]
    for s,t,hr_ in((-1,armR,handR),(1,armL,handL)):
        sh=V((s*11.5,0,46)); t=V(t) if t else V((s*17,-3,23)); mid=(sh+t)/2+V((s*4,3.5,1)); 
        ball(sh,(4.9,4.6,5),gp,e); tube([sh,sh.lerp(mid,.6),mid,mid.lerp(t,.45),t],[4.7,4.6,4.2,3.9,3.6],gp,e,10)
        d=(t-mid).normalized(); tube([t-d*1.2,t+d*1.8],[4.1,4],red,e,10); hd=hand(e,t+d*7.0*handsc,hr_,handsc,curl,left=s); hands.append(hd)
    return e,h,hands
def cam(loc,at,lens=32,fstop=None):
    c=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=(V(at)-V(loc)).to_track_quat('-Z','Y').to_euler(); c.lens=lens; c.sensor_fit='VERTICAL'; c.sensor_height=36; c.clip_end=3000
    if fstop: c.dof.use_dof=True; c.dof.focus_distance=(V(at)-V(loc)).length; c.dof.aperture_fstop=fstop
    bpy.context.scene.camera=o; return o
def render(path,w=540,h=960,spp=32):
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.cycles.transparent_max_bounces=48; s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=path; s.view_settings.look='AgX - Medium High Contrast' if s.view_settings.view_transform=='AgX' else 'None'
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1))
