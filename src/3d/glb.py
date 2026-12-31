# uso: python glb.py salida pieza.nivel[.b] ...   -> modelos .glb para el juego en 3D: una malla, una textura de color con sombra propia y otra de brillo
# Unidades del juego: metros (1 unidad de kit.py = 10 cm). Se nombran: 'm' cuerpo, 'v' vidrio, 'p'/'p2' pantallas.
import sys,json,time
from kit import *
import kit,m1,m2,m3,nuevos,repi,numpy as np
OUT=sys.argv[1]
def pelo(o,c1,c2,*a,**k):  # sin hebras: manchas de pelaje en la textura
    M,t,B=nodes('pelo');n=t.nodes.new('ShaderNodeTexNoise');n.inputs['Scale'].default_value=9;n.inputs['Detail'].default_value=8;n.inputs['Roughness'].default_value=.75;co=t.nodes.new('ShaderNodeTexCoord');t.links.new(co.outputs['Object'],n.inputs['Vector']);r=ramp(t,[(.36,c1),(.5,c2),(1,c2)]);t.links.new(n.outputs[0],r.inputs[0]);t.links.new(r.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.95;o.data.materials.clear();o.data.materials.append(M)
m2.fur=pelo
# menos lados: en el teléfono no se notan
_c,_b,_l,_r=kit.cyl,kit.box,kit.lathe,kit.ring
LQ=1;NIT=0 # NIT: el brillo va a tamaño completo (letras del teclado)
def cyl2(a,b,r,ma,bev=.02,n=48,r2=None):return _c(a,b,r,ma,bev if r>.3 else 0,max(8,min(n,int(10+r*14))),r2)
def box2(p,s,ma,bev=.03,rot=(0,0,0),seg=3,taper=None,sub=0):return _b(p,s,ma,bev if min(s)>.12 else 0,rot,1,taper,sub)
def ring2(p,r,w,ma,rot=(90,0,0),n=72,m=20,s=(1,1,1),arc=(0,360)):return _r(p,r,w,ma,rot,max(12,min(n,int(14+r*18))),max(5,min(m,int(5+w*30))),s,arc)
def lathe2(prof,ma,p=(0,0,0),rot=(0,0,0),n=64,sub=0):return _l(prof,ma,p,rot,min(n,28),sub)
for M_ in(kit,m1,m2,m3,nuevos):M_.cyl,M_.box,M_.ring,M_.lathe=cyl2,box2,ring2,lathe2
TRI={'case':27000,'mon':6000,'kb':16000,'mouse':7000,'head':11000,'mic':11000,'cam':9000,'light':6000,'deck':5000,'chair':13000,'desk':5000,'rug':3000,'plant':9000,'neon':5000,'wall':7000,'cpu':3500,'gpu':7000,'ram':4000,'mobo':8000,'ssd':3000,'psu':4000,'cool':9000,'net':5000,'led':5000,'home':8000,'dec':2000,'repi':34000}
NORM={'case','kb','mouse','head','mic','cam','chair'} # con mapa de relieve
RES=dict(rug=2048,repi=2048,case=2048,kb=2048,desk=2048,chair=2048,wall=2048) # el resto, 1024
def fuentes(m):
    """enchufes del material: color, rugosidad, metal, emisión"""
    t=m.node_tree;return t,next((n for n in t.nodes if n.type=='BSDF_PRINCIPLED'),None)
def vidrio(m):
    t,b=fuentes(m)
    if not b:return True
    return b.inputs['Transmission Weight'].default_value>.55 or b.inputs['Alpha'].default_value<.6
def unir(L,nm):
    dg=bpy.context.evaluated_depsgraph_get();N=[]
    for o in L:
        e=o.evaluated_get(dg)
        try:me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=False,depsgraph=dg)
        except Exception:continue
        if not me or not len(me.polygons):continue
        me.transform(o.matrix_world);N.append(me)
        if o.matrix_world.determinant()<0:me.flip_normals()
    N=[bpy.data.objects.new(nm,me) for me in N];[bpy.context.scene.collection.objects.link(n) for n in N] # al final: enlazar uno por uno rehace la escena cada vez
    if not N:return None
    bpy.ops.object.select_all(action='DESELECT');[n.select_set(True) for n in N];bpy.context.view_layer.objects.active=N[0]
    if len(N)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=nm;return o
