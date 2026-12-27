"""Lo que va sobre los muebles del cuarto, aparte de la habitación horneada: 0 estantería, 1 mesita de luz, 2 portarretrato de la estantería, 3 caja de cartón de la mudanza y las compras.
Coordenadas del mueble (ver detalle.py). Modelos escaneados completos: reducirlos mucho deja los libros huecos."""
from kit import *
import kit,foto as F
from foto import esc
TAB=(.55,8.25,15.95) # cara de arriba de las tablas que llevan cosas
def _fijo(o,col):
    """copia con el uv de la foto llamado 'esc' y el tinte dentro del material"""
    me=o.data.copy();o.data=me;me.uv_layers[0].name='esc'
    for i,m in enumerate(me.materials):
        if not m or 'esc' not in m:continue
        q=F.IMG[m['esc']];k=('repi',m['esc'],col)
        if k not in kit._m:
            M,t,b=nodes('repi');u=t.nodes.new('ShaderNodeUVMap');u.uv_map='esc';ti=t.nodes.new('ShaderNodeTexImage');ti.image=q[0];t.links.new(u.outputs[0],ti.inputs[0]);x=t.nodes.new('ShaderNodeMix');x.data_type='RGBA';x.blend_type='MULTIPLY';x.inputs[0].default_value=1;x.inputs[7].default_value=hx(col);t.links.new(ti.outputs[0],x.inputs[6]);t.links.new(x.outputs[2],b.inputs['Base Color']);b.inputs['Roughness'].default_value=.6;kit._m[k]=M
        me.materials[i]=kit._m[k]
    return o
def pon(n,x,y,z,rz=0,s=1,tri=3000,parte=None,rot=None,col='#ffffff',cx=1):
    """apoya de verdad: baja la pieza hasta que su punto más bajo toca z"""
    o=_fijo(esc(n,(0,0,0),rz,s,tri,parte,rot),col);bpy.context.view_layer.update();V=[o.matrix_world@v.co for v in o.data.vertices];a=[min(v[i] for v in V) for i in range(3)];b=[max(v[i] for v in V) for i in range(3)]
    o.matrix_world=Matrix.Translation((x-(a[0]+b[0])/2,y-(a[1]+b[1])/2,z-a[2]+.01))@o.matrix_world;print(n,parte,len(o.data.polygons),[round(b[i]-a[i],2) for i in range(3)]);return z+b[2]-a[2]
def libros(x,y,z,q,s=1,col='#ffffff',tri=900):return pon('book_encyclopedia_set_01',x,y,z,0,s,tri*len(q),'book(%s)$'%'|'.join('%02d'%i for i in q),col=col)
def pila(x,y,z,q,s=1,col='#ffffff',giros=(4,-7,12),tri=900):
    for i,g in zip(q,giros):z=pon('book_encyclopedia_set_01',x,y,z,0,s,tri,'book(%02d)$'%i,(0,90,g+90),col)
    return z
def repi(n,v=0):
    if n==1:pila(.75,-.75,4.38,(3,),.72,'#c9b8a0',(-16,));return
    if n==3:pon('cardboard_box_01',0,0,0,0,1,4000);return
    a,b,c=TAB
    if n==2:pon('standing_picture_frame_01',1.6,0,c,-80,1.1,2500);return
    libros(-2.6,.1,a,range(1,10),.98);pila(3.35,0,a,(13,14),1,'#b9c6d8',(3,-5));libros(2.6,.1,b,range(11,18),.98,'#cfd6c6')
    z=pila(-1.6,0,c,(6,7,8),.95,'#d8c4b0');pon('gamepad',-1.6,-.1,z,20,.42,6000)
    pon('wicker_basket_01',1.1,0,a,0,.62,12000);pon('ceramic_vase_03',3.6,0,c,12,.62,99999)
