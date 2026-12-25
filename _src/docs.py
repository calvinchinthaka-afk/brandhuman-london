"""Makes the two PDFs in assets/docs. Run after policies.py changes: python3 _src/docs.py (needs Google Chrome)."""
import os, re, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, HERE)
import policies as P
OUT = os.path.join(ROOT, 'assets/docs'); os.makedirs(OUT, exist_ok=True)
A = 'file://' + ROOT.replace(' ', '%20') + '/assets/'
CSS = f'''@font-face{{font-family:F;src:url({A}fonts/funnel-display.woff2);font-weight:300 800}}@font-face{{font-family:G;src:url({A}fonts/funnel-sans.woff2);font-weight:300 800}}
@page{{size:A4;margin:15mm 18mm 17mm;@bottom-left{{content:"Brand Human, brandhuman.london";font:9pt G;color:#4c5361}}@bottom-right{{content:counter(page) " of " counter(pages);font:9pt G;color:#4c5361}}}}
*{{box-sizing:border-box;-webkit-print-color-adjust:exact;print-color-adjust:exact}}body{{margin:0;font:10pt/1.38 G;color:#000}}h1,h2,h3{{font-family:F;font-weight:500;letter-spacing:-.03em;line-height:1.1;break-after:avoid}}
h1{{font-size:30pt;margin:0 0 4mm}}h2{{font-size:16pt;margin:4.9mm 0 1.2mm}}p{{margin:0 0 2.4mm}}ul,ol{{margin:0 0 2.4mm;padding-left:5mm}}li{{margin:.5mm 0;break-inside:avoid}}a{{color:#2f2bff}}.logo{{width:48mm;display:block;margin-bottom:9mm}}'''


def pdf(name, title, body, css=''):
    body = re.sub(r'href="/', 'href="https://brandhuman.london/', body)
    with tempfile.TemporaryDirectory() as t:
        f = os.path.join(t, 'd.html')
        open(f, 'w', encoding='utf-8').write(f'<!doctype html><html lang="en-GB"><head><meta charset="utf-8"><title>{title}</title><style>{CSS}{css}</style></head><body>{body}</body></html>')
        subprocess.run(['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '--headless=new', '--disable-gpu', '--allow-file-access-from-files', '--user-data-dir=' + t + '/u', '--no-pdf-header-footer', '--generate-pdf-document-outline', '--virtual-time-budget=4000', '--print-to-pdf=' + os.path.join(OUT, name), 'file://' + f], check=True, capture_output=True, timeout=60)


logo = f'<img class="logo" src="{A}logo-plain.svg" alt="Brand Human">'
parts = [('Policies', [x for x in P.POLICIES if x[0] != 'procurement']), ('Image and AI policy', P.IMAGES), ('Sustainability statement', P.GREEN)]
body = logo + f'<h1>Our policies</h1><p>For clients, venues and procurement teams. Last updated {P.UPDATED}.</p><p>The latest version is always at <a href="/policies">brandhuman.london/policies</a>. Questions: {P.E}.</p>'
for n, (t, secs) in enumerate(parts):
    body += (f'<h1 class="part">{t}</h1>' if n else '') + ''.join(f'<h2{f" id={i}" if not n else ""}>{h}</h2>{b}' for i, h, b in secs)
pdf('brand-human-policies.pdf', 'Brand Human policies', body, '.part{break-before:page}')

line = lambda *x: '<table class="f">' + ''.join('<tr>' + ''.join(f'<th>{a}</th><td></td>' for a in r) + '</tr>' for r in x) + '</table>'
haz = ['Trips, cables and stands', 'Power, lights and batteries', 'Lifting and carrying kit', 'Crowds and members of the public', 'Traffic and vehicles', 'Weather, heat and cold', 'Fire exits and blocked routes', 'Long hours and tiredness', 'Under 18s and people who need support', 'Working at height or near water']
ra = logo + '<h1>Risk assessment</h1><p>Use this for a photo or film shoot. Fill in what applies, cross out what doesn’t, and add anything special about your location.</p>'
ra += line(('Project', 'Date and times'), ('Location', 'Client'), ('Contact on site', 'Phone'), ('First aider', 'Assembly point'), ('Nearest A&amp;E', 'Written by'))
ra += '<h2>Risks and what we’ll do</h2><table class="r"><thead><tr><th>What could cause harm?</th><th>Who could be hurt, and how?</th><th>What will we do about it?</th><th>Who will do it?</th><th>Done</th></tr></thead><tbody>' + ''.join(f'<tr><td>{h}</td><td></td><td></td><td></td><td><i></i></td></tr>' for h in haz + ['', '', '']) + '</tbody></table>'
ra += '<div class="keep"><h2>On the day</h2><ul class="c">' + ''.join(f'<li><i></i>{x}</li>' for x in ['Everyone knows the main risks, fire exits and first aider', 'Stands are weighted and cables are taped or moved away', 'Permits and permission to film are in place', 'A parent, guardian or responsible adult is with anyone under 18', 'Breaks, water and toilets are arranged', 'Everyone knows they can stop the shoot if something is unsafe']) + '</ul></div>'
ra += '<div class="keep"><h2>Changes, accidents and near misses</h2><div class="n"></div>' + line(('Signed', 'Date'), ('Reviewed after shoot', 'Date')) + '<p class="s">This is a general form. It isn’t legal advice, and it doesn’t cover specialist risks such as stunts, drones or pyrotechnics. Read the <a href="https://www.hse.gov.uk/simple-health-safety/risk/index.htm">Health and Safety Executive’s guidance on managing risks</a>. You’re welcome to copy and use this form.</p></div>'
pdf('brand-human-risk-assessment-template.pdf', 'Shoot risk assessment form, Brand Human', ra, '''table{width:100%;border-collapse:collapse;margin:3mm 0}th{font-weight:500;text-align:left}td,th{border:.3mm solid #a9aeb9;padding:2mm;vertical-align:top}.f th{width:17%;background:#eceef2}.f td{width:33%;height:10mm}.r thead{display:table-header-group}.r th{background:#000;color:#fff;font-size:9pt}.r td{height:15mm;font-size:9.5pt}.r tr{break-inside:avoid}.r th:nth-child(1){width:23%}.r th:nth-child(2){width:25%}.r th:nth-child(3){width:29%}.r th:nth-child(4){width:14%}.r td:last-child{text-align:center}i{display:inline-block;width:4.5mm;height:4.5mm;border:.4mm solid #000;border-radius:1mm}.c{list-style:none;padding:0}.c li{display:flex;gap:3mm;align-items:center;margin:2mm 0}.n{border:.3mm solid #a9aeb9;height:32mm}.keep{break-inside:avoid}.s{font-size:9pt;margin-top:4mm}''')
print('2 PDFs made')
