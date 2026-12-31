import sys; from lib import *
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
