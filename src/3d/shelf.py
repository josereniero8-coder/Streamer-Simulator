# uso: python shelf.py archivo.png : un estante de la tienda, repetible hacia abajo
from kit import *
reset();W,HP=9.0,2.9;EL=R(13)
back=mat('#e9e4da',.8,bump=.06,bs=30);wd=wood('#7a4e2c','#9a673d','#b88452',rough=.38,coat=.25);mt=mat('#22262e',.4,.7)
for j in range(-2,4):
    z=j*HP;box((0,-.75,z-.09),(W+.6,2.1,.18),wd,.02);box((0,-1.86,z-.17),(W+.6,.1,.5),mat('#16315c',.32,coat=.4),.02);box((0,-1.6,z-.21),(W,.14,.05),mat('#fff3dc',.5,e=16),0)
    l=area((0,-1.45,z-.25),(0,-.2,z-2.6),W*.95,150,'#ffe9cc',sy=.35)
box((0,.35,HP),(W+.6,.1,HP*8),back,0)
for i in range(-3,4):box((i*1.5,.29,HP),(.02,.02,HP*8),mat('#cfc8ba',.8),0)
for s in(-1,1):box((s*(W/2+.02),-.75,HP),(.1,2.1,HP*8),wd,.02)
world(.5);area((-3,-14,HP+6),(0,0,HP/2),8,900)
o=Vector((0,0,HP/2-.12));d=Vector((0,-math.cos(EL),math.sin(EL)));c=cam(o+d*40,o,50);c.data.type='ORTHO';c.data.ortho_scale=W
h=round(1206*HP*math.cos(EL)/W);setup(1206,h,56,alpha=False,exp=.1);shoot(sys.argv[1]);print('OK',h)
