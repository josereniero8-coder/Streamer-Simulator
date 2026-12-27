# Materiales de foto y modelos escaneados (Poly Haven, CC0) para la casa. Lo usan detalle.py y pasillo.py.
# PH = carpeta con m/<modelo>/<modelo>.gltf y t/<textura>_d|n|a.jpg (las baja baja.py).
# Cada cara guarda: uv 0 = textura repetida en metros (o su lugar en el atlas), color de vértice = tinte + rugosidad, y después uv 1 = luz.
from kit import *
import kit,glb,numpy as np
from glb import tris,pix,srgb
PH=os.environ.get('PH','/tmp/ph');TX=os.environ.get('TX',PH+'/f')
# familia: textura, metros por repetición, contraste del dibujo, lado en px, (rugosidad mínima)
FAM=dict(mad=('oak_veneer_01',1.1,1,1024),tel=('rough_linen',.42,1.6,512),lan=('wool_boucle',.55,1,1024),alf=('poly_wool_herringbone',.34,1.4,512),pin=('painted_plaster_wall',1.3,.22,512),mar=('painted_plaster_wall',1.0,.6,512))
MED={} # color medio de cada textura, lineal
ESC_=dict(cardboard_box_01=512,book_encyclopedia_set_01_cover=512,book_encyclopedia_set_01_paper=128,side_table_01=512,alarm_clock_01=256,hanging_picture_frame_01=128,hanging_picture_frame_01_artwork=512,hanging_picture_frame_02=128,hanging_picture_frame_02_artwork=512,vintage_electric_kettle=512,food_apple_01=128,lemon=128,bananas=256,wooden_bowl_01=256,wooden_cutting_board=256,pot_enamel_01=512,brass_pan_01=256,potted_plant_04=512,potted_plant_02_leaves=512,potted_plant_02_pot=256,gamepad=256,boombox=512,vintage_suitcase_02=256,wicker_basket_01=256,rubber_boots=128,wall_clock=256,jug_01=256,metal_trash_can=256,ceramic_vase_03=256,tea_set_01=256,multi_cleaner_bottle=256,standing_picture_frame_01=128,standing_picture_frame_01_artwork=128,wooden_spoon=128)
AT=2048
def _acomoda():
    """de mayor a menor en orden Z: con lados potencia de 2 no queda ningún hueco"""
    P={};c=0
    for k,s in sorted(ESC_.items(),key=lambda q:-q[1]):
        n=(s//128)**2;x=sum((c>>2*i&1)<<i for i in range(8))*128;y=sum((c>>2*i+1&1)<<i for i in range(8))*128;c+=n
        if c>(AT//128)**2:raise SystemExit('el atlas no alcanza: '+k)
        P[k]=(x,y,s)
    return P
SIT=_acomoda()
def lin(a):return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4)
def _abre(f,s=None):
    from PIL import Image
    im=Image.open(f).convert('RGB');im=im.resize((s,s),Image.LANCZOS) if s and im.size!=(s,s) else im;return np.asarray(im,np.float32)/255
def texturas(extra=True):
    """prepara los .webp del juego: color y (relieve x, relieve y, rugosidad)"""
    from PIL import Image;os.makedirs(TX,exist_ok=True)
    def guarda(n,d,q=88):Image.fromarray((np.clip(d,0,1)*255+.5).astype(np.uint8)).save(f'{TX}/{n}.webp',quality=q,method=6)
    for k,(t,_,co,s) in FAM.items():
        d=lin(_abre(f'{PH}/t/{t}_d.jpg',s));m=d.mean((0,1))
        if k in('tel','alf','pin','mar'):g=d.mean(-1,keepdims=True)/d.mean();d=np.repeat(np.clip(1+(g-1)*co,.3,1.7)*.5,3,-1) # gris: el color lo pone cada cosa
        if k=='mad':l=d.mean(-1,keepdims=True);d=l+(d-l)*.72;d=d.mean((0,1))*1.08+(d-d.mean((0,1)))*.75 # roble natural, menos naranja
        guarda('f-'+k,srgb(d));n=_abre(f'{PH}/t/{t}_n.jpg',s);r=_abre(f'{PH}/t/{t}_a.jpg',s)[...,1:2] if os.path.exists(f'{PH}/t/{t}_a.jpg') else n[...,2:]*0+.8;r=np.clip(r/r.mean()*.8,0,1) if k in('pin','mar') else r;guarda(f'f-{k}-n',np.concatenate([n[...,:2],r],-1),92)
    # atlas de los modelos escaneados; el cuadro grande lleva una foto de verdad
    global CUADRO;CUADRO=Image.open(f'{PH}/cuadro.jpg').convert('RGB') if os.path.exists(f'{PH}/cuadro.jpg') else None
    A=np.zeros((AT,AT,4),np.float32);A[...,3]=1;N=np.zeros((AT,AT,3),np.float32)+.5
    for k,(x,y,s) in SIT.items():
        q=IMG[k] if k in IMG else None
        if not q:continue
        D=pix(q[0]);D=Image.fromarray((np.clip(D[::-1],0,1)*255).astype(np.uint8),'RGBA')
        if q[3] is not None:a=Image.fromarray((np.clip(pix(q[3])[::-1][...,3 if q[3]==q[0] else 0],0,1)*255).astype(np.uint8)).resize(D.size)
        else:a=None
        D=np.asarray(D.convert('RGB').resize((s,s),Image.LANCZOS),np.float32)/255
        if a is not None:al=np.asarray(a.resize((s,s),Image.LANCZOS),np.float32)/255;w=(al>.5)[...,None];M_=(D*w).sum((0,1))/max(1,w.sum());D=np.where(w,D,M_);A[y:y+s,x:x+s,3]=al
        if k=='hanging_picture_frame_01_artwork' and CUADRO:D=np.asarray(CUADRO.resize((s,s),Image.LANCZOS),np.float32)/255
        A[y:y+s,x:x+s,:3]=D;f=lambda im:np.asarray(Image.fromarray((np.clip(pix(im)[::-1][...,:3],0,1)*255).astype(np.uint8)).resize((s,s),Image.LANCZOS),np.float32)/255
        n=f(q[1]) if q[1] else np.full((s,s,3),(.5,.5,1),np.float32);r=f(q[2])[...,1:2] if q[2] else n[...,:1]*0+.6;N[y:y+s,x:x+s]=np.concatenate([n[...,:2],r],-1)
    Image.fromarray((A*255+.5).astype(np.uint8)).save(f'{TX}/f-esc.webp',quality=86,method=6,exact=True);Image.fromarray((N*255+.5).astype(np.uint8)).resize((AT//2,AT//2),Image.LANCZOS).save(f'{TX}/f-esc-n.webp',quality=90,method=6)
def suelos():
    """piso, pared de ladrillo y de tablas, y azulejos"""
    from PIL import Image
    def g(n,t,s,q=86,gris=0,k=1,sat=1,co=1):
        d=lin(_abre(f'{PH}/t/{t}_d.jpg',s));l=d.mean(-1,keepdims=True);d=l+(d-l)*sat
        if gris:m=np.percentile(l,90)/gris;d=np.repeat(np.clip(l.mean()+(l-l.mean())*co,0,None)/m,3,-1)
        Image.fromarray((np.clip(srgb(d*k),0,1)*255+.5).astype(np.uint8)).save(f'{TX}/{n}.webp',quality=q,method=6);z=_abre(f'{PH}/t/{t}_n.jpg',s);Image.fromarray((z*255+.5).astype(np.uint8)).save(f'{TX}/{n}-n.webp',quality=88,method=6)
    g('t-piso','laminate_floor_02',2048,88,k=1.0,sat=1.15);g('t-lad','whitewashed_brick',1024,84,gris=.92,co=1);g('t-mad','white_planks_clean',1024,84,gris=.95);g('t-azu','long_white_tiles',1024,86,k=1.25,sat=.45);g('t-los','grey_tiles',1024,84,k=3.2,sat=.45);g('t-aje','floor_tiles_06',1024,84,k=1.15)
# ---- modelos escaneados
IMG={};_M={}
def _imgs(m):
    t=m.node_tree;b=next(n for n in t.nodes if n.type=='BSDF_PRINCIPLED')
    def de(k):
        i=b.inputs[k]
        for _ in range(4):
            if not i.is_linked:return None
            n=i.links[0].from_node
            if n.type=='TEX_IMAGE':return n.image
            i=next((q for q in n.inputs if q.is_linked),None)
            if i is None:return None
    return de('Base Color'),de('Normal'),de('Roughness'),de('Alpha')
def modelo(n,parte=None,tri=3000):
    k=(n,parte,tri)
    if k in _M:return _M[k]
    S0=bpy.context.scene;A=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/m/{n}/{n}.gltf');bpy.context.view_layer.update();L=[o for o in bpy.data.objects if o not in A];N=[]
    for o in L:
        if o.type!='MESH' or parte and not re.search(parte,o.name):continue
        me=o.data.copy();me.transform(o.matrix_world);bm=bmesh.new();bm.from_mesh(me);D=[]
        cl={i:(m.name.split('.')[0] if m else '') for i,m in enumerate(me.materials)};cl={i:c if c in ESC_ else n if n in ESC_ and c.startswith('Material') else '' for i,c in cl.items()}
        for f in bm.faces:
            if cl.get(f.material_index) not in ESC_:D.append(f)
        bmesh.ops.delete(bm,geom=D,context='FACES');bm.to_mesh(me);bm.free()
        for i,m in enumerate(me.materials):
            c=cl[i]
            if c not in ESC_:continue
            if c not in IMG:
                q=_imgs(m);[im.pack() for im in q if im and not im.packed_file];IMG[c]=q
                for im in q:
                    if im:im.use_fake_user=True
            me.materials[i]=mesc(c)
        if len(me.polygons):N.append(me)
    for o in L:bpy.data.objects.remove(o)
    N=[bpy.data.objects.new(n,m) for m in N];[S0.collection.objects.link(o) for o in N];bpy.ops.object.select_all(action='DESELECT');[o.select_set(True) for o in N];bpy.context.view_layer.objects.active=N[0]
    if len(N)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;q=tris(o)
    if q>tri:m=o.modifiers.new('d','DECIMATE');m.ratio=tri/q;bpy.ops.object.modifier_apply(modifier='d')
    o.data.shade_smooth();o.data.set_sharp_from_angle(angle=R(50));me=o.data;me.use_fake_user=True;bpy.data.objects.remove(o);_M[k]=me;return me
def mesc(c):
    k=('esc',c)
    if k not in kit._m:
        M,t,b=nodes('esc');M['esc']=c;kit._m[k]=M;q=IMG[c];ti=t.nodes.new('ShaderNodeTexImage');ti.image=q[0];at_=t.nodes.new('ShaderNodeAttribute');at_.attribute_name='Color';mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1;t.links.new(ti.outputs[0],mx.inputs[6]);t.links.new(at_.outputs[0],mx.inputs[7]);t.links.new(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6
        if q[3]:ta=t.nodes.new('ShaderNodeTexImage');ta.image=q[3];t.links.new(ta.outputs['Alpha' if q[3]==q[0] else 'Color'],b.inputs['Alpha']);M['hoja']=1
    return kit._m[k]
def esc(n,p,rz=0,s=1,tri=3000,parte=None,rot=None,col='#ffffff',centro=False):
    """pone un modelo escaneado a tamaño real por s; centro: lleva su base al punto p"""
    me=modelo(n,parte,tri);o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o)
    if PAR[0]:o.parent=PAR[0]
    s=(s,s,s) if not isinstance(s,tuple) else s;M=Matrix.Translation(p)@Euler([R(v) for v in(rot or (0,0,rz))]).to_matrix().to_4x4()@Matrix.Diagonal((*[10*v for v in s],1))
    if centro:V=[v.co for v in me.vertices];M=M@Matrix.Translation(-Vector([(min(v[i] for v in V)+max(v[i] for v in V))/2 if i<2 else min(v[i] for v in V) for i in range(3)]))
    o.matrix_local=M;o['tinte']=col;return o
# ---- de los materiales de kit a las familias
def _familia(m):
    """(familia, tinte lineal, rugosidad, eje de la veta, emisión)"""
    n=m.name.split('.')[0]
    if n=='esc':return('hoj' if m.get('hoja') else 'esc',(1,1,1),1,None,0)
    k=next((k for k,v in kit._m.items() if v==m),None)
    if n=='wood':
        c=np.array(hx(k[2])[:3])/np.array(hx('#c9995f')[:3]);return('mad',tuple(np.clip(c,.05,1.25)),.75 if k[5]>.5 else .62,'XYZ'.index(k[6]),0)
    if n=='tela':return(k[4] if len(k)>4 else 'tel',hx(k[1])[:3],1,None,0)
    if n=='mar':return('mar',hx(k[1])[:3],.32,None,0)
    b=next(q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED');return('pin',tuple(b.inputs['Base Color'].default_value)[:3],b.inputs['Roughness'].default_value,None,b.inputs['Emission Strength'].default_value)
def marmol(c='#ded9cf'):
    k=('mar',c)
    if k not in kit._m:M,t,b=nodes('mar');b.inputs['Base Color'].default_value=hx(c);kit._m[k]=M
    return kit._m[k]
def paño(c,fam='tel'):
    """tela de foto: tel lino, lan lana a cuadros, alf alfombra"""
    k=('tela',c,None,0,fam)
    if k not in kit._m:M,t,b=nodes('tela');b.inputs['Base Color'].default_value=hx(c);kit._m[k]=M
    return kit._m[k]
_F={}
def mfam(f,e=0):
    k=(f,round(e,2))
    if k in _F:return _F[k]
    M,t,b=nodes(f);L=t.links.new;ti=t.nodes.new('ShaderNodeTexImage');a=t.nodes.new('ShaderNodeAttribute');a.attribute_name='Color';im=bpy.data.images.load(f'{TX}/f-{f if f!="hoj" else "esc"}.webp',check_existing=True);ti.image=im;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='UVMap';L(u.outputs[0],ti.inputs[0]);mx=t.nodes.new('ShaderNodeMix');mx.data_type='RGBA';mx.blend_type='MULTIPLY';mx.inputs[0].default_value=1
    g=t.nodes.new('ShaderNodeVectorMath');g.operation='SCALE';g.inputs[3].default_value=2 if f in('tel','alf','pin','mar') else 1;L(ti.outputs[0],g.inputs[0]);L(g.outputs[0],mx.inputs[6]);L(a.outputs[0],mx.inputs[7]);L(mx.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6
    if f=='hoj':L(ti.outputs[1],b.inputs['Alpha'])
    if e>.01:L(mx.outputs[2],b.inputs['Emission Color']);b.inputs['Emission Strength'].default_value=e
    M['fam']=f;_F[k]=M;return M
_ale=random.Random(4)
def unir(L,nm):
    """junta objetos: pasa cada cara a su familia con textura en metros, tinte y rugosidad, y le da un primer uv de luz"""
    bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();N=[];Li=[]
    for o in L:
        e=o.evaluated_get(dg)
        try:me=bpy.data.meshes.new_from_object(e,preserve_all_data_layers=False,depsgraph=dg)
        except Exception:continue
        if not me or not len(me.polygons):continue
        ms=[m for m in me.materials]
        if ms and ms[0] and ms[0].name.split('.')[0] in('cromo','vidrio','espejo'):
            me.transform(o.matrix_world);N.append(me);Li.append(0)
            if o.matrix_world.determinant()<0:me.flip_normals()
            continue
        eq=o.matrix_world.to_3x3();me.transform(o.matrix_world)
        if o.matrix_world.determinant()<0:me.flip_normals()
        if not ms:ms=[mat('#cccccc')];me.materials.append(ms[0])
        I=[_familia(m or mat('#cccccc')) for m in ms];nl=len(me.loops);co=np.empty(len(me.vertices)*3,np.float32);me.vertices.foreach_get('co',co);co=co.reshape(-1,3)/10
        vi=np.empty(nl,np.int32);me.loops.foreach_get('vertex_index',vi);tot=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('loop_total',tot);no=np.empty(len(me.polygons)*3,np.float32);me.polygons.foreach_get('normal',no);no=no.reshape(-1,3);mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi);mi=np.minimum(mi,len(ms)-1);pl=np.repeat(np.arange(len(me.polygons)),tot)
        uvv=me.uv_layers.get('UVMap') or (me.uv_layers[0] if len(me.uv_layers) else None);U0=np.zeros(nl*2,np.float32)
        if uvv:uvv.data.foreach_get('uv',U0)
        U0=U0.reshape(-1,2);U=np.zeros((nl,2),np.float32);C=np.ones((nl,4),np.float32);tin=np.array(hx(o['tinte'])[:3]) if 'tinte' in o else 1;P=co[vi];nx=np.abs(no)[pl].argmax(1);of=(_ale.random(),_ale.random());j=1+(_ale.random()-.5)*.16;propio='tela_uv' in o
        for q,(f,c,ru,ax,em) in enumerate(I):
            w=mi[pl]==q
            if not w.any():continue
            if f in('esc','hoj'):
                x,y,s=SIT[ms[q]['esc']];g=3/s;v=np.clip(U0[w],0,1);U[w]=np.stack([(x+s*(g+(1-2*g)*v[:,0]))/AT,1-(y+s*(1-(g+(1-2*g)*v[:,1])))/AT],-1);C[w,:3]=tin;continue
            m=FAM[f][1];C[w,:3]=np.array(c)*(j if f=='mad' else 1);C[w,3]=ru
            if propio:U[w]=U0[w]/m+of;continue
            if ax is not None:e_=[0,0,0];e_[ax]=1;v=eq@Vector(e_);ax=max(range(3),key=lambda k:abs(v[k]))
            for k in range(3):
                z=w&(nx==k)
                if not z.any():continue
                a,b=[r for r in range(3) if r!=k]
                if ax is not None and a==ax:a,b=b,a # la veta va a lo largo de v
                U[z]=np.stack([P[z,a],P[z,b]],-1)/m+of
        for u in list(me.uv_layers):me.uv_layers.remove(u)
        for c in list(me.color_attributes):me.color_attributes.remove(c)
        me.uv_layers.new(name='UVMap').data.foreach_set('uv',U.ravel());esca=all(i[0] in('esc','hoj') for i in I) or propio;lu=me.uv_layers.new(name='Luz')
        lu.data.foreach_set('uv',U0.ravel());ca=me.color_attributes.new('Color','FLOAT_COLOR','CORNER');ca.data.foreach_set('color',C.ravel());me.materials.clear();[me.materials.append(mfam(i[0],i[4])) for i in I];me.polygons.foreach_set('material_index',mi);N.append(me);Li.append(1 if esca else 2)
    if not N:return None
    N=[bpy.data.objects.new(nm,me) for me in N];[bpy.context.scene.collection.objects.link(n) for n in N]
    # lo escaneado y las telas: las caras cuyo uv no tiene área (bordes del grosor) se despliegan aparte, así ni se estiran ni se pisan las dos capas
    de=[]
    for n,l in zip(N,Li):
        me=n.data;np_=len(me.polygons)
        if l!=1:continue
        me.calc_loop_triangles();nt=len(me.loop_triangles);tl=np.empty(nt*3,np.int32);me.loop_triangles.foreach_get('loops',tl);tp=np.empty(nt,np.int32);me.loop_triangles.foreach_get('polygon_index',tp);u=np.empty(len(me.loops)*2,np.float32);me.uv_layers['Luz'].data.foreach_get('uv',u);u=u.reshape(-1,2)[tl].reshape(-1,3,2);a_,b_=u[:,1]-u[:,0],u[:,2]-u[:,0];au=np.bincount(tp,np.abs(a_[:,0]*b_[:,1]-a_[:,1]*b_[:,0]),np_);a3=np.empty(np_,np.float32);me.polygons.foreach_get('area',a3);r=au/np.maximum(a3,1e-9);x=r<np.median(r[r>0] if (r>0).any() else [1])*.02
        if x.any():me.polygons.foreach_set('select',x);de.append(n)
    if de:
        bpy.ops.object.select_all(action='DESELECT')
        for n in de:n.data.uv_layers.active=n.data.uv_layers['Luz'];n.select_set(True)
        bpy.context.view_layer.objects.active=de[0];bpy.context.tool_settings.mesh_select_mode=(False,False,True);bpy.ops.object.mode_set(mode='EDIT');bpy.ops.uv.smart_project(angle_limit=R(60),island_margin=0);bpy.ops.object.mode_set(mode='OBJECT');print('caras sin uv',len(de))
    pr=[n for n,l in zip(N,Li) if l==2] # lo modelado a mano se despliega ahora; lo escaneado ya trae buenas islas
    if pr:
        for n in pr:
            if not n.data.polygons[0].use_smooth or 1:n.data.shade_smooth();n.data.set_sharp_from_angle(angle=R(38))
            n.data.uv_layers.active=n.data.uv_layers['Luz']
        bpy.ops.object.select_all(action='DESELECT');[n.select_set(True) for n in pr];bpy.context.view_layer.objects.active=pr[0];bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.smart_project(angle_limit=R(60),island_margin=0);bpy.ops.object.mode_set(mode='OBJECT')
    bpy.ops.object.select_all(action='DESELECT');[n.select_set(True) for n in N];bpy.context.view_layer.objects.active=N[0]
    if len(N)>1:bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active;o.name=nm;return o
def empaca(o,marg=.0018):
    """acomoda todas las islas de luz a la misma escala"""
    me=o.data;me.uv_layers.active=me.uv_layers['Luz'];bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.mode_set(mode='EDIT');bpy.ops.mesh.select_all(action='SELECT');bpy.ops.uv.select_all(action='SELECT');bpy.ops.uv.average_islands_scale();bpy.ops.uv.pack_islands(margin=marg,margin_method='ADD',rotate=True,shape_method='AABB');bpy.ops.object.mode_set(mode='OBJECT')
def cierra(o):
    """para exportar: un material por familia, sin nodos de horno"""
    me=o.data;fa=[m.get('fam') if m else None for m in me.materials]
    if not any(fa):return False
    F=sorted({f for f in fa if f});mi=np.empty(len(me.polygons),np.int32);me.polygons.foreach_get('material_index',mi);mi=np.array([F.index(f) if f else 0 for f in fa],np.int32)[mi];me.materials.clear()
    for f in F:M=bpy.data.materials.new(f);M.name=f;me.materials.append(M)
    me.polygons.foreach_set('material_index',mi);me.color_attributes.active_color_index=0;me.color_attributes.render_color_index=0;return True
import re
if __name__=='__main__': # python foto.py  -> prepara las texturas y el atlas en TX
    reset()
    for n in sorted(os.listdir(PH+'/m')):
        if any(k.startswith(n) for k in ESC_):modelo(n,None,10**9)
    print('sin imagen:',[k for k in ESC_ if k not in IMG]);texturas();suelos();print('texturas',sum(os.path.getsize(f'{TX}/{f}') for f in os.listdir(TX))//1024,'KB')
