from PIL import Image,ImageDraw
from pathlib import Path
import base64,json
im=Image.new('RGBA',(100,17));d=ImageDraw.Draw(im)
for y,row in enumerate(['       pp       ','      pppp      ','     pppppp     ','  pp pppppp pp  ',' pppp pppp pppp ','pppppp pp pppppp','ppppppp  ppppppp',' ppppp yy ppppp ','   pp yyyy pp   ','     p yy p     ','   pppp  pppp   ','  ppppp  ppppp  ','  ppppp  ppppp  ','  pppp    pppp  ','   pp      pp   ']):
 for x,c in enumerate(row):
  if c!=' ':d.point((x,y+1),'#ffe3ae' if c=='y' else ('#ffbfbb' if y<7 else '#f68da2'))
letters=[[15,16,16,14,1,1,30],[7,2,2,2,2,2,7],[16,16,16,16,16,16,31],[16,16,16,16,16,16,31],[14,17,17,31,17,17,17],[15,16,16,19,17,17,15],[31,16,16,30,16,16,31]]
x=22
for l in letters:
 w=max(l).bit_length()
 for y,r in enumerate(l):
  for i in range(w):
   if r&(1<<i):
    a=x+(w-i-1)*2;d.rectangle((a,y*2+2,a+1,y*2+3),'#fff4e2')
 x+=w*2+2
im.save('logo.png')
def url(f):return 'data:'+('application/zip' if f.endswith('.zip') else 'image/png')+';base64,'+base64.b64encode(Path(f).read_bytes()).decode()
from approach import build
from io import BytesIO
sheet,track=build()
buffer=BytesIO()
sheet.save(buffer,format='PNG')
assets={'atlas':url('atlas.png'),'approach':'data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode()}
from impulse import build as impulse_sheet, entries
buffer=BytesIO()
from feline import append
from pirouette import append as append_spiral
tracks={v:[] for v in ['V68','A','B','C','F']}
stream=BytesIO()
entries(tracks).save(stream,format='PNG')
assets['dashEntry']='data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode()
for v in ['V68','A','B','C']:
    stream=BytesIO()
    impulse_sheet(v,tracks[v]).save(stream,format='PNG')
    assets[v]='data:image/png;base64,'+base64.b64encode(stream.getvalue()).decode()
append_spiral(append(impulse_sheet('F',tracks['F']))).save(buffer,format='PNG')
assets['impulse']='data:image/png;base64,'+base64.b64encode(buffer.getvalue()).decode()
meta=json.loads(Path('data.json').read_text())
# V57 : boss (python boss.py) et météorites (python meteors.py), planches versionnées.
assets['boss']=url('boss.png');assets['meteors']=url('meteors.png');assets['scar']=url('scarabraise.png');assets['fauche']=url('faucheastre.png');assets['bastion']=url('bastion.png')
meta['boss']=json.loads(Path('boss.json').read_text());meta['meteors']=json.loads(Path('meteors.json').read_text());meta['scar']=json.loads(Path('scarabraise.json').read_text());meta['fauche']=json.loads(Path('faucheastre.json').read_text());meta['bastion']=json.loads(Path('bastion.json').read_text())
meta['approach']=track
meta['dashTracks']=tracks
s=Path('game.html').read_text()
s=s.replace('@soundmap@',Path('audio/bank.json').read_text()).replace('@soundbank@',base64.b64encode(Path('audio/bank.pcm').read_bytes()).decode())
s=s.replace('@plate@',url('../output/Planche.png')).replace('@logo@',url('logo.png')).replace('@zip@',url('../output/Planches.zip')).replace('@atlas@',url('atlas.png')).replace('@assets@',json.dumps(assets)).replace('@json@',json.dumps(meta))
Path('../output/index.html').write_text(s)
