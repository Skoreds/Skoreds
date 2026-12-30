import bpy,math,random,glob
from mathutils import Vector as V
R=random.Random(4); M={}
FONT=next((p for p in ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf','/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf'] if glob.glob(p)),None)
def reset(sky=(.35,.6,1),sky2=(.95,.75,.6),strength=.8,sun=4,sunrot=(.8,.25,-.6),suncol=(1,.9,.75)):
    bpy.ops.wm.read_factory_settings(use_empty=True); M.clear()
    s=bpy.context.scene; w=bpy.data.worlds.new('w'); s.world=w; w.use_nodes=True
    t=w.node_tree; t.nodes.clear(); N=t.nodes.new
    g=N('ShaderNodeTexCoord'); x=N('ShaderNodeSeparateXYZ'); r=N('ShaderNodeValToRGB'); b=N('ShaderNodeBackground'); o=N('ShaderNodeOutputWorld')
    t.links.new(g.outputs['Generated'],x.inputs[0]); t.links.new(x.outputs[2],r.inputs[0]); t.links.new(r.outputs[0],b.inputs[0]); t.links.new(b.outputs[0],o.inputs[0])
    r.color_ramp.elements[0].color=(*sky2,1); r.color_ramp.elements[1].color=(*sky,1); r.color_ramp.elements[1].position=.55; b.inputs[1].default_value=strength
    bpy.ops.object.light_add(type='SUN',rotation=sunrot); l=bpy.context.object.data; l.energy=sun; l.angle=.03; l.color=suncol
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
    if kind=='mottle':
        r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*c,1); r.color_ramp.elements[1].color=(*c2,1); r.color_ramp.elements[0].position=.42; r.color_ramp.elements[1].position=.62; L(n.outputs[0],r.inputs[0]); L(r.outputs[0],b.inputs['Base Color'])
    if bump:
        bp=N('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; L(h,bp.inputs['Height']); L(bp.outputs[0],b.inputs['Normal'])
    M[k]=m; return m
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
def box(loc,size,m,par=None,rot=(0,0,0),bev=.12):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc,rotation=rot); o=bpy.context.object; o.data.transform(__import__('mathutils').Matrix.Diagonal((*size,1)))
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=min(bev,min(size)*.45); b.segments=3
    return fin(o,m,par,bool(bev))
def ball(loc,size,m,par=None,rot=(0,0,0),seg=32):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,location=loc,rotation=rot,segments=seg,ring_count=seg//2); o=bpy.context.object; o.scale=size if hasattr(size,'__len__') else (size,)*3; return fin(o,m,par)
def cyl(loc,r,h,m,par=None,rot=(0,0,0),r2=None,seg=32,bev=0):
    bpy.ops.mesh.primitive_cone_add(radius1=r,radius2=r if r2 is None else r2,depth=h,location=loc,rotation=rot,vertices=seg); o=bpy.context.object
    fin(o,m,par,False)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    for p in o.data.polygons: p.use_smooth=len(p.vertices)<=4
    return o
def tube(pts,rad,m,par=None,res=8):
    c=bpy.data.curves.new('c','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=res; c.use_fill_caps=True; sp=c.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=min(4,len(pts))
    rad=rad if hasattr(rad,'__len__') else [rad]*len(pts)
    for p,q,r in zip(sp.points,pts,rad): p.co=(*q,1); p.radius=r
    o=bpy.data.objects.new('t',c); bpy.context.collection.objects.link(o); return fin(o,m,par)
def text(s,loc,size,m,par=None,rot=(math.pi/2,0,0),ext=.04):
    c=bpy.data.curves.new('x','FONT'); c.body=s; c.size=size; c.extrude=ext; c.align_x='CENTER'; c.align_y='CENTER'
    if FONT: c.font=bpy.data.fonts.load(FONT,check_existing=True)
    o=bpy.data.objects.new('x',c); bpy.context.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return fin(o,m,par)
SK=(.86,.6,.42); K=(.02,.015,.015); W=(.92,.92,.9)
def person(loc,rz=0,shirt=(.05,.28,.75),pants=(.1,.06,.04),skin=SK,hair=(.65,.16,.03),style='messy',arms=(0,0),face='happy',extra=None,sc=1,cheap=False):
    """faces -Y. height ~5.2"""
    e=empty(loc,rz,sc); c=mat(shirt,.7,.25,9); s=mat(skin,.55,.05); p=mat(pants,.7,.2,9); h=mat(hair,.5,.4,12)
    for x in(-.5,.5): box((x,0,1.05),(.96,1,1.9),p,e); box((x,-.12,.14),(1,1.3,.3),mat((.3,.03,.02)),e); box((x,-.12,.03),(1.03,1.34,.12),mat(W),e)
    box((0,0,3),(2,1.05,2),c,e,bev=.18)
    for sgn,a in((-1,arms[0]),(1,arms[1])):
        q=empty((sgn*1.45,0,3.75),0,1,e); q.rotation_euler=(-a,sgn*-.12,0); box((0,0,-.55),(.92,.96,1.45),c,q,bev=.2); box((0,0,-1.5),(.88,.92,.6),s,q,bev=.2)
    hd=empty((0,0,4),0,1,e); cyl((0,0,.72),.74,1.35,s,hd,bev=.28)
    k=mat(K,.2,0)
    for x in(-.27,.27):
        ball((x,-.7,.82),(.1,.07,.17),k,hd,seg=16); ball((x-.03,-.77,.9),.035,mat(W,emit=1),hd,seg=8)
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
        bpy.ops.mesh.primitive_torus_add(major_radius=.66,minor_radius=.2,location=(0,0,4.05)); o=bpy.context.object; fin(o,mat((.95,.5,.05),.8,.5,14),e); box((.45,-.62,3.4),(.4,.16,1.2),mat((.95,.5,.05),.8,.5,14),e)
    if extra=='apron': box((0,-.56,2.7),(1.4,.1,2),mat(W),e); tube([(-.27,-.8,.82),(0,-.82,.84),(.27,-.8,.82)],.03,mat((.5,.35,.05),.3),hd,3)
    if style=='bun': cyl((0,0,1.35),1.35,1.8,c,e,r2=1.0,bev=.1)
    return e
def house(loc,rz,wall=(.85,.76,.58),roof=(.6,.07,.04),w=8,h=9,d=8,sign=None,cheap=False):
    e=empty(loc,rz); wm=mat(wall,.9,.3,3); wd=mat((.2,.08,.035),.7,.4,5); rm=mat(roof,.7,.8,4)
    box((0,0,h/2),(w,d,h),wm,e,bev=.05); f=-d/2-.05; rh=w*.75
    me=bpy.data.meshes.new('g'); me.from_pydata([(-w/2,-d/2,h),(w/2,-d/2,h),(0,-d/2,h+rh),(-w/2,d/2,h),(w/2,d/2,h),(0,d/2,h+rh)],[],[(0,1,2),(4,3,5),(0,2,5,3),(1,4,5,2)]); o=bpy.data.objects.new('g',me); bpy.context.collection.objects.link(o); fin(o,wm,e,False)
    L=math.hypot(w/2,rh)+1; a=math.atan2(rh,w/2)
    for s in(-1,1): box((s*(w/4+.25),0,h+rh/2-.1),(L,d+1.6,.4),rm,e,rot=(0,s*a,0)); 
    for x in(-w/2+.2,0,w/2-.2) : box((x,f,h/2+1),(.42,.25,h-2),wd,e,bev=.05)
    for z in(3.2,h*.62,h): box((0,f,z),(w+.3,.28,.42),wd,e,bev=.05)
    box((0,f,h+rh*.45),(.38,.25,rh*.85),wd,e,bev=.05); box((0,f,h+rh*.42),(w*.56,.25,.36),wd,e,bev=.05)
    for s in(-1,1): box((s*w/4,f,h*.8),(.3,.22,h*.42),wd,e,rot=(0,s*.7,0),bev=.05)
    gl=mat((1,.72,.2),emit=2.2)
    for x,z in((-w/4,h*.48),(w/4,h*.48),(-w/4,h*.82),(w/4,h*.82),(0,h+rh*.25)):
        box((x,f-.08,z),(1.35,.2,1.5),wd,e,bev=.05); box((x,f-.17,z),(1.05,.12,1.2),gl,e,bev=0); box((x,f-.24,z),(.1,.08,1.2),wd,e,bev=0); box((x,f-.24,z),(1.05,.08,.1),wd,e,bev=0)
    box((0,f-.1,1.6),(1.9,.25,3.1),mat((.05,.25,.2)),e); box((w*.28,1,h+rh*.8),(1,1,3),mat((.4,.12,.07),.9,.5),e)
    if sign: box((0,f-.5,h*.63),(w*.85,.25,1.9),mat((.85,.12,.3)),e,bev=.3); text(sign,(0,f-.68,h*.63),1.15,mat(W,emit=.4),e)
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
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active=obs[0]; bpy.ops.object.join(); o=bpy.context.object; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
    r=o.modifiers.new('r','REMESH'); r.mode='VOXEL'; r.voxel_size=.2; r.use_smooth_shade=True; s=o.modifiers.new('s','SMOOTH'); s.iterations=9; s.factor=.6
    o.data.materials.clear(); o.data.materials.append(mat((.74,.45,.3),.5,.22,3,'mottle',(.8,.53,.37))); o.parent=e; return e
def giant(loc,rz=0,sc=1,armR=None,armL=None,handR=(0,0,0),handL=(0,0,0),look=(0,0),curl=.35,mood='kind',handsc=1.0):
    """height ~74, faces -Y; arm targets in local coordinates"""
    e=empty(loc,rz,sc); g=mat((.06,.13,.05),.85,.35,1.2,'stripe',(.17,.25,.09)); gp=mat((.075,.15,.06),.85,.35,1.2); red=mat((.45,.025,.02),.9,.6,1.5); br=mat((.13,.055,.025),.8,.4,1); sk=mat((.72,.43,.28),.5,.3,.35,'mottle',(.58,.32,.2)); hr=mat((.12,.05,.02),.55,.6,1.5)
    for s in(-1,1): tube([(s*5,0,22),(s*5.4,0,12),(s*5.4,0,3)],[4.6,4.2,4],br,e); ball((s*5.6,-3,2),(4.6,7.6,3.2),mat((.07,.03,.02),.5,.2),e); cyl((s*5.4,0,6),5,2,mat((.75,.62,.45),.9,.5),e,bev=.8)
    # coat profile
    prof=[(13.5,14),(13.2,20),(11.6,28),(12.2,36),(12.8,43),(10.5,49),(5,52.5),(0,53)]
    me=bpy.data.meshes.new('b'); n=64; vs=[(math.sin(i/n*math.tau)*r,-math.cos(i/n*math.tau)*r*.72,z) for r,z in prof for i in range(n)]; fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)]; me.from_pydata(vs,[],fs); o=bpy.data.objects.new('b',me); bpy.context.collection.objects.link(o); u=o.modifiers.new('s','SUBSURF'); u.levels=2; u.render_levels=2; fin(o,g,e)
    bpy.ops.mesh.primitive_torus_add(major_radius=11.8,minor_radius=.95,location=(0,0,28)); o=bpy.context.object; o.scale=(1.03,.76,1); fin(o,mat((.2,.07,.03),.5,.2),e); box((0,-9.6,28),(3.6,1,3),mat((.8,.5,.08),.3,.1),e,bev=.4)
    for x,z,c,r in((-6,41,(.8,.25,.03),.12),(6.4,35.5,(.07,.2,.4),-.1),(-6,22,(.5,.05,.03),.1),(6,20.5,(.8,.5,.08),-.15)): box((x,-8.3 if z>30 else -8.9,z),(3.8,.7,3.8),mat(c,.9,.6,2),e,rot=(0,r,x*.05),bev=.2)
    for z in(33,38,43): cyl((0,-9.2,z),1,.7,br,e,rot=(math.pi/2,0,0),bev=.2)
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
    for i in range(34):
        x=(i%17-8)/8; ry=i//17; y=-6.2*math.cos(x*1.25)+ry*1.2; X=6.3*math.sin(x*1.25); l=11-abs(x)*5.5+R.uniform(-1,1); top=2.4+abs(x)*3.6
        tube([(X,y,top),(X*1.05,y-1.1,top-l*.4),(X*.72,y-.5,top-l)],[.95,1.05,.15],hr,h,4)
    for i in range(70):
        a=R.uniform(.6,math.tau-.6) if i%3 else R.uniform(0,math.tau); t=R.uniform(.1,1.05); p=V((math.sin(a)*math.sin(t)*7,-math.cos(a)*math.sin(t)*6.8+.3,7.8+math.cos(t)*8.3)); d=V((p.x*.4+R.uniform(-1,1),p.y*.4,1.6-t*1.9)); d.normalize()
        tube([p,p+d*1.8+V((0,0,.3)),p+d*3.6+V((R.uniform(-1,1),0,-.6))],[1.25,.95,.1],hr,h,4)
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
    s=bpy.context.scene; s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.cycles.max_bounces=4; s.render.resolution_x=w; s.render.resolution_y=h; s.render.filepath=path; s.view_settings.look='AgX - Medium High Contrast' if s.view_settings.view_transform=='AgX' else 'None'
    import time; t=time.time(); bpy.ops.render.render(write_still=True); print('RENDER',path,round(time.time()-t,1))
