"""Fundos originais do Marco 16: SVG editável + PNG 1280x720.
Requer reportlab e pdftoppm (Poppler). Não lê nem modifica imagens anteriores.
Uso: python gerar_fundos.py DIRETORIO_DE_SAIDA
"""
import sys, tempfile, subprocess, shutil
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
NAMES=['fundo_1_visao_executiva','fundo_2_evolucao_vendas','fundo_3_produtos_categorias','fundo_4_territorios_clientes']
PANELS=[[(248,84,179,92),(439,84,179,92),(630,84,179,92),(821,84,179,92),(248,188,752,318),(248,518,752,190)],[(248,84,370,92),(630,84,370,92),(248,188,752,196),(248,396,370,312),(630,396,370,312)],[(248,84,242,92),(502,84,242,92),(756,84,244,92),(248,188,370,262),(630,188,370,262),(248,462,752,246)],[(248,84,370,308),(630,84,370,146),(630,242,370,150),(248,404,752,304)]]
def generate(dest):
 dest=Path(dest);dest.mkdir(parents=True,exist_ok=True)
 with tempfile.TemporaryDirectory(prefix='aw_fundos_') as tmp:
  for i,name in enumerate(NAMES):
   pdf=Path(tmp)/(name+'.pdf');c=canvas.Canvas(str(pdf),pagesize=(1280,720));svg=[]
   def rect(x,y,w,h,fill,stroke=None,r=0):
    c.setFillColor(HexColor(fill));c.setStrokeColor(HexColor(stroke or fill));c.setLineWidth(.65)
    c.roundRect(x,720-y-h,w,h,r,stroke=bool(stroke),fill=1)
    svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"'+(f' stroke="{stroke}" stroke-width="0.65"' if stroke else '')+'/>')
   rect(0,0,1280,720,'#F3F6FA')
   rect(14,14,224,696,'#E3E9F2',r=14);rect(12,12,224,696,'#FFFFFF','#D7E0ED',14)
   rect(24,20,200,50,'#FFFFFF',r=6);rect(24,74,200,46,'#EDF3FB',r=6)
   rect(24,126,32,2,'#2857A4');rect(24,448,200,1,'#DCE4EF')
   rect(24,472,200,156,'#F3F6FB',r=8)
   rect(24,638,200,60,'#FFF0DC','#F2D5B0',8);rect(24,650,3,34,'#C78530',r=1)
   rect(248,10,1020,68,'#E4EBF4',r=10);rect(248,8,1020,68,'#FFFFFF','#D7E0ED',10)
   rect(248,25,3,32,'#ED3239',r=1)
   for j in range(4):rect(1185+j*17,58,12,3,'#2857A4' if j==i else '#D7E1EE',r=1)
   for k,(x,y,w,h) in enumerate(PANELS[i]):
    rect(x,y+2,w,h,'#E5ECF5',r=10)
    rect(x,y,w,h,'#F7FAFF' if i==0 and k==0 else '#FFFFFF','#D6E0ED',10)
    rect(x+12,y, min(48,w-24),3,'#2857A4' if y==84 else '#9DB4D6',r=1)
   rect(1014,86,254,624,'#E1E9F4',r=10);rect(1012,84,254,624,'#ECF2F9','#D1DEED',10)
   rect(1012,84,254,64,'#1B3C73',r=10);rect(1012,120,254,28,'#1B3C73')
   rect(1028,142,35,2,'#ED3239',r=1)
   c.showPage();c.save()
   (dest/(name+'.svg')).write_bytes(('<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">\n'+'\n'.join(svg)+'\n</svg>\n').encode())
   subprocess.run([shutil.which('pdftoppm') or 'pdftoppm','-singlefile','-scale-to-x','1280','-scale-to-y','720','-png',str(pdf),str(dest/name)],check=True,capture_output=True)
if __name__=='__main__':generate(sys.argv[1])
