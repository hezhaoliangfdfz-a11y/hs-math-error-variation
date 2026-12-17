import re
from html import escape
def tag(k,v):return '<m:'+k+'>'+v+'</m:'+k+'>'
def run(v):return tag('r','<w:rPr><w:rFonts w:ascii="Cambria Math" w:hAnsi="Cambria Math"/></w:rPr><m:t xml:space="preserve">'+escape(v)+'</m:t>')
symbols=dict(zip('pi alpha beta gamma delta theta lambda mu sigma omega Delta Omega times cdot pm le ge ne in notin subset cup cap infinity angle triangle perp degree approx sum int to sqrtbar'.split(),'παβγδθλμσωΔΩ×⋅±≤≥≠∈∉⊂∪∩∞∠△⊥°≈∑∫→√'))
def mathxml(s):
 tokens=re.findall(r'\\[A-Za-z]+|\\.|.',s)
 i=0
 def seq(group=False):
  nonlocal i
  out=''
  while i<len(tokens) and tokens[i]!='}':
   a=atom();j={}
   while i<len(tokens) and tokens[i] in '^_':
    k=tokens[i];i+=1
    if k in j:raise ValueError('重复上下标 '+s)
    j[k]=atom()
   if j:
    a=tag('s'+('Sub' if '_' in j else '')+('Sup' if '^' in j else ''),tag('e',a)+(tag('sub',j['_']) if '_' in j else '')+(tag('sup',j['^']) if '^' in j else ''))
   out+=a
  if group:
   if i==len(tokens):raise ValueError('缺右括号 '+s)
   i+=1
  return out
 def atom():
  nonlocal i
  if i>=len(tokens):raise ValueError('公式不完整 '+s)
  x=tokens[i];i+=1
  if x=='{':return seq(True)
  if x in ['}','^','_']:raise ValueError('公式语法 '+s)
  if not x.startswith('\\'):return run('−' if x=='-' else x)
  k=x[1:]
  if k in ['frac','dfrac']:return tag('f',tag('num',atom())+tag('den',atom()))
  if k=='sqrt':return tag('rad','<m:radPr><m:degHide m:val="1"/></m:radPr><m:deg/>'+tag('e',atom()))
  if k in ['vec','bar','hat']:return tag('acc','<m:accPr><m:chr m:val="'+{'vec':'⃗','bar':'̅','hat':'̂'}[k]+'"/></m:accPr>'+tag('e',atom()))
  if k in symbols:return run(symbols[k])
  if k in ['sin','cos','tan','log','ln','lim','max','min']:return tag('r','<m:rPr><m:sty m:val="p"/></m:rPr><m:t>'+k+'</m:t>')
  if k in ['{','}']:return run(k)
  if k in [',',' ']:return run(' ')
  raise ValueError('未知公式命令 '+x)
 z=seq()
 if not z or i!=len(tokens):raise ValueError('请检查公式 '+s)
 return tag('oMath',z)

