"""python build.py lesson.json NEW_FOLDER"""
from pathlib import Path
import sys,zipfile,json,re,csv,shutil
from xml.etree import ElementTree as ET
from html import escape
from printview import preview,save,rich
from formula import mathxml
from diagram import render
R='http://schemas.openxmlformats.org/officeDocument/2006/relationships'
W='http://schemas.openxmlformats.org/wordprocessingml/2006/main'
P='http://schemas.openxmlformats.org/package/2006/relationships'
M='http://schemas.openxmlformats.org/officeDocument/2006/math'
G='http://schemas.openxmlformats.org/drawingml/2006/'
def para(s='',size=24,bold=False,center=False,keep=False,page=False,space=80,raw=''):
 prop=('<w:keepNext/>' if keep else '')+'<w:keepLines/>'+('<w:pageBreakBefore/>' if page else '')+f'<w:spacing w:after="{space}" w:line="268" w:lineRule="auto"/>'+('<w:jc w:val="center"/>' if center else '')
 if s.count('$')%2:raise ValueError('公式界符不成对 '+s)
 content=''
 for j,t in enumerate(s.split('$')):
  if j%2:content+=mathxml(t)
  elif t:
   if '\\' in t:raise ValueError('公式需放入美元符号 '+t)
   content+='<w:r><w:rPr><w:rFonts w:ascii="Times New Roman" w:eastAsia="'+('黑体' if bold else '宋体')+'" w:hAnsi="Times New Roman"/>'+('<w:b/>' if bold else '')+f'<w:sz w:val="{size}"/></w:rPr><w:t xml:space="preserve">'+escape(t)+'</w:t></w:r>'
 return '<w:p><w:pPr>'+prop+'</w:pPr>'+content+raw+'</w:p>'
def draw(imgs,img):
 imgs.append(img[0]);n=len(imgs);u=round(min(img[1],455)*12700);v=round(u*img[2]/img[1])
 if v>440*12700:raise ValueError('图太高')
 return para(center=True,raw=f"""<w:r><w:drawing><wp:inline><wp:extent cx="{u}" cy="{v}"/><wp:docPr id="{n}" name="Figure {n}"/><a:graphic><a:graphicData uri="{G}picture"><pic:pic><pic:nvPicPr><pic:cNvPr id="{n}" name="Figure {n}"/><pic:cNvPicPr/></pic:nvPicPr><pic:blipFill><a:blip r:embed="rId{n}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill><pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{u}" cy="{v}"/></a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic></wp:inline></w:drawing></w:r>""")
def word(dest,body,imgs):
 doc=f'<w:document xmlns:w="{W}" xmlns:m="{M}" xmlns:r="{R}" xmlns:wp="{G}wordprocessingDrawing" xmlns:a="{G}main" xmlns:pic="{G}picture"><w:body>'+body+'<w:sectPr><w:pgSz w:w="11906" w:h="16838"/><w:pgMar w:top="1191" w:bottom="1191" w:left="1247" w:right="1247" w:header="500" w:footer="500" w:gutter="0"/></w:sectPr></w:body></w:document>'
 rels=''.join(f'<Relationship Id="rId{n}" Type="{R}/image" Target="media/{n}.png"/>' for n in range(1,len(imgs)+1))
 parts={'[Content_Types].xml':'<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/><Default Extension="png" ContentType="image/png"/><Default Extension="xml" ContentType="application/xml"/><Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/></Types>','_rels/.rels':f'<Relationships xmlns="{P}"><Relationship Id="rId1" Type="{R}/officeDocument" Target="word/document.xml"/></Relationships>','word/document.xml':doc,'word/_rels/document.xml.rels':f'<Relationships xmlns="{P}">'+rels+'</Relationships>'}
 for v in parts.values():ET.fromstring(v)
 with zipfile.ZipFile(dest,'w',zipfile.ZIP_DEFLATED) as z:
  for k,v in parts.items():z.writestr(k,v)
  for n,b in enumerate(imgs,1):z.writestr('word/media/%d.png'%n,b)
 with zipfile.ZipFile(dest) as z:
  if z.testzip():raise ValueError('DOCX 校验失败')

 return f'{dest.name}　公式 {doc.count("<m:oMath>")}　插图 {len(imgs)}'
def table(path,header,rows):
 with path.open('w',encoding='utf-8-sig',newline='') as f:
  wr=csv.writer(f);wr.writerow(header.split())
  for row in rows:
   wr.writerow([("'"+str(x)) if str(x).lstrip().startswith(('=','+','-','@')) else x for x in row])
