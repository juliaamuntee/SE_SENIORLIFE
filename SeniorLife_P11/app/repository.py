"""Repository: accés parametrizat a SQLite i dades sintètiques."""
import sqlite3, math
from datetime import datetime, timedelta
from contextlib import closing
PARAMS = [('cor','Freqüència cardíaca','bpm',72,5),('oxigen','Saturació d’oxigen','%',96,1),('temperatura','Temperatura','°C',36.5,.3),('passos','Activitat','passos',4200,900),('son','Descans','h',6.8,1),('interrupcions','Interrupcions','vegades',2,1)]
SCHEMA='''
CREATE TABLE persona(id INTEGER PRIMARY KEY, nom TEXT NOT NULL, edat INTEGER, rol TEXT NOT NULL);
CREATE TABLE permis(familiar INTEGER REFERENCES persona(id), gran INTEGER REFERENCES persona(id), relacio TEXT NOT NULL, salut INTEGER NOT NULL CHECK(salut IN(0,1)), medicacio INTEGER NOT NULL CHECK(medicacio IN(0,1)), PRIMARY KEY(familiar,gran), CHECK(medicacio<=salut));
CREATE TABLE monitoratge(gran INTEGER REFERENCES persona(id), constant TEXT, actiu INTEGER NOT NULL CHECK(actiu IN(0,1)), PRIMARY KEY(gran,constant));
CREATE TABLE mesura(id INTEGER PRIMARY KEY, gran INTEGER, constant TEXT, valor REAL NOT NULL CHECK(valor>=0), unitat TEXT NOT NULL, data TEXT NOT NULL, FOREIGN KEY(gran,constant) REFERENCES monitoratge(gran,constant), UNIQUE(gran,constant,data));
CREATE TABLE medicacio(id INTEGER PRIMARY KEY, gran INTEGER REFERENCES persona(id), nom TEXT NOT NULL, posologia TEXT NOT NULL, horari TEXT NOT NULL);
CREATE TABLE dispositiu(id INTEGER PRIMARY KEY, gran INTEGER REFERENCES persona(id), nom TEXT, constants TEXT, connectat INTEGER NOT NULL CHECK(connectat IN(0,1)), sincronitzacio TEXT);
'''
class Repositori:
    def __init__(self,ruta): self.ruta=ruta
    def connexio(self):
        c=sqlite3.connect(self.ruta); c.row_factory=sqlite3.Row; c.execute('PRAGMA foreign_keys=ON'); return c
    def _q(self,sql,*p):
        with closing(self.connexio()) as c: return [dict(r) for r in c.execute(sql,p)]
    def inicialitza(self):
        with closing(self.connexio()) as c, c:
            c.executescript(SCHEMA)
            c.executemany('INSERT INTO persona VALUES(?,?,?,?)',[(1,'Anna Serra Font',48,'familiar'),(2,'Pere Font',45,'familiar'),(10,'Maria Font Puig',78,'gran'),(11,'Joan',81,'gran'),(12,'Rosa',75,'gran'),(13,'Lluís',80,'gran')])
            c.executemany('INSERT INTO permis VALUES(?,?,?,?,?)',[(1,10,'Mare',1,1),(1,12,'Tieta',1,1),(1,11,'Oncle',1,0),(1,13,'Veí',0,0),(2,10,'Mare',1,0),(2,12,'Tieta',0,0)])
            end=datetime(2026,12,16,9)
            for g in (10,11,12):
                for key,_,unit,base,amp in PARAMS:
                    active=not(g==12 and key in ('son','interrupcions'))
                    c.execute('INSERT INTO monitoratge VALUES(?,?,?)',(g,key,int(active)))
                    if g==11: continue
                    for i in range(30):
                        d=end-timedelta(days=29-i)
                        # Es conserva una mesura històrica desactivada per provar que no es filtra.
                        v=base+amp*math.sin((i-29)*.85+(0 if g==10 else .6))
                        if key in ('passos','interrupcions'): v=round(v)
                        else: v=round(v,1)
                        c.execute('INSERT INTO mesura(gran,constant,valor,unitat,data) VALUES(?,?,?,?,?)',(g,key,max(0,v),unit,d.isoformat(timespec='minutes')))
                    if key in ('cor','oxigen','temperatura'):
                        for hour in (0,3,6):
                            d=end.replace(hour=hour)
                            c.execute('INSERT INTO mesura(gran,constant,valor,unitat,data) VALUES(?,?,?,?,?)',(g,key,round(base+amp*math.sin(hour),1),unit,d.isoformat(timespec='minutes')))
            for g in (10,12):
                c.executemany('INSERT INTO medicacio(gran,nom,posologia,horari) VALUES(?,?,?,?)',[(g,'Medicament fictici A','1 comprimit · cada 12 h','09:00 i 21:00'),(g,'Medicament fictici B','5 ml · després de dinar','14:00')])
                c.executemany('INSERT INTO dispositiu(gran,nom,constants,connectat,sincronitzacio) VALUES(?,?,?,?,?)',[(g,'Polsera simulada','Cor, oxigen, passos i son',1,end.isoformat(timespec='minutes')),(g,'Termòmetre simulat','Temperatura',int(g==10),end.isoformat(timespec='minutes'))])
    def familiars(self): return self._q("SELECT id,nom FROM persona WHERE rol='familiar' ORDER BY id")
    def autoritzats(self,f): return self._q('SELECT p.id,p.nom,p.edat,x.relacio FROM persona p JOIN permis x ON x.gran=p.id WHERE x.familiar=? AND x.salut=1 ORDER BY p.id',f)
    def permis(self,f,g):
        r=self._q('SELECT salut,medicacio,relacio FROM permis WHERE familiar=? AND gran=?',f,g); return r[0] if r else None
    def persona(self,g):
        r=self._q('SELECT id,nom,edat FROM persona WHERE id=?',g); return r[0] if r else None
    def monitoratges(self,g): return self._q('SELECT constant,actiu FROM monitoratge WHERE gran=?',g)
    def mesures(self,g,k): return self._q('SELECT valor,unitat,data FROM mesura WHERE gran=? AND constant=? ORDER BY data',g,k)
    def medicacio(self,g): return self._q('SELECT nom,posologia,horari FROM medicacio WHERE gran=?',g)
    def dispositius(self,g): return self._q('SELECT nom,constants,connectat,sincronitzacio FROM dispositiu WHERE gran=?',g)

    def prepara_perfils(self):
        """Migració compatible amb la base de dades existent."""
        with closing(self.connexio()) as c, c:
            c.execute("CREATE TABLE IF NOT EXISTS preferencia (persona INTEGER PRIMARY KEY REFERENCES persona(id), idioma TEXT NOT NULL DEFAULT 'ca', text_gran INTEGER NOT NULL DEFAULT 0 CHECK(text_gran IN(0,1)), contrast INTEGER NOT NULL DEFAULT 0 CHECK(contrast IN(0,1)))")
    def perfil_propi(self,f):
        r=self._q("SELECT p.id,p.nom,p.edat,COALESCE(x.idioma,'ca') idioma,COALESCE(x.text_gran,0) text_gran,COALESCE(x.contrast,0) contrast FROM persona p LEFT JOIN preferencia x ON x.persona=p.id WHERE p.id=? AND p.rol='familiar'",f)
        return r[0] if r else None
    def desa_perfil(self,f,nom,edat,idioma,text_gran,contrast):
        with closing(self.connexio()) as c, c:
            r=c.execute("UPDATE persona SET nom=?,edat=? WHERE id=? AND rol='familiar'",(nom,edat,f))
            if r.rowcount!=1: raise ValueError('Perfil no disponible')
            c.execute("INSERT INTO preferencia VALUES(?,?,?,?) ON CONFLICT(persona) DO UPDATE SET idioma=excluded.idioma,text_gran=excluded.text_gran,contrast=excluded.contrast",(f,idioma,text_gran,contrast))

    def contactes(self,f,q=''):
        """Contactes de demostració independents dels permisos de salut."""
        ids={1:(2,10,11,12),2:(1,10,12)}.get(f,())
        if not ids: return []
        rows=self._q('SELECT id,nom,edat FROM persona WHERE id IN ('+','.join('?' for _ in ids)+') ORDER BY nom',*ids)
        return [dict(p,disponible=p['id']!=11) for p in rows if q.casefold() in p['nom'].casefold()]
