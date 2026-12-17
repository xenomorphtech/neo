"""Draw the analytic TV and Pearson chi-squared loss region as a static SVG."""
from pathlib import Path


def minimum(z):
    return 4*z*z if z<=.25 else .25*z/(.5-z)


def maximum(z):
    return 1.5*z+9/64 if z<=7/48 else .5-minimum(1/3-z)


def point(x,y):
    return 90+1860*x,420-680*y


def figure():
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 505" width="900" height="505" role="img" aria-labelledby="title desc">',
         '<title id="title">Simultaneous TV and Pearson chi-squared losses</title>',
         '<desc id="desc">At zero TV loss, chi-squared loss can range from zero through 9/64. At TV loss one third the only possible chi-squared loss is one half.</desc>',
         '<rect width="900" height="505" fill="#fcfcfa"/>',
         '<g font-family="DejaVu Sans, sans-serif" font-size="14" fill="#193449">']
    def label(x,y,s,extra=''):
        out.append(f'<text x="{x}" y="{y}" {extra}>{s}</text>')
    label(33,34,'How much can grouping erase?', 'font-size="23" font-weight="bold"')
    label(33,59,'Every shaded point is attainable for likelihood ratios between ½ and 2.')
    for i in range(6):
        y=420-68*i
        out.append(f'<path d="M90 {y} H710" stroke="#d6dedf"/>')
        label(78,y+5,f'{i/10:.1f}','text-anchor="end"')
    for i,t in [(0,'0'),(1/12,'1/12'),(1/6,'1/6'),(1/4,'1/4'),(1/3,'1/3')]:
        x=point(i,0)[0]
        out.append(f'<path d="M{x} 80 V420" stroke="#d6dedf"/>')
        label(x,445,t,'text-anchor="middle"')
    xs=[i/960 for i in range(321)]
    def curve(fn,domain):
        return ' '.join('%.3f,%.3f'%point(x,fn(x)) for x in domain)
    out.append(f'<polygon points="{curve(minimum,xs)} {curve(maximum,reversed(xs))}" fill="#bee7dc"/>')
    for fn in (minimum,maximum):
        out.append(f'<polyline points="{curve(fn,xs)}" fill="none" stroke="#086c66" stroke-width="2.6"/>')
    out.append('<path d="M90 324.375 V420" stroke="#c75225" stroke-width="4"/>')
    out.append('<circle cx="90" cy="324.375" r="5" fill="#c75225"/>')
    label(106,353,'9/64 at zero TV loss','font-size="13" font-weight="bold"')
    label(405,480,'Total variation lost','text-anchor="middle"')
    label(25,250,'Pearson χ² lost','text-anchor="middle" transform="rotate(-90 25 250)"')
    label(721,86,'(1/3, 1/2)','font-weight="bold"')
    label(384,278,'Attainable','text-anchor="middle" font-weight="bold"')
    out.append('</g></svg>')
    return '\n'.join(out)+'\n'


if __name__=='__main__':
    (Path(__file__).resolve().parents[1]/'joint-tv-chi.svg').write_text(figure())
