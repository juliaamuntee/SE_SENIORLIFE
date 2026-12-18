import pytest
from app import create_app
from app.repository import Repositori

def test_contactes(tmp_path):
    r=Repositori(str(tmp_path/'d.db'));r.inicialitza()
    assert {p['id'] for p in r.contactes(1)}=={2,10,11,12}
    assert [p['id'] for p in r.contactes(1,'MARIA')]==[10]
    assert r.contactes(10)==[]
    assert not next(p for p in r.contactes(1) if p['id']==11)['disponible']

@pytest.mark.parametrize('f',[1,2])
def test_quatre_seccions(tmp_path,f):
    pytest.importorskip('flask');a=create_app(str(tmp_path/'d.db'));a.config['TESTING']=True;c=a.test_client()
    c.post('/entrar',data={'familiar':f})
    for url in ('/','/contactes','/salut','/perfil'):
        r=c.get(url);assert r.status_code==200
        for dest in ('/','/contactes','/salut','/perfil'):assert f'href="{dest}"' in r.get_data(as_text=True)
    assert c.get('/contactes/10/trucada?estat=activa').status_code==200
    assert c.get('/contactes/13/trucada').status_code==403
    assert c.get('/contactes/10/trucada?estat=invalid').status_code==400