def main(src,out):
 d=json.loads(src.read_text(encoding='utf-8-sig'));qs=d['questions']
 if not qs:raise ValueError('无题目')
 out.mkdir(parents=True,exist_ok=False)
 imgs={};log=[]
 for i,q in enumerate(qs,1):
  for k in ['stem','answer','source','goal','probe','evidence','solution','minutes','origin']:
   if not q.get(k):raise ValueError(f'第{i}题缺少 {k}')
  if not isinstance(q['solution'],list):raise TypeError('solution 应为段落列表')
  for k in ('figure','explain'):
   if q.get(k):imgs[i,k]=render(q[k],out,str(i)+'-'+k)
 groups=d.get('routes',{'全卷':list(range(1,len(qs)+1))})
 for route,ids in list(groups.items())+[(None,list(range(1,len(qs)+1)))]:
  if route is not None and not re.fullmatch(r'[\w-]{1,30}',route):raise ValueError('路线名用汉字或字母数字')
  if not ids or len(set(ids))!=len(ids) or not set(ids)<=set(range(1,len(qs)+1)):raise ValueError('路线题号错误')
  teacher=route is None;pics=[]
  b=para(d['title']+('　教师版' if teacher else ''),34,True,True,True,space=190)
  if not teacher:b+=para('班级 __________　姓名 __________　日期 __________',21,space=220)
  for i in ids:
   q=qs[i-1];opts=q.get('options',[]);step=q.get('columns',2)
   b+=para(str(i)+'. '+q['stem'],keep=bool(opts or q.get('figure') or teacher),page=bool(q.get('new_teacher' if teacher else 'new_student')) and i!=ids[0])
   for j in range(0,len(opts),step):
    b+=para('　　　'.join(chr(65+k)+'. '+opts[k] for k in range(j,min(j+step,len(opts)))),keep=bool(j+step<len(opts) or q.get('figure')))
   if q.get('figure'):b+=draw(pics,imgs[i,'figure'])
   if teacher:
    b+=para('【答案】'+q['answer'],24,True,keep=True)
    for j,v in enumerate(q['solution']):
     b+=para(('【解析】' if j==0 else '')+v,center=bool(j and v.startswith('$') and v.count('$')==2 and v.endswith('$')),keep=bool(j==0 and q.get('explain')))
     if not j and q.get('explain'):b+=draw(pics,imgs[i,'explain'])
    b+=para('【观察】'+q['evidence']+'　【追问】'+q['probe'],21,space=185)
   else:b+=para(' ',12,space=int(q.get('blank_mm',35)*56.7))
  log.append(word(out/('教师解析.docx' if teacher else '学生练习-'+route+'.docx'),b,pics))
  preview(out/('教师解析.docx' if teacher else '学生练习-'+route+'.docx'),d,ids,teacher)
 b=para('变式选题与发放建议' ,34,True,True)
 for k in ['basis','diagnosis','reject','dispatch']:
  b+=para(d[k])
 for i,q in enumerate(qs,1):
  b+=para('第 %s 题　预计 %s 分钟（未实测）'%(i,q['minutes']),25,True,keep=True)
  b+=para(q['goal'])+para('题源　'+q['origin']+'　'+q['source'],21)
 for r,ids in groups.items():b+=para('卷号 '+r+'　题号 '+ '、'.join(map(str,ids))+'　预计 '+str(sum(qs[i-1]['minutes'] for i in ids))+' 分钟')
 log.append(word(out/'选题说明.docx',b,[]))
 save(out/'选题说明.html','变式选题与发放建议',''.join('<p>'+rich(d[k])+'</p>' for k in ['basis','diagnosis','reject','dispatch'])+''.join('<p>'+str(i)+'. '+rich(q['goal'])+'　'+rich(q['source'])+'</p>' for i,q in enumerate(qs,1)))
 table(out/'题目登记.csv','校码 训练日期 原卷题号 提示词版本 技能版本 连接器状态 候选题号 题源类别 定位 教学目的 预计分钟 实发版本 教师改动 审定状态', [['','',d['original'],d.get('prompt',''),'v0.2.1',d.get('connector','未记录'),i,q['origin'],q['source'],q['goal'],q['minutes'],'','','待审'] for i,q in enumerate(qs,1)])
 table(out/'作答记录.csv','校码 匿名学生号 配对号 组别 原卷题号 卷号 题号 实发版本 测量类型 实际日期 提示 实际分钟 满分 实得分 关键判断 缺测原因',[])
 log+=['结构检查已通过，需另作数学与分页目检。学生仅领取对应学生卷。']
 (out/'检查.txt').write_text('\n'.join(log),encoding='utf-8-sig')
 print('\n'.join(log))
if __name__=='__main__':main(Path(sys.argv[1]),Path(sys.argv[2]))

