import sqlite3, pytest
from app import create_app
from app.repository import Repositori
from app.service import ServeiSalut,AccesDenegat,PeticioInvalida
@pytest.fixture
def repo(tmp_path):
    r=Repositori(str(tmp_path/'test.db'));r.inicialitza();return r
@pytest.fixture
def servei(repo):return ServeiSalut(repo)
def test_autoritzats(servei):assert [p['id'] for p in servei.persones_autoritzades(1)]==[10,11,12]
@pytest.mark.parametrize('f,g',[(1,13),(2,12),(1,999),(2,11)])
def test_denegat(servei,f,g):
    with pytest.raises(AccesDenegat):servei.dades_salut(f,g)
@pytest.mark.parametrize('dies,n',[(1,4),(7,7),(30,30)])
def test_periodes(servei,dies,n):
    d=servei.detall(1,10,'cor',dies);assert len(d['serie'])==n;assert d['minim']<=d['mesura']['valor']<=d['maxim'];assert d['mesura']['valor']==72
@pytest.mark.parametrize('k',['son','interrupcions'])
def test_desactivat(servei,repo,k):
    assert repo.mesures(12,k) # hi ha historial, però no s'ha d'exposar
    d=servei.detall(1,12,k);assert d['estat']=='desactivat' and d['mesura'] is None and d['serie']==[] and d['minim'] is None

def test_sense_dades(servei):assert all(d['estat']=='sense_dades' and not d['serie'] for d in servei.dades_salut(1,11))
def test_medicacio(servei):
    assert len(servei.medicacio(1,10))==2
    with pytest.raises(AccesDenegat):servei.medicacio(2,10)
def test_dispositius(servei):
    assert len(servei.dispositius(1,10))==2
    with pytest.raises(AccesDenegat):servei.dispositius(2,12)
def test_periode_invalid(servei):
    with pytest.raises(PeticioInvalida):servei.dades_salut(1,10,2)
def test_constant_invalida(servei):
    with pytest.raises(PeticioInvalida):servei.detall(1,10,'inventat')
def test_integritat(repo):
    c=repo.connexio()
    try:
        with pytest.raises(sqlite3.IntegrityError):c.execute("INSERT INTO mesura(gran,constant,valor,unitat,data) VALUES(10,'cor',-1,'bpm','2026-01-01')")
        assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
    finally:c.close()
@pytest.fixture
def client(repo):
    pytest.importorskip('flask');a=create_app(repo.ruta);a.config['TESTING']=True;c=a.test_client();c.post('/entrar',data={'familiar':1});return c
@pytest.mark.parametrize('url,code',[('/',200),('/salut/10',200),('/salut/12',200),('/salut/11',200),('/salut/13',403),('/salut/10/medicacio',200),('/salut/11/medicacio',403),('/salut/10/dispositius',200),('/salut/10/detall/cor?dies=30',200),('/salut/10/detall/oxigen',200),('/salut/10/detall/temperatura',200),('/salut/10/detall/passos',200),('/salut/10/detall/son',200),('/salut/10/detall/interrupcions',200),('/api/salut/13/cor',403),('/api/salut/10/cor?dies=2',400)])
def test_http(client,url,code):assert client.get(url).status_code==code
def test_api(client):
    assert len(client.get('/api/salut/10/cor?dies=30').json['serie'])==30
    assert client.get('/api/salut/12/son').json['serie']==[]
def test_pere(client):
    client.post('/entrar',data={'familiar':2});assert client.get('/salut/10').status_code==200;assert client.get('/salut/10/medicacio').status_code==403;assert client.get('/salut/12').status_code==403

def test_sessio(client):
    client.post('/sortir');assert client.get('/salut/10').status_code==401;assert client.get('/api/salut/10/cor').status_code==401

def test_error_recuperacio(client,repo):
    with sqlite3.connect(repo.ruta) as c:c.execute('DROP TABLE mesura')
    assert client.get('/salut/10').status_code==503

def test_servei_no_llegeix_mesures_sense_permis():
    from unittest.mock import Mock
    r=Mock();r.permis.return_value=None
    with pytest.raises(AccesDenegat):ServeiSalut(r).dades_salut(1,10)
    r.monitoratges.assert_not_called();r.mesures.assert_not_called()

def test_servei_no_llegeix_medicacio_sense_permis():
    from unittest.mock import Mock
    r=Mock();r.permis.return_value={'salut':1,'medicacio':0}
    with pytest.raises(AccesDenegat):ServeiSalut(r).medicacio(2,10)
    r.medicacio.assert_not_called()
