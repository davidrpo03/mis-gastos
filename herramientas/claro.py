#!/usr/bin/env python3
"""Genera los colores del modo claro a partir de los del modo oscuro.
Uso: python3 herramientas/claro.py index.html
Lee el <style> principal, convierte cada color según su uso (fondo, texto, borde o sombra) y reescribe
<style id="claro">. Los retoques a mano van en herramientas/claro-ajustes.css."""
import re,sys,math,os
def lin(c):return c/12.92 if c<=.04045 else((c+.055)/1.055)**2.4
def gam(c):return 12.92*c if c<=.0031308 else 1.055*c**(1/2.4)-.055
def lch(r,g,b):
    r,g,b=lin(r),lin(g),lin(b);l=(.4122214708*r+.5363325363*g+.0514459929*b)**(1/3);m=(.2119034982*r+.6806995451*g+.1073969566*b)**(1/3);s=(.0883024619*r+.2817188376*g+.6299787005*b)**(1/3)
    L=.2104542553*l+.793617785*m-.0040720468*s;A=1.9779984951*l-2.428592205*m+.4505937099*s;B=.0259040371*l+.7827717662*m-.808675766*s
    return L,math.hypot(A,B),math.atan2(B,A)
def rgb(L,C,h):
    while True:
        a,b=C*math.cos(h),C*math.sin(h);l=(L+.3963377774*a+.2158037573*b)**3;m=(L-.1055613458*a-.0638541728*b)**3;s=(L-.0894841775*a-1.291485548*b)**3
        v=[4.0767416621*l-3.3077115913*m+.2309699292*s,-1.2684380046*l+2.6097574011*m-.3413193965*s,-.0041960863*l-.7034186147*m+1.707614701*s]
        if all(-.0005<=x<=1.0005 for x in v) or C<.002:return[round(255*gam(min(1,max(0,x)))) for x in v]
        C*=.94
def lee(t):
    t=t.strip()
    if t[0]=='#':
        x=t[1:];x=''.join(c*2 for c in x) if len(x)<5 else x;v=[int(x[i:i+2],16) for i in range(0,len(x),2)];return v[:3],(v[3]/255 if len(v)>3 else 1)
    n=re.findall(r'[\d.]+%?',t);f=lambda x:float(x[:-1])/100 if x[-1]=='%' else float(x);return[f(x) for x in n[:3]],(f(n[3]) if len(n)>3 else 1)
def sale(v,a):
    v=[int(x) for x in v]
    if a>=.999:return'#%02x%02x%02x'%tuple(v)
    return'rgb(%d %d %d/%s)'%(*v,('%.3f'%a).rstrip('0').rstrip('.').lstrip('0') or '0')
TINTA=(22,30,48)
def fondo(v,a):
    L,C,h=lch(*[x/255 for x in v])
    if C>.045 and L>.36:return v,a
    if a<1:
        if L>.9:return TINTA,a*.62
        if L<.02:return TINTA,a*.13
    if C>.045 or(C>.022 and .17<L<.36):return rgb(.95,.028,h),a
    if L<=.185:return rgb(.962,.004,4.6),a
    if L<=.262:return(255,255,255),a
    if L<.5:return rgb(.915-(L-.262)*.35,.008,4.6),a
    if L<.8:return rgb(.93-(L-.5)*.6,.012,4.6),a
    return rgb(.24,.012,4.6),a
def texto(v,a):
    L,C,h=lch(*[x/255 for x in v])
    if C>.09 and .15<h<.75 and L>.53:return rgb(.54,.175,.5),a
    if C>.045:return(v if L<.53 else rgb(.52 if L<.8 else .47,min(C*1.35,.21),h)),a
    if a<1 and L>.9:return TINTA,min(1,a*1.12)
    if L<.35:return(255,255,255),a
    return rgb(.2+(1-L)*.84,.014,4.6),a
def borde(v,a):
    L,C,h=lch(*[x/255 for x in v])
    if C>.045:return(v if L<.66 else rgb(.6,min(C*1.2,.19),h)),a
    if a<1:return(TINTA,a*.85) if L>.5 else(TINTA,a*.2)
    return texto(v,a) if L>.6 else(rgb(.9,.006,4.6),a)
def sombra(v,a):
    L,C,h=lch(*[x/255 for x in v])
    if C>.045:return v,a*.75
    if L>.5:return TINTA,a*.62
    return TINTA,a*.26 if a<1 else .2
