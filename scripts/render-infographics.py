"""Render Arabic learning infographics from curated, question-linked source notes.
Requires Pillow with libraqm, reportlab and the Noto Sans Arabic fonts.
"""
import json, re, io, math, sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader

W,H=1600,2263
FONT='/usr/share/fonts/truetype/noto/NotoSansArabic-'
LAT='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n,b=False):return ImageFont.truetype(FONT+('Bold' if b else 'Regular')+'.ttf',n)
def ar(n):return str(n).translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
def clean(t):
 return re.sub(r'\s+–\s+', '، ', t).replace('–',' إلى ').replace('·','،').translate(str.maketrans('0123456789','٠١٢٣٤٥٦٧٨٩'))
def wrap(d,t,f,width):
 t=clean(t)
 out=[];line=''
 for word in t.split():
  s=(line+' '+word).strip()
  if line and d.textlength(s,font=f,direction='rtl')>width:out.append(line);line=word
  else:line=s
 if line:out.append(line)
 return out
def put(d,t,x,y,w,size,color,b=False,leading=1.55):
 f=font(size,b)
 for s in wrap(d,t,f,w):
  d.text((x,y),s,font=f,fill=color,anchor='ra',direction='rtl')
  y+=int(size*leading)
 return y
def rr(d,box,r,fill,outline=None,width=1):d.rounded_rectangle(box,radius=r,fill=fill,outline=outline,width=width)

def icon(d,x,y,s,kind,col):
 def pt(a,b):return (x+a*s/100,y+b*s/100)
 def line(*p):d.line([pt(a,b) for a,b in p],fill=col,width=max(3,int(s*.047)),joint='curve')
 def circ(a,b,r):
  l,t=pt(a-r,b-r);h,k=pt(a+r,b+r);d.ellipse((l,t,h,k),outline=col,width=max(3,int(s*.047)))
 def rect(a,b,c,e):
  l,t=pt(a,b);h,k=pt(c,e);d.rectangle((l,t,h,k),outline=col,width=max(3,int(s*.047)))
 if kind=='people':
  circ(50,29,13);circ(22,39,9);circ(78,39,9);line((28,79),(28,67),(39,52),(61,52),(72,67),(72,79));line((8,77),(8,65),(20,53),(27,53));line((92,77),(92,65),(80,53),(73,53))
 elif kind=='chart':
  line((14,15),(14,84),(88,84));rect(27,57,40,78);rect(48,39,61,78);rect(69,19,82,78)
 elif kind=='book':
  line((50,80),(35,72),(12,72),(12,23),(35,23),(50,31),(65,23),(88,23),(88,72),(65,72),(50,80),(50,31))
  line((21,36),(35,36),(41,40));line((59,40),(65,36),(79,36))
 elif kind=='target':
  circ(48,52,34);circ(48,52,21);circ(48,52,7);line((49,51),(82,18),(84,8));line((82,18),(93,17))
 elif kind=='calendar':
  rect(15,23,85,84);line((15,39),(85,39));line((30,14),(30,30));line((70,14),(70,30));line((31,57),(43,68),(66,48))
 elif kind=='network':
  circ(50,48,12);circ(20,19,8);circ(80,19,8);circ(20,79,8);circ(80,79,8)
  for a,b in [(20,19),(80,19),(20,79),(80,79)]:line((50,48),(a,b))
 elif kind=='bulb':
  circ(50,37,25);line((34,55),(40,72),(60,72),(66,55));line((40,81),(60,81));line((44,89),(56,89))
 elif kind=='heart':
  line((50,82),(14,47),(12,32),(22,20),(37,19),(50,32),(63,19),(78,20),(88,32),(86,47),(50,82))
 elif kind=='building':
  line((10,38),(50,14),(90,38),(10,38));line((18,80),(82,80));line((12,89),(88,89))
  for a in (26,50,74):line((a,43),(a,76))
 elif kind=='file':
  line((23,12),(61,12),(79,30),(79,88),(23,88),(23,12));line((61,12),(61,30),(79,30));line((34,46),(68,46));line((34,59),(68,59));line((34,72),(60,72))
 elif kind=='cycle':
  d.arc((*pt(17,17),*pt(83,83)),25,175,fill=col,width=max(3,int(s*.05)));d.arc((*pt(17,17),*pt(83,83)),205,355,fill=col,width=max(3,int(s*.05)))
  line((17,48),(13,35),(27,40));line((83,52),(87,65),(73,60))
 else:
  rect(19,17,81,85);line((30,42),(40,52),(58,30));line((30,66),(68,66))

