from pathlib import Path
from html import escape
import base64,re,math
lib=Path(__file__).resolve().parent.parent/'assets'/'katex'
def data(m):
 return 'src:url(data:font/woff2;base64,'+base64.b64encode((lib/m[1]).read_bytes()).decode()+') format("woff2")'
css=re.sub(r'src:url\((fonts/[^)]+woff2)\)[^}]+',data,(lib/'katex.min.css').read_text(encoding='utf8'))
js=(lib/'katex.min.js').read_text(encoding='utf8')
layout="""
*{box-sizing:border-box}
body{margin:0;color:#15191d;background:#f2f3f4;font:19px/1.86 "Songti SC",SimSun,"Noto Serif CJK SC",serif}
main{max-width:910px;margin:25px auto;background:white;padding:54px 68px 72px;min-height:1100px}
h1{font-size:1.45em;letter-spacing:.09em;text-align:center;margin:0 0 18px;font-weight:700}
header{text-align:center;word-spacing:1.2em;font-size:.87em;letter-spacing:.1em;margin-bottom:32px}
p{margin:.45em 0}b{font-family:"Times New Roman","Songti SC",SimSun,serif}
.katex{font-size:1.12em;color:#080b10}
.choices{display:grid;grid-template-columns:repeat(var(--n),minmax(0,1fr));row-gap:18px;margin:18px 0 8px;align-items:center}
.choices div{display:flex;align-items:center;gap:.42em}
.center{text-align:center}
figure{margin:12px auto;position:relative;max-width:100%;container-type:inline-size}
svg{display:block;width:100%}
.label{position:absolute;transform:translate(-50%,-50%);font-size:var(--font);line-height:1}
section{margin:0 0 1.2em;break-inside:avoid}
section.student{margin-bottom:var(--space)}
.info{font-size:.9em}
.ans{margin-top:18px}
@media screen and (max-width:750px){main{padding:24px 5%;margin:0;min-height:100vh}body{font-size:17px}.choices{grid-template-columns:repeat(2,1fr)}.choices:not(.short){grid-template-columns:1fr;row-gap:6px}header{word-spacing:0;font-size:.8em}h1{font-size:1.25em}}
@page{size:A4;margin:19mm 20mm}
@media print{body{font-size:12pt;background:white}main{padding:0;margin:0;min-height:0}section.student{margin-bottom:min(23mm,var(--space))}section:last-child{margin-bottom:0}section.teacher{font-size:11pt;line-height:1.52}section.teacher figure{max-width:330px}.choices{margin:10px 0;row-gap:12px}header{margin-bottom:20px}}
"""
def tex(s):
 s=s.replace('°',r'^{\circ}').replace(r'\frac',r'\dfrac')
 return '<span class="math">'+escape(s)+'</span>'
def rich(s):return ''.join(tex(x) if i%2 else escape(x) for i,x in enumerate(s.split('$')))
def fig(o):
 w,h=o['w'],o['h'];lines=[];labels=[]
 for cmd in o['draw']:
  k,*a=cmd
  if k=='text':
   x,y,t=a
   labels.append(f'<span class="label" style="left:{100*x/w}%;top:{100-100*y/h}%">'+tex(str(t))+'</span>');continue
  if k=='dot':
   lines.append(f'<circle cx="{a[0]}" cy="{a[1]}" r="1.5" fill="currentColor"/>');continue
  if k in ['arc','hidden']:
   x,y,r,b,f,t=a
   def xy(v):return f'{x+r*math.cos(math.radians(v)):.5f} {y+b*math.sin(math.radians(v)):.5f}'
   mid=(f+t)/2;arc=f' A {r} {b} 0 0 {int(t>f)} '
   path='M '+xy(f)+arc+xy(mid)+arc+xy(t)
  else:path='M '+' '.join(map(str,a))
  extra=' stroke-dasharray="4 3" stroke-width="0.85"' if k in ['hidden','dash'] else ''
  if k=='arrow':extra+=' marker-end="url(#tip)"'
  lines.append(f'<path d="{path}"{extra}/>')
 return f'<figure style="width:{w*o.get("scale",1)*1.53}px;--font:{100*12/w}cqw"><svg viewBox="0 0 {w} {h}"><g transform="translate(0 {h}) scale(1 -1)" stroke="currentColor" fill="none" stroke-width="1.08" stroke-linejoin="round" stroke-linecap="round">'+''.join(lines)+'</g></svg>'+''.join(labels)+'</figure>'
def save(dest,title,b):
 a='<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'+escape(title)+'</title><style>'+css+layout+'</style><body><svg style="width:0;height:0;position:absolute"><defs><marker id="tip" orient="auto" markerWidth="6" markerHeight="6" refX="5" refY="3"><path d="M0 0L6 3L0 6Z"/></marker></defs></svg><main><h1>'+escape(title)+'</h1>'+b+'</main><script>'+js+"""
</script><script>
for(const node of document.querySelectorAll('.math')){
 try{katex.render(node.textContent,node,{trust:false,strict:'ignore',throwOnError:true,output:'html'})}
 catch(e){node.classList.add('error');node.style.color='red';node.title=e.message}
}
</script></body></html>"""
 dest.with_suffix('.html').write_text(a+'<!-- KaTeX 0.16.22 '+(lib/'LICENSE').read_text(encoding='utf8')+' -->',encoding='utf8')
def preview(dest,d,ids,teacher):
 b='' if teacher else '<header>班级 __________　 姓名 __________　 日期 __________</header>'
 for i in ids:
  q=d['questions'][i-1];n=q.get('columns',2)
  b+='<section class="'+('teacher' if teacher else 'student')+'" style="--space:'+str(q.get('blank_mm',30))+'mm"><p><b>'+str(i)+'.</b> '+rich(q['stem'])+'</p>'
  if q.get('options'):
   b+='<div class="choices '+('short' if n==4 else '')+'" style="--n:'+str(n)+'">'+''.join('<div><b>'+chr(65+j)+'.</b><span>'+rich(x)+'</span></div>' for j,x in enumerate(q['options']))+'</div>'
  if q.get('figure'):b+=fig(q['figure'])
  if teacher:
   b+='<p class="ans"><b>【答案】</b>'+rich(q['answer'])+'</p>'
   for j,v in enumerate(q['solution']):
    b+='<p class="'+('center' if j and v.startswith('$') and v.endswith('$') and v.count('$')==2 else '')+'">'+('<b>【解析】</b>' if not j else '')+rich(v)+'</p>'
    if j==0 and q.get('explain'):b+=fig(q['explain'])
   b+='<p class="info"><b>【观察】</b>'+rich(q['evidence'])+'　<b>【追问】</b>'+rich(q['probe'])+'</p>'
  b+='</section>'
 save(dest,d['title']+('　教师版' if teacher else ''),b)