COL=re.compile(r'#[0-9a-fA-F]{3,8}\b|rgba?\([\d\s.,/%]+\)');NOM=re.compile(r'(?<![\w-])(white|black)(?![\w-])')
TXT={'color','fill','stroke','caret-color','-webkit-text-fill-color','--ink','--mute','--mute2','--blue','--green','--orange','--red','stop-color','accent-color'}
def usa(p):
    if p in TXT or p=='text-shadow':return texto if p!='text-shadow' else sombra
    if 'shadow' in p or p=='filter':return sombra
    if p.startswith('border') or p.startswith('outline') or p=='--sep' or p.startswith('column-rule'):return borde
    return fondo
PROP=re.compile(r'^(--[\w-]+|color|fill|stroke|background(-color|-image)?|border(-(top|bottom|left|right|block|inline)(-(start|end))?)?(-color)?|border-(block|inline)-(start|end)(-color)?|outline(-color)?|box-shadow|text-shadow|caret-color|-webkit-text-fill-color|accent-color|filter|stop-color)$')
def decl(p,val,cuerpo):
    val=NOM.sub(lambda m:'#fff' if m[1]=='white' else '#000',val);f=usa(p)
    if f is texto and re.search(r'^#f[0-9a-f]f[0-9a-f]?f?[0-9a-f]?\b|^#fff',val.lower()):
        m=re.search(r'background(?:-color|-image)?\s*:([^;]*)',cuerpo)
        if m:
            c=[lee(x) for x in COL.findall(m[1])]
            if any(a>.8 and lch(*[q/255 for q in v])[1]>.09 for v,a in c):return val
    return COL.sub(lambda m:sale(*f(*lee(m[0]))),val)
def reglas(c):
    i=0;out=[]
    while i<len(c):
        j=c.find('{',i);k=c.find(';',i)
        if j<0:break
        if 0<=k<j and c[i:k].strip().startswith('@'):i=k+1;continue
        n=1;e=j+1
        while n:n+={'{':1,'}':-1}.get(c[e],0);e+=1
        out.append((c[i:j].strip(),c[j+1:e-1]));i=e
    return out
def corta(s):
    o=[];n=0;b=''
    for ch in s:
        n+=(ch in '([')-(ch in ')]')
        if ch==',' and n==0:o.append(b);b=''
        else:b+=ch
    return o+[b]
R=':root[data-tema=claro]'
def sel(s):
    r=[]
    for x in corta(s):
        x=x.strip();m=re.match(r'(:root|html)(?=[\s\[:.]|$)',x)
        r.append(R+x[m.end():] if m else R+' '+x)
    return','.join(r)
def partes(b):
    o=[];n=0;t=''
    for ch in b:
        n+=(ch=='(')-(ch==')')
        if ch==';' and n==0:o.append(t);t=''
        else:t+=ch
    return o+[t]
def conv(c):
    o=[]
    for s,b in reglas(c):
        if s.startswith('@media') or s.startswith('@supports'):
            x=conv(b)
            if x:o.append(s+'{'+x+'}')
        elif s.startswith('@'):continue
        else:
            d=[]
            for q in partes(b):
                if ':' not in q:continue
                p,v=q.split(':',1);p=p.strip().lower();v=v.strip()
                if PROP.match(p) and(p[:2]!='--' or COL.search(v)):d.append(p+':'+decl(p,v,b))
            if d:o.append(sel(s)+'{'+';'.join(d)+'}')
    return'\n'.join(o)
if __name__=='__main__':
    f=sys.argv[1];s=open(f).read();s=re.sub(r'<style id="claro">.*?</style>\n','',s,flags=re.S)
    i=s.index('<style>')+7;j=s.index('</style>',i);c=re.sub(r'/\*.*?\*/','',s[i:j],flags=re.S);aj=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'claro-ajustes.css')).read()
    aj='\n'.join(sel(a)+'{'+b.strip()+'}' if a[0]!='@' else a+'{'+'\n'.join(sel(x)+'{'+y+'}' for x,y in reglas(b))+'}' for a,b in reglas(re.sub(r'/\*.*?\*/','',aj,flags=re.S)))
    s=s[:i-7]+'<style id="claro">\n'+conv(c)+'\n'+aj+'\n</style>\n'+s[i-7:];open(f,'w').write(s)
