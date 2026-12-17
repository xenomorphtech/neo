"""Plot the two certified ranges on a common log scale."""
from pathlib import Path
from csv import DictReader
from math import log10

root=Path(__file__).resolve().parents[1]
with (root/'experiments/results/loss_margin.csv').open() as f:
    rows=list(DictReader(f))

def point(d,v):
    return (84+27*(d-9),92-12*(log10(v)+5))


out=['<svg xmlns="http://www.w3.org/2000/svg" width="920" height="500" viewBox="0 0 920 500" role="img" aria-labelledby="title desc">',
     '<title id="title">Maximum hidden discrepancy by dimension</title>',
     '<desc id="desc">The two bands bound the largest distance to feasibility when every deletion is feasible. Raw and scaled moment bounds both decrease exponentially.</desc>',
     '<rect width="920" height="500" fill="#fcfcfa"/>',
     '<g font-family="DejaVu Sans, sans-serif" font-size="14" fill="#183647">']
def text(x,y,label,attrs=''):
    out.append(f'<text x="{x}" y="{y}" {attrs}>{label}</text>')

text(23,33,'How far can an inconsistent target hide?', 'font-size="23" font-weight="bold"')
text(23,60,'Each band brackets the largest distance to feasibility when every proper subset is feasible.')
for k in range(5,31,5):
    y=point(9,10**(-k))[1]
    out.append(f'<path d="M84 {y} H705" stroke="#d3dadf" stroke-width="1"/>')
    text(72,y+5,'1e−'+str(k),'text-anchor="end"')
for d in (9,12,16,20,24,28,32):
    x=point(d,1)[0]
    text(x,447,str(d),'text-anchor="middle"')
for key,color,label in [('raw','#0a7169','Raw moments'),('scaled','#914725','Scaled by 2ᵏ')]:
    def curve(k):
        return [point(int(row['d']),float(row[key+'_'+k])) for row in rows]
    a,b=curve('lower'),curve('upper')
    def coords(seq):
        return ' '.join('%.3f,%.3f'%pt for pt in seq)
    out.append(f'<polygon points="{coords(a+b[::-1])}" fill="{color}" fill-opacity="0.19"/>')
    for pts in (a,b):
        out.append(f'<polyline points="{coords(pts)}" fill="none" stroke="{color}" stroke-width="1.6"/>')
    text(720,(a[-1][1]+b[-1][1])/2+5,label,f'fill="{color}" font-weight="bold"')
text(394,481,'Number of loss coordinates','text-anchor="middle"')
out.append('</g></svg>')
(root/'loss-margin.svg').write_text('\n'.join(out)+'\n')
