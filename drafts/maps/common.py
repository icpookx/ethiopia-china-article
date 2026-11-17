import subprocess, textwrap
COL={'A':'#E8F1FB','B':'#EAF6EC','C':'#FFF4E0','D':'#F6EAF6','E':'#FDECEC','F':'#EEF0F3'}
EDGE={'A':'#4A7BB7','B':'#4A9A5B','C':'#C98A1B','D':'#9A5BA6','E':'#C25450','F':'#6B7380'}
def w(s,n=18): return '\\n'.join(textwrap.wrap(s,n))
def render(name,dot,engine='dot'):
    open(name+'.dot','w').write(dot)
    subprocess.run([engine,'-Tpng','-Gdpi=170','-o',name+'.png',name+'.dot'],check=True)
