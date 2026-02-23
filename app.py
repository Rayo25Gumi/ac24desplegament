from flask import Flask, render_template, redirect, url_for, session, request
from flask_migrate import Migrate
from flask_caching import Cache
from flask_session import Session

from config import DevelopmentConfig
from models import db, Usuario, Categoria, Articulo, Comentario

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

db.init_app(app)
migrate = Migrate(app, db)
cache = Cache(app)
Session(app)

# ---------------------------
# Rutas públicas
# ---------------------------

@app.route("/")
@cache.cached(timeout=300)
def inicio():
    articulos = Articulo.query.filter_by(publicado=True).all()
    return render_template("index.html", articulos=articulos)


@app.route("/articulo/<int:id>")
@cache.cached(timeout=300, query_string=True)
def ver_articulo(id):
    articulo = Articulo.query.get_or_404(id)
    comentarios = Comentario.query.filter_by(articulo_id=id).all()
    return render_template("articulo.html", articulo=articulo, comentarios=comentarios)


@app.route("/categoria/<int:id>")
@cache.cached(timeout=300, query_string=True)
def ver_categoria(id):
    categoria = Categoria.query.get_or_404(id)
    articulos = Articulo.query.filter_by(categoria_id=id, publicado=True).all()
    return render_template("categoria.html", categoria=categoria, articulos=articulos)

# ---------------------------
# Admin
# ---------------------------

@app.route("/admin/articulos")
def admin_articulos():
    if "username" not in session:
        return redirect(url_for("inicio"))

    usuario = Usuario.query.filter_by(username=session["username"]).first()
    articulos = Articulo.query.filter_by(usuario_id=usuario.id).all()
    return render_template("admin_articulos.html", articulos=articulos)


@app.route("/admin/crear-articulo", methods=["GET", "POST"])
def crear_articulo():
    if "username" not in session:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        usuario = Usuario.query.filter_by(username=session["username"]).first()

        articulo = Articulo(
            titulo=request.form["titulo"],
            contenido=request.form["contenido"],
            categoria_id=request.form["categoria_id"],
            usuario_id=usuario.id,
            publicado=True,
        )

        db.session.add(articulo)
        db.session.commit()
        cache.clear()

        return redirect(url_for("admin_articulos"))

    categorias = Categoria.query.all()
    return render_template("crear_articulo.html", categorias=categorias)


@app.route("/admin/editar-articulo/<int:id>", methods=["GET", "POST"])
def editar_articulo(id):
    if "username" not in session:
        return redirect(url_for("inicio"))

    articulo = Articulo.query.get_or_404(id)
    usuario = Usuario.query.filter_by(username=session["username"]).first()

    if articulo.usuario_id != usuario.id:
        return redirect(url_for("inicio"))

    if request.method == "POST":
        articulo.titulo = request.form["titulo"]
        articulo.contenido = request.form["contenido"]
        articulo.categoria_id = request.form["categoria_id"]

        db.session.commit()
        cache.clear()

        return redirect(url_for("admin_articulos"))

    categorias = Categoria.query.all()
    return render_template("editar_articulo.html", articulo=articulo, categorias=categorias)


@app.route("/admin/eliminar-articulo/<int:id>")
def eliminar_articulo(id):
    if "username" not in session:
        return redirect(url_for("inicio"))

    articulo = Articulo.query.get_or_404(id)
    usuario = Usuario.query.filter_by(username=session["username"]).first()

    if articulo.usuario_id != usuario.id:
        return redirect(url_for("inicio"))

    db.session.delete(articulo)
    db.session.commit()
    cache.clear()

    return redirect(url_for("admin_articulos"))

# ---------------------------

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)