def tris(o):o.data.calc_loop_triangles();return len(o.data.loop_triangles)
def pix(im):a=np.empty(im.size[0]*im.size[1]*4,np.float32);im.pixels.foreach_get(a);return a.reshape(im.size[1],im.size[0],4)
def hornear(o,R,ao=20,dist=1.2,nor=False):
    """color x sombra propia, rugosidad+metal y emisión en imágenes"""
    s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.device='CPU';s.render.threads_mode='FIXED';s.render.threads=int(os.environ.get('TH','1'));s.cycles.use_denoising=False;s.view_settings.view_transform='Standard'
    if not s.world:s.world=bpy.data.worlds.new('w')
    s.world.light_settings.distance=dist
    ms=[]
    for i,sl in enumerate(o.material_slots):
        if sl.material is None:sl.material=mat('#888888')
        c=sl.material.copy();sl.material=c;t,b=fuentes(c);out=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL');e=t.nodes.new('ShaderNodeEmission');ti=t.nodes.new('ShaderNodeTexImage');ms.append((t,b,out,e,ti))
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    def canal(nm,fn,tipo='EMIT',spp=1,Z=R):
        im=bpy.data.images.new(nm,Z,Z,alpha=False,float_buffer=True);im.colorspace_settings.name='Non-Color'
        for t,b,out,e,ti in ms:
            ti.image=im;t.nodes.active=ti;[setattr(n,'select',n==ti) for n in t.nodes]
            for l in list(e.inputs[0].links):t.links.remove(l)
            if fn:
                v=fn(b)
                if isinstance(v,tuple):e.inputs[0].default_value=v
                else:t.links.new(v,e.inputs[0])
                t.links.new(e.outputs[0],out.inputs['Surface'])
            else:t.links.new(b.outputs[0],out.inputs['Surface'])
        s.cycles.samples=spp;bpy.ops.object.bake(type=tipo,margin=6,use_clear=True);return pix(im)
    def so(n):
        def f(b):
            i=b.inputs[n]
            if i.is_linked:return i.links[0].from_socket
            v=i.default_value;return tuple(v) if hasattr(v,'__len__') else (v,v,v,1)
        return f
    A=canal('A',so('Base Color'));Ro=canal('R',so('Roughness'));Me=canal('M',so('Metallic'))
    # la emisión se guarda en 0..1 y el juego la multiplica
    hayE=any(b.inputs['Emission Strength'].default_value>.05 for _,b,*_ in ms);E=canal('E',lambda b:(so('Emission Color')(b) if b.inputs['Emission Strength'].default_value>.05 else (0,0,0,1))) if hayE else None
    O=canal('O',None,'AO',ao,min(R,max(512,R//4)))[...,:1]
    if len(O)<R:from scipy.ndimage import zoom;O=zoom(O[...,0],R/len(O),order=1,grid_mode=True,mode='nearest')[...,None] # la sombra es suave: se hornea chica
    Nn=canal('N',None,'NORMAL',4)[...,:3] if nor else None
    return A[...,:3],Ro[...,:1],Me[...,:1],E[...,:3] if hayE else None,np.clip(O,0,1),Nn
def srgb(a):a=np.clip(a,0,1);return np.where(a<=.0031308,a*12.92,1.055*a**(1/2.4)-.055)
def desenfoque(a,k=1):
    for _ in range(k):a=(a+np.roll(a,1,0)+np.roll(a,-1,0)+np.roll(a,1,1)+np.roll(a,-1,1))/5
    return a
def imagen(nm,a,cs='sRGB',R=None):
    h,w=a.shape[:2];im=bpy.data.images.new(nm,w,h,alpha=False);im.colorspace_settings.name=cs;p=np.ones((h,w,4),np.float32);p[...,:3]=a;im.pixels.foreach_set(p.ravel())
    if R and R<w:im.scale(R,R)
    im.pack();return im
def final(o,nm,A,Ro,Me,E,O,Nn,R,roR=None):
    M,t,b=nodes(nm);L=t.links.new;O=desenfoque(O,1)
    ti=t.nodes.new('ShaderNodeTexImage');ti.image=imagen(nm+'_c',srgb(A*(.25+.75*O)));L(ti.outputs[0],b.inputs['Base Color'])
    q=np.concatenate([O,Ro,Me],-1);tr=t.nodes.new('ShaderNodeTexImage');tr.image=imagen(nm+'_r',q,'Non-Color',roR or R//2);se=t.nodes.new('ShaderNodeSeparateColor');L(tr.outputs[0],se.inputs[0]);L(se.outputs[1],b.inputs['Roughness']);L(se.outputs[2],b.inputs['Metallic'])
    if E is not None:te=t.nodes.new('ShaderNodeTexImage');te.image=imagen(nm+'_e',srgb(E),'sRGB',R if NIT else R//2);L(te.outputs[0],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=1
    if Nn is not None:tn=t.nodes.new('ShaderNodeTexImage');tn.image=imagen(nm+'_n',Nn,'Non-Color');nm_=t.nodes.new('ShaderNodeNormalMap');L(tn.outputs[0],nm_.inputs['Color']);L(nm_.outputs[0],b.inputs['Normal'])
    if 'esc' in o.data.uv_layers:o.data.uv_layers.remove(o.data.uv_layers['esc'])
    o.data.materials.clear();o.data.materials.append(M)
    for p in o.data.polygons:p.material_index=0
def desplegar(o,ang=60,marg=.003):
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    for u in [u for u in o.data.uv_layers if u.name!='esc']:o.data.uv_layers.remove(u)
    o.data.uv_layers.active=o.data.uv_layers.new(name='UVMap');o.data.uv_layers['UVMap'].active_render=True;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=R(ang),island_margin=marg,area_weight=.3);bpy.ops.object.mode_set(mode='OBJECT')
def reducir(o,meta):
    n=tris(o)
    if n>meta:
        m=o.modifiers.new('d','DECIMATE');m.ratio=meta/n;bpy.context.view_layer.objects.active=o;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
    o.data.validate();o.data.shade_smooth();o.data.set_sharp_from_angle(angle=R(38))
def uvpant(o):  # la pantalla usa su rectángulo completo
    me=o.data;V=[v.co for v in me.vertices];x0,x1=min(v.x for v in V),max(v.x for v in V);z0,z1=min(v.z for v in V),max(v.z for v in V)
    for u in list(me.uv_layers):me.uv_layers.remove(u)
    u=me.uv_layers.new(name='UVMap')
    for l in me.loops:c=me.vertices[l.vertex_index].co;u.data[l.index].uv=((c.x-x0)/(x1-x0),(c.z-z0)/(z1-z0))
def exportar(objs,path,q=82):
    S=Matrix.Scale(.1,4);bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        if o:o.data.transform(S);o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',use_selection=True,export_image_format='WEBP',export_image_quality=q,export_yup=True,export_apply=False,export_animations=False,export_skins=False,export_morph=False,export_texcoords=True,export_normals=True,export_vertex_color='ACTIVE')
def pieza(k,n,v):
    if k=='case':
        m1.FANS.clear();(m3.gab(n) if n else m1.case(n,0,False));return
    {'mon':m1.monitor,'kb':m3.tecl,'mic':m3.micro,'mouse':m3.raton,'head':m3.cascos,'deck':m1.deck,'cam':m3.camar,'chair':m3.silla,'repi':repi.repi,'light':m1.light}.get(k,getattr(m2,k,None))(n,v)
def main():
    global NIT
    for it in sys.argv[2:]:
        t0=time.time();k,n,*b=it.split('.');n=int(n);NIT=k=='kb';nm=f'{k}{n}'+('b' if b else '')
        try:
            reset();random.seed(n*7+3);pieza(k,n,1 if b else 0);bpy.context.view_layer.update()
            L=[o for o in bpy.context.scene.objects if o.type in('MESH','CURVE','FONT')]
            for o in L:
                if o.type=='FONT':o.data.resolution_u=2
            P1,P2,V,B=[],[],[],[]
            if L and all('scan' in o for o in L): # ya trae sus fotos: solo se achican y se junta
                T=sum(tris(o) for o in L);meta=TRI.get(k,9000)
                for o in L:
                    if T>meta:bpy.context.view_layer.objects.active=o;d=o.modifiers.new('d','DECIMATE');d.ratio=meta/T;bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.ops.object.modifier_apply(modifier='d')
                    for s_ in o.material_slots:
                        t,b=fuentes(s_.material)
                        for l in list(b.inputs['Normal'].links):t.links.remove(l)
                bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in L];bpy.context.view_layer.objects.active=L[0]
                if len(L)>1:bpy.ops.object.join()
                m=bpy.context.view_layer.objects.active;m.name='m';m.data.shade_smooth()
                for im in bpy.data.images:
                    if im.size[0]>1024 or 'arm' in im.name and im.size[0]>256:z=256 if 'arm' in im.name else 1024;im.scale(z,z);im.pack()
                exportar([m],f'{OUT}/{nm}.glb');json.dump({'t':tris(m)},open(f'{OUT}/{nm}.json','w'));print('OK',it,tris(m),os.path.getsize(f'{OUT}/{nm}.glb')//1024,'KB',flush=True);continue
            for o in L:
                ms=[s.material for s in o.material_slots if s.material]
                if k=='mon' and ms and (ms[0].name.startswith('scr') or n==0 and len(L) and ms[0]==kit._m.get(('#0c1712',.06,0,0,0,1,0,60,0,0,1,.5,0,1.45))):(P2 if (o.matrix_world.translation.x>4) else P1).append(o)
                elif ms and all(vidrio(m) for m in ms):V.append(o)
                else:B.append(o)
            T_=[o for o in B if o.type=='FONT' or 'fijo' in o];TX=unir(T_,'tx') if T_ else None;m=unir([o for o in B if o not in T_],'m');v=unir(V,'v');p=unir(P1,'p');p2=unir(P2,'p2');[bpy.data.objects.remove(o) for o in L];reducir(m,max(1500,TRI.get(k,6000)-(tris(TX) if TX else 0)));
            if TX:TX.data.shade_smooth();TX.data.set_sharp_from_angle(angle=R(38));bpy.ops.object.select_all(action='DESELECT');TX.select_set(True);m.select_set(True);bpy.context.view_layer.objects.active=m;bpy.ops.object.join()
            Rz=1024 if it in('repi.1','repi.2','repi.3','wall.3') else RES.get(k,1024);desplegar(m);final(m,'m',*hornear(m,Rz,nor=k in NORM and (n>0 or k=='chair')),Rz)
            if v:
                reducir(v,900);M,t,bs=nodes('v');bs.inputs['Base Color'].default_value=(.004,.005,.007,1);bs.inputs['Alpha'].default_value=.2;bs.inputs['Roughness'].default_value=.04;v.data.materials.clear();v.data.materials.append(M)
                for u in list(v.data.uv_layers):v.data.uv_layers.remove(u)
            for q in(p,p2):
                if q:
                    uvpant(q);M,t,bs=nodes(q.name);q.data.materials.clear();q.data.materials.append(M)
                    for f in q.data.polygons:f.material_index=0
            exportar([m,v,p,p2],f'{OUT}/{nm}.glb');ex={'t':tris(m)}
            if k=='case':ex['f']=[[round(q/10,4) for q in f[:4]]+list(f[4:]) for f in m1.FANS] # 5.º: 1 mira a la derecha, 2 hacia arriba
            json.dump(ex,open(f'{OUT}/{nm}.json','w'));print('OK',it,ex['t'],round(time.time()-t0,1),os.path.getsize(f'{OUT}/{nm}.glb')//1024,'KB',flush=True)
        except Exception:
            import traceback;print('FALLO',it,traceback.format_exc()[-700:],flush=True)
if __name__=='__main__':main()
