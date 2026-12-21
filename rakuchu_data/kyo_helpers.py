
import bpy, math, random, bmesh, json
D="/Users/atsuko/Desktop/funaki_byobu/rakuchu_data/"
BB=(135.735,34.978,135.792,35.032)
LON0=(BB[0]+BB[2])/2; LAT0=(BB[1]+BB[3])/2
KX=math.cos(math.radians(LAT0))*111320/100; KY=110574/100
def P(lon,lat): return ((lon-LON0)*KX,(lat-LAT0)*KY)
XE=(135.7765-LON0)*KX
def H(x,y):
    d=x-XE+ (y*0.05)
    if d<=0: return 0.0
    n=0.25*math.sin(y*0.55)+0.18*math.sin(y*1.3+x*0.7)
    return min(3.6, 0.32*d + (n if d>2 else n*d/2))
def mat(name,rgb,rough=0.8,metal=0.0,emit=None):
    m=bpy.data.materials.get(name) or bpy.data.materials.new(name)
    m.use_nodes=True; b=[n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED"][0]
    b.inputs["Base Color"].default_value=(*rgb,1); b.inputs["Roughness"].default_value=rough; b.inputs["Metallic"].default_value=metal
    m.diffuse_color=(*rgb,1); return m
def coll(name):
    C=bpy.data.collections.get(name) or bpy.data.collections.new(name)
    if C.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(C)
    return C
def clearcoll(C):
    for o in list(C.objects): bpy.data.objects.remove(o)
def box(bm,cx,cy,z0,L,W,Hh,a=0):
    ca,sa=math.cos(a),math.sin(a)
    T=lambda u,v,z:(cx+u*ca-v*sa,cy+u*sa+v*ca,z)
    b=[bm.verts.new(T(u,v,z)) for z in (z0,z0+Hh) for (u,v) in ((-L/2,-W/2),(L/2,-W/2),(L/2,W/2),(-L/2,W/2))]
    return [bm.faces.new([b[i] for i in f]) for f in [(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)]]
def roof(bm,cx,cy,z0,L,W,rh,a=0,ov=0.02,hip=0.0):
    ca,sa=math.cos(a),math.sin(a)
    T=lambda u,v,z:(cx+u*ca-v*sa,cy+u*sa+v*ca,z)
    e=[bm.verts.new(T(u,v,z0)) for (u,v) in ((-L/2-ov,-W/2-ov),(L/2+ov,-W/2-ov),(L/2+ov,W/2+ov),(-L/2-ov,W/2+ov))]
    r1=bm.verts.new(T(-L/2+hip,0,z0+rh)); r2=bm.verts.new(T(L/2-hip,0,z0+rh))
    return [bm.faces.new(f) for f in [(e[0],e[1],r2,r1),(e[2],e[3],r1,r2),(e[0],r1,e[3]),(e[1],e[2],r2)]]
def finish(bm,name,C,mats):
    for x in list(C.objects):
        if x.name==name: bpy.data.objects.remove(x)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for m in mats: me.materials.append(m)
    o=bpy.data.objects.new(name,me); C.objects.link(o); return o
def ribbon(bm,pts,w,zoff=0.01,mi=0):
    L=len(pts); 
    if L<2: return
    lv=[];rv=[]
    for i in range(L):
        a=pts[max(0,i-1)]; b=pts[min(L-1,i+1)]
        dx,dy=b[0]-a[0],b[1]-a[1]; dd=math.hypot(dx,dy) or 1
        nx,ny=-dy/dd*w/2,dx/dd*w/2
        x,y=pts[i]
        lv.append(bm.verts.new((x+nx,y+ny,H(x+nx,y+ny)+zoff))); rv.append(bm.verts.new((x-nx,y-ny,H(x-nx,y-ny)+zoff)))
    for i in range(L-1):
        f=bm.faces.new((lv[i],rv[i],rv[i+1],lv[i+1])); f.material_index=mi
def osm():
    return json.load(open(D+"osm.json"))["elements"]
