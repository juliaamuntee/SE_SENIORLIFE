"""Contractes i lògica CU10. No depèn de Flask."""
from datetime import datetime,timedelta
from .repository import PARAMS
class AccesDenegat(Exception): pass
class PeticioInvalida(Exception): pass
class ServeiSalut:
    def __init__(self,repo): self.repo=repo
    def comprova_permis(self,f,g,medicacio=False):
        """Pre: identificadors de sessió i persona. Post: autoritza sense modificar dades; altrament AccesDenegat."""
        p=self.repo.permis(f,g)
        if not p or not p['salut'] or (medicacio and not p['medicacio']): raise AccesDenegat
        return p
    def persones_autoritzades(self,f):
        """Post: només perfils amb autorització de salut, inclosos perfils sense dades."""
        res=self.repo.autoritzats(f)
        for p in res:
            dades=self.dades_salut(f,p['id']); states={d['estat'] for d in dades}
            p['estat']='Encara sense dades' if 'ok' not in states and 'desactivat' not in states else 'Parcialment actiu' if 'desactivat' in states else 'Monitoratge actiu'
        return res
    def perfil(self,f,g):
        """Post: perfil autoritzat i relació del familiar amb la persona monitorada."""
        p=self.comprova_permis(f,g); return {**self.repo.persona(g),**p}
    def dades_salut(self,f,g,dies=7):
        """Pre: dies ∈ {1,7,30}. Post: una entrada per constant configurada; mai valors desactivats. Interval referit a la darrera mesura de cada constant. Errors: AccesDenegat, PeticioInvalida."""
        self.comprova_permis(f,g)
        if dies not in (1,7,30): raise PeticioInvalida
        flags={m['constant']:m['actiu'] for m in self.repo.monitoratges(g)}; res=[]
        for k,nom,u,_,_ in PARAMS:
            if k not in flags: continue
            rows=self.repo.mesures(g,k) if flags[k] else []
            if rows:
                end=datetime.fromisoformat(rows[-1]['data']); start=(end-timedelta(days=dies-1)).replace(hour=0,minute=0,second=0,microsecond=0)
                rows=[r for r in rows if datetime.fromisoformat(r['data'])>=start]
                # Períodes llargs: darrera lectura diària; resum calculat sobre els punts mostrats.
                if dies>1: rows=list({r['data'][:10]:r for r in rows}.values())
            vals=[r['valor'] for r in rows]; n=len(vals)
            res.append(dict(clau=k,constant=nom,unitat=u,estat='desactivat' if not flags[k] else 'ok' if n else 'sense_dades',mesura=rows[-1] if n else None,serie=rows,minim=min(vals) if n else None,maxim=max(vals) if n else None,mitjana=round(sum(vals)/n,1) if n else None))
        return res
    def detall(self,f,g,k,dies=7):
        """Post: dades d'una constant autoritzada o estat sense valors; clau desconeguda: PeticioInvalida."""
        for d in self.dades_salut(f,g,dies):
            if d['clau']==k:return d
        raise PeticioInvalida
    def medicacio(self,f,g):
        """Pre: permisos de salut i medicació. Post: llista de pautes fictícies; AccesDenegat si manca algun permís."""
        self.comprova_permis(f,g,True); return self.repo.medicacio(g)
    def dispositius(self,f,g):
        """Pre: permís salut. Post: dispositius simulats del perfil autoritzat."""
        self.comprova_permis(f,g); return self.repo.dispositius(g)

    def perfil_propi(self,f):
        """Retorna exclusivament el perfil de la identitat de sessió."""
        p=self.repo.perfil_propi(f)
        if p is None: raise AccesDenegat
        return p
    def actualitza_perfil(self,f,nom,edat,idioma,text_gran,contrast):
        """Valida i desa el perfil propi; mai modifica permisos de salut."""
        self.perfil_propi(f)
        nom=nom.strip()
        try: edat=int(edat)
        except (ValueError,TypeError): raise PeticioInvalida
        if not 2<=len(nom)<=80 or not 18<=edat<=120 or idioma not in ('ca','es','en') or text_gran not in (0,1) or contrast not in (0,1): raise PeticioInvalida
        self.repo.desa_perfil(f,nom,edat,idioma,text_gran,contrast)
        return self.perfil_propi(f)
