# iris fotográficos (MakeHuman, CC0) en una tira de 4: café, miel, azul y verde -> img/c-iris.webp
import sys,os;from PIL import Image,ImageDraw,ImageFilter,ImageEnhance
MA=sys.argv[1];O=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../img/c-iris.webp');W=Image.new('RGBA',(4*128,128))
for i,(n,s,b) in enumerate((('brown',.85,1.0),('brownlight',.7,.85),('blue',.45,1.05),('green',.38,1.0))):
    a=Image.open(f'{MA}/eyes/materials/{n}_eye.png').convert('RGB');c=(299,719);r=126;a=a.crop((c[0]-r,c[1]-r,c[0]+r,c[1]+r)).resize((512,512),1);a=ImageEnhance.Brightness(ImageEnhance.Color(a).enhance(s)).enhance(b)
    m=Image.new('L',(512,512));ImageDraw.Draw(m).ellipse((14,14,498,498),fill=255);m=m.filter(ImageFilter.GaussianBlur(12));a.putalpha(m);W.paste(a.resize((128,128),1),(i*128,0))
W.save(O,quality=90)
