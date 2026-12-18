import pytest
from app import create_app
from app.repository import Repositori
from app.service import ServeiSalut,AccesDenegat,PeticioInvalida
@pytest.fixture
def repo(tmp_path):
    r=Repositori(str(tmp_path/'p.db'));r.inicialitza();r.prepara_perfils();return r

def test_desament(repo):
    s=ServeiSalut(repo);s.actualitza_perfil(1,'Anna Nova',49,'es',1,1)
    p=Repositori(repo.ruta).perfil_propi(1)
    assert (p['nom'],p['edat'],p['idioma'],p['text_gran'],p['contrast'])==('Anna Nova',49,'es',1,1)
    assert repo.perfil_propi(2)['nom']=='Pere Font'
    assert repo.permis(1,10)['salut']==1
@pytest.mark.parametrize('nom,edat,idioma',[('',48,'ca'),('Anna',200,'ca'),('Anna',48,'xx')])
def test_invalid(repo,nom,edat,idioma):
    with pytest.raises(PeticioInvalida):ServeiSalut(repo).actualitza_perfil(1,nom,edat,idioma,0,0)
    assert repo.perfil_propi(1)['nom']=='Anna Serra Font'
def test_no_gran(repo):
    with pytest.raises(AccesDenegat):ServeiSalut(repo).actualitza_perfil(10,'Maria Nova',78,'ca',0,0)
def test_migracio(repo):
    repo.prepara_perfils();assert repo.perfil_propi(1)['idioma']=='ca'
def test_http_perfil(repo):
    pytest.importorskip('flask');a=create_app(repo.ruta);a.config['TESTING']=True;c=a.test_client()
    assert c.get('/perfil').status_code==302
    c.post('/entrar',data={'familiar':1});assert c.get('/perfil').status_code==200
    assert c.post('/perfil',data={'nom':'Anna Nova'}).status_code==400
    with c.session_transaction() as sess: token=sess['perfil_csrf']
    r=c.post('/perfil',data={'csrf':token,'nom':'Anna Nova','edat':49,'idioma':'ca','text_gran':'on','id':2},follow_redirects=True)
    assert r.status_code==200 and 'Anna Nova' in r.get_data(as_text=True)
    assert repo.perfil_propi(2)['nom']=='Pere Font'
