"""MVC Controller i Application Factory."""
import os,sqlite3,secrets,hmac
from .repository import Repositori
from .service import ServeiSalut,AccesDenegat,PeticioInvalida

def create_app(db=None):
    from flask import Flask,render_template,request,session,redirect,abort,url_for,jsonify
    app=Flask(__name__); app.secret_key=os.environ.get('SECRET_KEY') or os.urandom(32)
    db=db or os.environ.get('SENIORLIFE_DB','seniorlife_v3.db'); repo=Repositori(db)
    if not os.path.exists(db): repo.inicialitza()
    repo.prepara_perfils()
    servei=ServeiSalut(repo)
    def usuari():
        f=session.get('familiar')
        if f not in [p['id'] for p in repo.familiars()]: abort(401)
        return f
    def periode():
        try: d=int(request.args.get('dies','7'))
        except ValueError: raise PeticioInvalida
        if d not in (1,7,30): raise PeticioInvalida
        return d
    @app.get('/')
    def inici():
        f=session.get('familiar')
        if f not in [p['id'] for p in repo.familiars()]: f=None
        return render_template('home.html',familiars=repo.familiars(),f=f,perfil=repo.perfil_propi(f) if f else None)
    @app.get('/salut')
    def familiars():
        f=session.get('familiar')
        if not repo.perfil_propi(f): return redirect(url_for('inici'))
        return render_template('inici.html',familiars=repo.familiars(),f=f,persones=servei.persones_autoritzades(f))
    @app.get('/contactes')
    def contactes():
        f=session.get('familiar')
        if not repo.perfil_propi(f): return redirect(url_for('inici'))
        q=request.args.get('q','').strip()[:80]
        contactes=repo.contactes(f,q)
        return render_template('contactes.html',contactes=contactes,q=q)
    @app.get('/contactes/<int:g>/trucada')
    def trucada(g):
        f=usuari()
        p=next((x for x in repo.contactes(f) if x['id']==g),None)
        if not p: raise AccesDenegat
        estat=request.args.get('estat','espera')
        if estat not in ('espera','activa','no_disponible'): raise PeticioInvalida
        return render_template('trucada.html',p=p,estat=estat)
    @app.post('/entrar')
    def entrar():
        f=request.form.get('familiar',type=int)
        if f not in [p['id'] for p in repo.familiars()]: abort(400)
        session.clear(); session['familiar']=f; return redirect(url_for('inici'))
    @app.post('/sortir')
    def sortir(): session.clear(); return redirect(url_for('inici'))
    @app.context_processor
    def preferencies():
        f=session.get('familiar')
        return dict(preferencies=repo.perfil_propi(f) if f else None)
    @app.route('/perfil',methods=['GET','POST'])
    def perfil_propi():
        if request.method=='GET' and not repo.perfil_propi(session.get('familiar')): return redirect(url_for('inici'))
        f=usuari()
        token=session.setdefault('perfil_csrf',secrets.token_urlsafe(32))
        if request.method=='POST':
            if not hmac.compare_digest(token,request.form.get('csrf','')): abort(400)
            try:
                servei.actualitza_perfil(f,request.form.get('nom',''),request.form.get('edat'),request.form.get('idioma',''),int('text_gran' in request.form),int('contrast' in request.form))
            except PeticioInvalida:
                return render_template('perfil.html',p=servei.perfil_propi(f),token=token,error='Revisa el nom i l’edat (18–120 anys).'),400
            return redirect(url_for('perfil_propi',desat=1))
        return render_template('perfil.html',p=servei.perfil_propi(f),token=token,desat=request.args.get('desat')=='1')
    @app.get('/salut/<int:g>')
    def salut(g):
        f=usuari(); p=servei.perfil(f,g); dades=servei.dades_salut(f,g,periode()); return render_template('panell.html',p=p,dades=dades)
    @app.get('/salut/<int:g>/detall/<k>')
    def detall(g,k):
        f=usuari(); p=servei.perfil(f,g); dies=periode(); d=servei.detall(f,g,k,dies)
        extra=servei.detall(f,g,'interrupcions',dies) if k=='son' and d['estat']=='ok' else None
        return render_template('detall.html',p=p,d=d,dies=dies,extra=extra)
    @app.get('/api/salut/<int:g>/<k>')
    def serie(g,k): return jsonify(servei.detall(usuari(),g,k,periode()))
    @app.get('/salut/<int:g>/medicacio')
    def medicacio(g):
        f=usuari(); p=servei.perfil(f,g)
        try: med=servei.medicacio(f,g)
        except AccesDenegat:
            return render_template('error.html',titol='Medicació no autoritzada',missatge='Pots consultar la salut, però no la posologia de la medicació.',back=url_for('salut',g=g),back_label='Tornar al resum de salut'),403
        return render_template('llista.html',p=p,titol='Medicació',med=med,devices=None)
    @app.get('/salut/<int:g>/dispositius')
    def dispositius(g):
        f=usuari(); return render_template('llista.html',p=servei.perfil(f,g),titol='Dispositius',devices=servei.dispositius(f,g),med=None)
    def error(t,m,c):
        if request.path.startswith('/api/'): return jsonify(error=m),c
        return render_template('error.html',titol=t,missatge=m,retry=request.full_path if c==503 else None),c
    app.register_error_handler(AccesDenegat,lambda e:error('Accés no permès','No tens permís per veure aquestes dades. La privacitat de la persona es respecta.',403))
    app.register_error_handler(PeticioInvalida,lambda e:error('Consulta no vàlida','Tria un paràmetre o període disponible.',400))
    app.register_error_handler(sqlite3.Error,lambda e:error('Error de recuperació','No s’han pogut recuperar les dades. Torna-ho a provar.',503))
    app.register_error_handler(401,lambda e:error('Identificació necessària','Selecciona un perfil de demostració.',401))
    return app