def kind(t):
 groups=[('people',['أولياء','الطلبة','المجتمع','المواهب','المتعلم','الرعاية','الإنماء','المعلم','الإشراف']),('chart',['التحصيل','الأداء','المؤشرات','الوزن','المفاضلة','الإنجاز','الرصد','الأثر','القيمة']),('calendar',['الخطة','التخطيط','الجدول','التمارين','التشكيل','المراحل','التسجيل','الدورة','الانتقال']),('book',['التدريس','التعلم','التدريب','المعارف','المناهج','البحث','الكتب','المصادر']),('heart',['الصحة','البيئة','الرعاية','الحماية','الإجازات']),('building',['المدرسة','الإدارة','المجالس','القيادة','الحوكمة','المنشأة']),('network',['الشراكة','اللجان','التنسيق','التوأمة','الوحدة','المجتمعات']),('bulb',['الابتكار','الذكاء','العصف','التميز','المبادرات']),('target',['الهدف','الغاية','المفهوم','المسارات','التصنيف','الغاية']),('cycle',['المتابعة','التقويم','التقييم','الأزمة','التنفيذ'])]
 for k,words in groups:
  if any(w in t for w in words):return k
 return 'file'

palettes=[('#173b3b','#12665c','#dceee7','#b88d43'),('#233b5b','#315f8c','#e1edf7','#c29244'),('#3b3458','#63558c','#ede8f7','#bb8746'),('#284536','#42724d','#e3f0df','#b0803b')]
def render(title,mode,subtitle,edition,n,part,nodes):
 dark,accent,light,gold=palettes[(n-1)%len(palettes)]
 im=Image.new('RGB',(W,H),'#f4f6f2');d=ImageDraw.Draw(im)
 # quiet geometric background and header
 for x in range(0,W,70):
  for y in range(0,H,70):d.ellipse((x,y,x+3,y+3),fill='#dbe5df')
 rr(d,(45,45,W-45,390),38,dark)
 rr(d,(97,76,240,214),30,accent)
 icon(d,117,94,100,kind(subtitle), '#e7d4a5')
 d.text((100,230),'SCHOOL QUALITY QUEST',font=ImageFont.truetype(LAT,25),fill='#e7d4a5')
 put(d,'الخريطة التعليمية · '+ar(n),W-88,70,1060,30,'#e7d4a5',True)
 # fit long titles within header
 size=53
 while len(wrap(d,title,font(size,True),1180))>2 and size>32:size-=1
 end=put(d,title,W-88,128,1180,size,'white',True,1.4)
 put(d,subtitle,W-88,min(end+8,316),1160,28,'#dbece4')
 # section heading
 put(d,'مسار المراجعة' if mode=='flow' else 'محاور مختارة للمراجعة',W-72,410,1000,34,dark,True)
 start=500;bottom=2100
 if mode=='compare' and n==28:
  rr(d,(75,485,1525,620),22,'white','#dbe5df',2)
  put(d,'المسار المرن · توزيع درجات المفاضلة',1480,491,1000,27,dark,True)
  rr(d,(110,550,1490,595),15,light)
  rr(d,(110,550,455,595),15,gold);rr(d,(455,550,1490,595),15,accent)
  d.text((970,572),'٧٥',font=font(25,True),anchor='mm',fill='white',direction='rtl')
  d.text((280,572),'٢٥',font=font(25,True),anchor='mm',fill=dark,direction='rtl');start=655
 if mode=='flow':
  count=len(nodes);gap=25;h=(bottom-start-(count-1)*gap)//count
  d.line((1470,start+60,1470,bottom-60),fill=accent,width=8)
  for i,node in enumerate(nodes):
   label,desc,pg,src=node;y=start+i*(h+gap)
   rr(d,(74,y+7,1400,y+h+7),28,'#dce5dd')
   rr(d,(70,y,1395,y+h),28,'white','#d7e3da',3)
   rr(d,(1190,y+28,1360,y+h-28),24,light)
   icon(d,1210,y+(h-125)//2,125,kind(label),accent)
   put(d,label,1150,y+20,1030,44,accent,True)
   put(d,desc,1150,y+90,1020,39,dark)
   put(d,pg,1150,y+h-53,1000,22,'#526b61')
   d.ellipse((1435,y+h//2-35,1505,y+h//2+35),fill=accent)
   d.text((1470,y+h//2),ar(i+1),font=font(29,True),fill='white',anchor='mm',direction='rtl')
 else:
  count=len(nodes);rows=(count+1)//2;gap=28
  h=(bottom-start-(rows-1)*gap)//rows
  if mode=='hub':
   d.line((800,start+35,800,bottom-35),fill=accent,width=7)
   for row in range(rows):
    y=start+row*(h+gap)+h//2
    d.line((700,y,900,y),fill=accent,width=7)
  for i,node in enumerate(nodes):
   label,desc,pg,src=node;row=i//2;col=i%2
   x=845 if col==0 else 70;y=start+row*(h+gap);cw=685
   rr(d,(x+3,y+8,x+cw+3,y+h+8),28,'#dce5dd')
   rr(d,(x,y,x+cw,y+h),28,'white','#d7e3da',3)
   rr(d,(x+cw-151,y+25,x+cw-24,y+152),28,light)
   icon(d,x+cw-139,y+37,103,kind(label),accent)
   sz=42
   while len(wrap(d,label,font(sz,True),485))>2 and sz>30:sz-=1
   put(d,label,x+cw-175,y+32,485,sz,accent,True,1.35)
   desc_y=y+165
   sz=40
   while len(wrap(d,desc,font(sz),cw-64))*int(sz*1.55)>h-230 and sz>28:sz-=1
   put(d,desc,x+cw-32,desc_y,cw-64,sz,dark)
   d.line((x+30,y+h-59,x+cw-30,y+h-59),fill='#dce5df',width=2)
   put(d,pg,x+cw-32,y+h-51,cw-65,22,'#526b61')
   if mode=='compare':
    d.rectangle((x+20,y+20,x+28,y+h-20),fill=gold if col else accent)
 d.line((75,2140,1525,2140),fill=gold,width=3)
 put(d,'إعداد المنصة · أ. حمد الرواحي',1525,2150,950,26,dark,True)
 notes={6:'دليل مذاكرة غير رسمي، راجع المرجع المعتمد',10:'ملخص غير مؤرخ، راجع التشريع الساري',11:'راجع الإطار التنظيمي وتحديثاته قبل التطبيق',13:'نسخة تجريبية ٢٠٢٣، تحقق من التشريعات السارية',23:'إصدار ٢٠١٦، راجع التحديثات المعتمدة',25:'نسخة مرجعية قديمة، راجع التحديثات المعتمدة',28:'ملخص غير مؤرخ، راجع القرار الساري'}
 foot='تابع التتمة' if part==1 and n==22 else notes.get(n,'ملخص انتقائي، راجع المرجع للتفاصيل')
 put(d,foot,1525,2196,1300,21,'#526b61')
 return im

sections={};n=None
for line in Path('scripts/infographic-content.txt').read_text().splitlines():
 if not line:continue
 if line.startswith('@'):
  n,mode,sub=line[1:].split('|');n=int(n);sections[n]=(mode,sub,[])
 else:sections[n][2].append(line.split('|',2))
catalog=json.loads(Path('infographics/catalog.json').read_text()) if Path('infographics/catalog.json').exists() else {}
targets=[int(x) for x in sys.argv[1:]] if len(sys.argv)>1 else list(range(1,29))
for n in targets:
 b=json.loads(Path(f'banks/reference-{n}.json').read_text());qs={q['id']:q for q in b['questions']}
 parts=[n,29] if n==22 else [n+1 if n>=29 else n];images=[];allnodes=[]
 for part,section in enumerate(parts,1):
  mode,sub,items=sections[section];nodes=[]
  for qid,label,desc in items:
   q=qs[f'R{n}-{qid}'];typ=q.get('pageType',b.get('pageConvention','file'))
   pg=('شريحة ' if typ=='slide' else 'ص مطبوعة ' if typ=='printed' else 'ص الملف ')+ar(q['page'])
   if typ=='printed' and q.get('pdfPage'):pg+=' · ملف '+ar(q['pdfPage'])
   src=q.get('source',b['source']);nodes.append((label,desc,pg,src))
   allnodes.append(dict(label=label,description=desc,page=pg,source=src,question=q['id']))
  title=b['title'] if part==1 else 'دليل المجالس واللجان والفرق المدرسية'
  im=render(title,mode,sub,b.get('edition',''),n,part,nodes)
  name=f'{n}' if part==1 else f'{n}-2';png=f'infographics/{name}.png'
  im.quantize(colors=192,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE).save(png,optimize=True)
  images.append((png,im))
 catalog[str(n)]=dict(title=b['title'],images=[x[0] for x in images],nodes=allnodes)
 c=canvas.Canvas(f'summaries/{n}.pdf',pagesize=A4);c.setTitle(b['title'])
 for png,im in images:
  c.drawImage(png,0,0,*A4);c.showPage()
 c.save()
Path('infographics/catalog.json').write_text(json.dumps(catalog,ensure_ascii=False,indent=2))
