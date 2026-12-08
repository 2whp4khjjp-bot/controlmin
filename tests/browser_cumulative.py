from playwright.sync_api import sync_playwright,expect
from pathlib import Path
import os,shutil,json,csv,struct,zipfile
OUT=Path(os.environ.get('CONTROLMIN_TEST_OUTPUT',str(Path(__file__).resolve().parents[1]/'test-results')));OUT.mkdir(exist_ok=True)
URL=os.environ.get('CONTROLMIN_TEST_URL','http://127.0.0.1:4173')
with sync_playwright() as p:
 b=p.chromium.launch(headless=True,executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or p.chromium.executable_path,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':1050});errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(URL);page.get_by_role('button',name='Explorar con datos ficticios').click()
 page.evaluate("""()=>{
 const db=JSON.parse(localStorage.getItem('controlmin.v1')),base=db.matches[0];
 const first={...base,id:'c1',date:'2026-01-01',events:[],periods:[{start:0,end:30}],finished:true};
 db.matches=[first,{...structuredClone(first),id:'c2',date:'2026-01-02',competition:'friendly',round:null,venue:'away',score:{for:2,against:1}},
 {...structuredClone(first),id:'c3',teamId:db.teams[1].id,date:'2026-01-03',periods:[{start:0,end:90}]},
 {...structuredClone(first),id:'future',date:'2999-01-01'},
 {...structuredClone(first),id:'unfinished',finished:false}];
 localStorage.setItem('controlmin.v1',JSON.stringify(db));
 }""")
 page.reload();page.locator('.nav[data-view="reports"]').click();page.get_by_role('button',name='Informe acumulado',exact=True).click()
 expect(page.locator('h1')).to_have_text('Informe acumulado')
 page.locator('#cumulative-until').fill('2026-01-03');page.locator('#cumulative-until').press('Tab')
 assert page.locator('.cumulative-fixture').count()==2
 expect(page.locator('.cumulative-fixtures')).to_contain_text('Amistoso')
 page.locator('[data-action="sort-cumulative"][data-key="total"]').click();page.locator('[data-action="sort-cumulative"][data-key="total"]').click()
 first=page.locator('.cumulative-totals tbody tr').first.locator('strong').first.inner_text()
 expect(page.locator('.cumulative-totals tbody tr').first).to_contain_text('1 min')
 before=page.evaluate("JSON.parse(localStorage.getItem('controlmin.v1')).matches")
 page.get_by_role('button',name='Exportar acumulado',exact=True).click()
 with page.expect_download() as dl:page.get_by_role('button',name='CSV para Excel',exact=True).click()
 rows=list(csv.reader(open(dl.value.path(),encoding='utf-8-sig'),delimiter=';'));i=next(i for i,row in enumerate(rows) if row and row[0]=='Jugador')
 assert rows[i+1][0]==first and rows[i+1][4]=='1' and rows[i+1][6]=='60'
 assert '2026-01-03' in dl.value.suggested_filename
 with page.expect_download() as dl:page.get_by_role('button',name='PDF móvil 9:16',exact=True).click()
 pdf=Path(dl.value.path()).read_bytes();assert pdf.count(b'/MediaBox [0 0 306 544]')==6
 (OUT/'informe-acumulado-9x16.pdf').write_bytes(pdf)
 with page.expect_download() as dl:page.get_by_role('button',name='Imágenes 9:16 (ZIP)',exact=True).click()
 with zipfile.ZipFile(dl.value.path()) as z:
  assert len(z.namelist())==6
  for name in z.namelist():assert struct.unpack('>II',z.read(name)[16:24])==(1080,1920)
 with page.expect_download() as dl:page.get_by_role('button',name='Imagen continua (PNG)',exact=True).click()
 assert struct.unpack('>II',Path(dl.value.path()).read_bytes()[16:24])==(1080,11520)
 with page.expect_download() as dl:page.get_by_role('button',name='JSON del informe',exact=True).click()
 packet=json.load(open(dl.value.path()));assert packet['kind']=='cumulative-report' and len(packet['matches'])==2 and packet['players'][0]['name']==first
 page.evaluate("window.print=()=>{window.__printTitle=document.title}")
 page.get_by_role('button',name='Imprimir en A4 vertical',exact=True).click()
 assert page.evaluate('window.__printTitle').startswith('Informe acumulado - CD Norte')
 page.emulate_media(media='print');assert page.locator('.cumulative-controls').is_hidden();assert page.locator('.support-banner').is_hidden()
 page.pdf(path=str(OUT/'informe-acumulado-a4.pdf'),prefer_css_page_size=True,print_background=True);page.emulate_media(media='screen')
 page.locator('#cumulative-team').select_option('all')
 assert page.locator('.cumulative-fixture').count()==3
 assert page.locator('.cumulative-totals tbody tr').count()==12
 expect(page.locator('.cumulative-totals tbody tr').first).to_contain_text('3 min')
 page.locator('#cumulative-details').check();assert page.locator('.cumulative-match').count()==3
 # The detailed PDF contains actual timeline pages and tactical event pages.
 page.get_by_role('button',name='Exportar acumulado',exact=True).click()
 with page.expect_download() as dl:page.get_by_role('button',name='PDF móvil 9:16',exact=True).click()
 detailed=Path(dl.value.path()).read_bytes();assert detailed.count(b'/MediaBox [0 0 306 544]')==18
 with page.expect_download() as dl:page.get_by_role('button',name='CSV para Excel',exact=True).click()
 assert 'Min_1a' in Path(dl.value.path()).read_text(encoding='utf-8-sig')
 page.get_by_role('button',name='Cerrar',exact=True).click()
 page.locator('#cumulative-details').uncheck()
 page.locator('#cumulative-until').fill('2025-01-01');page.locator('#cumulative-until').press('Tab')
 expect(page.get_by_text('No hay partidos para este filtro',exact=True)).to_be_visible()
 expect(page.get_by_role('button',name='Exportar acumulado',exact=True)).to_be_disabled()
 page.locator('#cumulative-until').fill('2026-01-03');page.locator('#cumulative-until').press('Tab')
 page.set_viewport_size({'width':390,'height':844});assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
 page.screenshot(path=str(OUT/'acumulado-movil.png'),full_page=True)
 assert page.evaluate("JSON.parse(localStorage.getItem('controlmin.v1')).matches")==before
 page.reload();page.locator('.nav[data-view="reports"]').click();page.get_by_role('button',name='Informe acumulado',exact=True).click()
 expect(page.locator('[data-action="sort-cumulative"][data-key="total"]')).to_contain_text('↓')
 assert not errors,errors
 print('PASS: acumulado por equipo y fecha, identidad compartida, redondeo, orden, PDF/ZIP/PNG/CSV/JSON/A4, detalle, móvil y datos intactos',flush=True)
 b.close()
