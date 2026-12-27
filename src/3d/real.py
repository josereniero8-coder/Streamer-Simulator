# materiales de foto y modelos escaneados (Poly Haven, CC0) para los equipos y la decoración; PH = carpeta de baja.py
from kit import *
import kit,re
PH=os.environ.get('PH','')
_IM={}
def _im(p,cs='sRGB'):
    if p not in _IM or _IM[p] not in list(bpy.data.images):im=bpy.data.images.load(p,check_existing=True);im.colorspace_settings.name=cs;_IM[p]=im
    return _IM[p]
def _media(p):
    from PIL import Image;import numpy as np
    a=np.asarray(Image.open(p).convert('RGB').resize((64,64)),np.float32)/255;return np.where(a<=.04045,a/12.92,((a+.055)/1.055)**2.4).mean((0,1))
def FO(t,c,m,r=.8,eje=None,sat=1,coat=0,gana=1):
    """foto que se repite cada m metros, llevada en promedio al color c; eje: por dónde corre la veta"""
    k=('foto',t,c,m,r,eje)
    if k in kit._m:return kit._m[k]
    p=f'{PH}/t/{t}_d.jpg';M,n,B=nodes('foto');L=n.links.new;N=n.nodes.new;co=N('ShaderNodeTexCoord');v=co.outputs['Object']
    if eje in('X','Y'):
        s=N('ShaderNodeSeparateXYZ');L(v,s.inputs[0]);q=N('ShaderNodeCombineXYZ');a=N('ShaderNodeMath');x,y,z=s.outputs
        if eje=='X':L(y,a.inputs[0]);L(z,a.inputs[1]);L(a.outputs[0],q.inputs[0]);L(x,q.inputs[1]);L(x,q.inputs[2])
        else:L(x,a.inputs[0]);L(z,a.inputs[1]);L(a.outputs[0],q.inputs[0]);L(y,q.inputs[1]);L(z,q.inputs[2])
        v=q.outputs[0]
    mp=N('ShaderNodeMapping');mp.inputs['Scale'].default_value=[.1/m]*3;L(v,mp.inputs[0]);ti=N('ShaderNodeTexImage');ti.image=_im(p);ti.projection='BOX';ti.projection_blend=.15;L(mp.outputs[0],ti.inputs[0])
    me=_media(p);C=hx(c);h=N('ShaderNodeHueSaturation');h.inputs['Saturation'].default_value=sat;L(ti.outputs[0],h.inputs['Color']);x=N('ShaderNodeVectorMath');x.operation='MULTIPLY';x.inputs[1].default_value=[C[i]/me[i]*gana for i in range(3)];L(h.outputs[0],x.inputs[0]);L(x.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=r;B.inputs['Coat Weight'].default_value=coat;B.inputs['Coat Roughness'].default_value=.25
    try:
        # relieve: solo se ve en los retratos de la tienda
        g=N('ShaderNodeRGBToBW');L(ti.outputs[0],g.inputs[0]);b=N('ShaderNodeBump');b.inputs['Strength'].default_value=.18;b.inputs['Distance'].default_value=.03;L(g.outputs[0],b.inputs['Height']);L(b.outputs[0],B.inputs['Normal'])
    except Exception:pass
    kit._m[k]=M;return M
def madera(a,b,c,scale=1,rough=.42,axis='X',coat=.15):
    """en vez de la madera dibujada: chapa de roble o nogal fotografiada"""
    osc=sum(hx(b)[:3])<.45;return FO('walnut_veneer' if osc else 'oak_veneer_01',b,1.8 if osc else 1.1,rough+.1,axis if axis!='Z' else None,.72,coat*.6)
def scan(n,p,rz=0,s=1,parte=None):
    A=set(bpy.data.objects);bpy.ops.import_scene.gltf(filepath=f'{PH}/m/{n}/{n}.gltf');bpy.context.view_layer.update();L=[o for o in bpy.data.objects if o not in A];Q=[]
    for o in L:
        if o.type=='MESH' and not(parte and not re.search(parte,o.name)):
            me=o.data.copy();me.transform(o.matrix_world);Q.append(me)
    for o in L:bpy.data.objects.remove(o)
    V=[v.co for m in Q for v in m.vertices];ce=Vector([(min(v[i] for v in V)+max(v[i] for v in V))/2 if i<2 else min(v[i] for v in V) for i in range(3)]);O=[]
    for me in Q:
        me.uv_layers[0].name='esc'
        for m in me.materials:
            t=m.node_tree;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='esc';[t.links.new(u.outputs[0],n.inputs[0]) for n in t.nodes if n.type=='TEX_IMAGE' and not n.inputs[0].is_linked]
        me.transform(Matrix.Translation(p)@Euler((0,0,R(rz))).to_matrix().to_4x4()@Matrix.Scale(10*s,4)@Matrix.Translation(-ce));o=bpy.data.objects.new(n,me);bpy.context.scene.collection.objects.link(o);o['scan']=1;O.append(o)
    return O
def imagen_(p):
    k=('img',p)
    if k not in kit._m:M,t,B=nodes('img');co=t.nodes.new('ShaderNodeTexCoord');s=t.nodes.new('ShaderNodeSeparateXYZ');c=t.nodes.new('ShaderNodeCombineXYZ');ti=t.nodes.new('ShaderNodeTexImage');ti.image=_im(p);ti.extension='EXTEND';L=t.links.new;u=t.nodes.new('ShaderNodeUVMap');u.uv_map='esc';L(u.outputs[0],ti.inputs[0]);L(ti.outputs[0],B.inputs['Base Color']);B.inputs['Roughness'].default_value=.38;kit._m[k]=M
    return kit._m[k]
def lamina(x,z,w,h,p,rot=0,y=0):
    """afiche con foto impresa y marco fino"""
    with at((x,y,z),(0,rot,0)):
        box((0,.05,0),(w+.16,.09,h+.16),mat('#17181b',.4),.015);bm=bmesh.new();u=bm.loops.layers.uv.new('esc');V=[bm.verts.new((a*w/2,-.002,b*h/2)) for a,b in((-1,-1),(1,-1),(1,1),(-1,1))];f=bm.faces.new(V)
        for l,q in zip(f.loops,((0,0),(1,0),(1,1),(0,1))):l[u].uv=q
        o=bm_obj(bm,imagen_(p));return o
def afiches():
    """arma las láminas con fotos del mismo material libre"""
    from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance;import numpy as np;Image.MAX_IMAGE_PIXELS=None
    F=lambda s:ImageFont.truetype(os.environ.get('LETRA','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),s)
    def txt(d,x,y,t,s,c,sp=0):
        f=F(s);w=sum(d.textlength(k,font=f)+sp for k in t)-sp;x-=w/2
        for k in t:d.text((x,y),k,font=f,fill=c);x+=d.textlength(k,font=f)+sp
    a=Image.open(f'{PH}/s/belfast_sunset_puresky.jpg').convert('RGB');w,h=a.size;a=a.crop((int(w*.42),int(h*.17),int(w*.42)+int(h*.34*2/2.7),int(h*.51))).resize((800,1080));a=ImageEnhance.Color(a).enhance(1.25);d=ImageDraw.Draw(a);txt(d,400,70,'ATARDECER',62,(255,240,225),14);txt(d,400,985,'BANDA SONORA ORIGINAL',24,(255,235,220),7);a.save(f'{PH}/af-a.png')
    b=Image.open(f'{PH}/h/urban_street_03.jpg').convert('RGB').crop((4300,1500,5180,2690)).resize((800,1082));b=np.asarray(b,np.float32)/255;g=b.mean(-1,keepdims=True);b=g*np.array([.45,.75,1.05])*1.05+b*.12;b=Image.fromarray((np.clip(b,0,1)*255).astype(np.uint8));d=ImageDraw.Draw(b);txt(d,400,60,'GG',300,(245,248,252));txt(d,400,390,'BUENA PARTIDA',42,(245,248,252),8);b.save(f'{PH}/af-b.png')
    y,x=np.mgrid[0:800,0:1100];r=np.hypot((x-550)/700,(y-380)/520);c=np.clip(1.25-r,.15,1)[...,None]*np.array([.36,.30,.62]);c=Image.fromarray((np.clip(c,0,1)*255).astype(np.uint8));q=Image.open(f'{PH}/gamepad.png').convert('RGBA');q=q.crop(q.getbbox());q.thumbnail((760,520));s=Image.new('RGBA',c.size);X,Y=550-q.width//2,350-q.height//2;s.paste((0,0,0,190),(X+14,Y+34),q.split()[3]);s=s.filter(ImageFilter.GaussianBlur(24));c=c.convert('RGBA');c.alpha_composite(s);c.alpha_composite(q,(X,Y));c=c.convert('RGB');d=ImageDraw.Draw(c);txt(d,550,680,'PLAYER 1',70,(255,255,255),16);c.save(f'{PH}/af-c.png')
