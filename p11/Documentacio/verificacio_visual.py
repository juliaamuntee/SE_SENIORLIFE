import sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from jinja2 import Environment,FileSystemLoader,select_autoescape
from app.repository import Repositori
from app.service import ServeiSalut
from playwright.sync_api import sync_playwright
env=Environment(loader=FileSystemLoader(root/'app/templates'),autoescape=select_autoescape())
def url_for(e,**k):
 if e=='static':return (root/'app/static'/k['filename']).as_uri()
 return '/'+e
with tempfile.TemporaryDirectory() as tmp:
 r=Repositori(str(Path(tmp)/'demo.db'));r.inicialitza();s=ServeiSalut(r);p=s.perfil(1,10)
 contexts=[('inici.html',dict(f=1,familiars=r.familiars(),persones=s.persones_autoritzades(1))),('panell.html',dict(p=p,dades=s.dades_salut(1,10))),('detall.html',dict(p=p,d=s.detall(1,10,'cor'),dies=7)),('detall.html',dict(p=p,d=s.detall(1,12,'son'),dies=7)),('llista.html',dict(p=p,titol='Medicació',med=s.medicacio(1,10),devices=None)),('llista.html',dict(p=p,titol='Dispositius',devices=s.dispositius(1,10),med=None)),('error.html',dict(titol='Accés no permès',missatge='No tens permís.'))]
 with sync_playwright() as pw:
  browser=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']);page=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1);errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
  for i,(name,ctx) in enumerate(contexts):
   html=env.get_template(name).render(url_for=url_for,**ctx); html=html.replace('<link rel="stylesheet" href="'+url_for('static',filename='style.css')+'">','<style>'+(root/'app/static/style.css').read_text()+'</style>').replace('<script src="'+url_for('static',filename='chart.js')+'" defer></script>','<script>'+(root/'app/static/chart.js').read_text()+'</script>');html=html.replace('<script src="'+url_for('static',filename='spark.js')+'" defer></script>','<script>'+(root/'app/static/spark.js').read_text()+'</script>');page.set_content(html);page.wait_for_load_state('load');assert page.locator('h1').count()==1;assert page.evaluate('document.documentElement.scrollWidth <= innerWidth'),name
   if i==1: assert page.locator('.spark svg').count()==5;page.screenshot(path=str(root/'Documentacio'/'Previsualitzacio_resum.png'),full_page=True)
   if i==2: assert page.locator('#chart svg').count()==1;page.screenshot(path=str(root/'Documentacio'/'Previsualitzacio_constant.png'),full_page=True)
  assert not errors,errors
  browser.close()
print('7 renderitzacions Jinja + Chromium (390 px), sense errors JS ni desbordament horitzontal; gràfic SVG verificat. No són proves HTTP Flask.')
