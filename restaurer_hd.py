"""Régénère les PNG HD du premier film et leur archive à partir des sources locales."""
from pathlib import Path
from zipfile import ZipFile, ZIP_STORED
import subprocess
from PIL import Image
root=Path(__file__).resolve().parent
out=root/'output'
hd=out/'hd'
hd.mkdir(exist_ok=True)
cmd=['ffmpeg','-v','error','-threads','3','-i',str(root/'references'/'01-original.mov'),'-vsync','0','-filter_threads','2','-vf','scale=in_color_matrix=bt709:in_range=pc:out_range=pc','-f','rawvideo','-pix_fmt','rgb24','-']
with subprocess.Popen(cmd,stdout=subprocess.PIPE) as proc:
    for i in range(594):
        raw=proc.stdout.read(2880*1966*3)
        if len(raw)!=2880*1966*3: raise RuntimeError(f'Image manquante {i}')
        Image.frombytes('RGB',(2880,1966),raw).save(hd/f'{i:04d}.png',compress_level=2)
    if proc.wait(): raise RuntimeError('Erreur FFmpeg')
with ZipFile(out/'Planches.zip') as sheets, ZipFile(out/'Images.zip','w',ZIP_STORED) as z:
    z.writestr('timeline.csv',sheets.read('timeline.csv'))
    for src,sub in [(hd,'film-1'),(out/'arcs','film-2-arcs')]:
        for f in sorted(src.glob('*.png')): z.write(f,sub+'/'+f.name)
print('594 images restaurées et 40 images du second cadrage incluses.')
