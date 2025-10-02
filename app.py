from flask import Flask, render_template, redirect, url_for, flash, request, jsonify
from config import Config
from models import db, Usuario, Producto, Pedido, DetallePedido, Receta, Ingrediente, Resena, Pago

from forms import RegistroUsuarioForm, LoginForm, ProductoForm, IngredienteForm, RecetaForm, PedidoForm
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, login_user, logout_user, login_required, current_user
from forms import RegistroUsuarioForm, LoginForm, ProductoForm, IngredienteForm, RecetaForm, PedidoForm


app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# --- Flask-Login ---
login_manager = LoginManager(app)
login_manager.login_view = "login"

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# ========================
# Rutas principales
# ========================
@app.route("/")
def home():
    categorias_destacadas = ['tortas', 'postres', 'detalles']
    productos_por_categoria = {cat: Producto.query.filter_by(categoria=cat).limit(1).all() for cat in categorias_destacadas}
    return render_template("home.html", productos_por_categoria=productos_por_categoria)

@app.route("/aboutus")
def aboutus():
    return render_template("aboutus.html")

@app.route("/productos/<categoria>")
def productos_categoria(categoria):
    productos = Producto.query.filter_by(categoria=categoria).all()
    return render_template("productos.html", productos=productos, categoria=categoria)

@app.route("/contactenos")
def contactenos():
    return render_template("contactenos.html")

@app.route("/carrito")
@login_required
def carrito():
    return render_template("carrito.html")

@app.route("/panel")
@login_required
def panel():
    if current_user.rol not in ['empleado', 'admin']:
        flash("No tienes permisos para ver esta página", "danger")
        return redirect(url_for("home"))
    return render_template("panel.html",
                           usuarios=Usuario.query.all(),
                           productos=Producto.query.all(),
                           pedidos=Pedido.query.all(),
                           detalle_pedidos=DetallePedido.query.all(),
                           recetas=Receta.query.all(),
                           ingredientes=Ingrediente.query.all(),
                           resenas=Resena.query.all(),
                           pagos=Pago.query.all())

# ========================
# Usuarios
# ========================
@app.route("/usuarios")
@login_required
def usuarios():
    if current_user.rol != 'admin':
        flash("No tienes permisos para ver esta página", "danger")
        return redirect(url_for("home"))
    return render_template("index.html", usuarios=Usuario.query.all())

@app.route("/registrar", methods=["GET", "POST"])
def registrar():
    form = RegistroUsuarioForm()
    if form.validate_on_submit():
        if Usuario.query.filter_by(email=form.email.data).first():
            form.email.errors.append("Este email ya está registrado.")
            return render_template("registrar.html", form=form)

        nuevo_usuario = Usuario(
            nombre=form.nombre.data,
            email=form.email.data,
            password=generate_password_hash(form.password.data),
            telefono=form.telefono.data,
            direccion=form.direccion.data,
            rol=form.rol.data,
            fecha_registro=datetime.utcnow()
        )
        db.session.add(nuevo_usuario)
        db.session.commit()
        flash("Usuario registrado exitosamente ✅", "success")
        return redirect(url_for("login"))

    return render_template("registrar.html", form=form)

@app.route("/login", methods=["GET", "POST"])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        usuario = Usuario.query.filter_by(email=form.email.data).first()
        if usuario and check_password_hash(usuario.password, form.password.data):
            login_user(usuario)
            flash(f"¡Bienvenido de nuevo, {usuario.nombre}!", "success")

            # Redirección según rol
            if usuario.rol == 'cliente':
                return redirect(url_for("home"))
            else:  # admin y empleado van directo al panel
                return redirect(url_for("panel"))
        else:
            flash("Correo o contraseña incorrectos ❌", "danger")
    return render_template("login.html", form=form)


@app.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Has cerrado sesión correctamente 👋", "info")
    return redirect(url_for("home"))

@app.route("/perfil")
@login_required
def perfil():
    if current_user.rol != 'cliente':
        flash("Solo los clientes pueden acceder a esta página", "danger")
        return redirect(url_for("home"))
    
    # Obtener los pedidos del usuario logueado
    pedidos = Pedido.query.filter_by(usuario_id=current_user.id_usuario).order_by(Pedido.fecha_pedido.desc()).all()
    return render_template("perfil.html", usuario=current_user, pedidos=pedidos)

@app.route("/pedido/<int:id_pedido>")
@login_required
def detalle_pedido(id_pedido):
    pedido = Pedido.query.get_or_404(id_pedido)
    
    # Validar que el pedido pertenezca al usuario logueado
    if pedido.usuario_id != current_user.id_usuario and current_user.rol == 'cliente':
        flash("No tienes permiso para ver este pedido", "danger")
        return redirect(url_for("perfil"))

    detalles = DetallePedido.query.filter_by(pedido_id=id_pedido).all()
    return render_template("detalle_pedido.html", pedido=pedido, detalles=detalles)


# ========================
# Pedidos
# ========================
@app.route("/pedidos")
@login_required
def ver_pedidos():
    if current_user.rol not in ['empleado', 'admin']:
        flash("No tienes permisos para ver esta página", "danger")
        return redirect(url_for("home"))
    return render_template("pedidos.html", pedidos=Pedido.query.all())

@app.route("/finalizar_pedido", methods=["POST"])
@login_required
def finalizar_pedido():
    if current_user.rol != 'cliente':
        flash("Solo los clientes pueden realizar pedidos", "danger")
        return redirect(url_for("home"))

    datos = request.json
    datos_carrito = datos.get("productos")
    direccion = datos.get("direccion")
    telefono = datos.get("telefono")

    if not datos_carrito:
        return jsonify({"error": "Carrito vacío"}), 400
    if not direccion or not telefono:
        return jsonify({"error": "Debe proporcionar dirección y teléfono"}), 400

    total = sum(
        Producto.query.get(item['id_producto']).precio * item['cantidad']
        for item in datos_carrito
    )

    # Guardar pedido con dirección y teléfono
    nuevo_pedido = Pedido(
        usuario_id=current_user.id_usuario,
        fecha_pedido=datetime.utcnow(),
        total=total,
        direccion=direccion,
        telefono=telefono
    )
    db.session.add(nuevo_pedido)
    db.session.commit()

    # Guardar detalles del pedido
    for item in datos_carrito:
        detalle = DetallePedido(
            pedido_id=nuevo_pedido.id_pedido,
            producto_id=item['id_producto'],
            cantidad=item['cantidad'],
            subtotal=Producto.query.get(item['id_producto']).precio * item['cantidad']
        )
        db.session.add(detalle)
    db.session.commit()

    return jsonify({"mensaje": "Pedido registrado con éxito"})


# ========================
# Admin: registrar productos, ingredientes y recetas
# ========================
def admin_required(func):
    @login_required
    def wrapper(*args, **kwargs):
        if current_user.rol not in ['admin', 'empleado']:
            flash('No tienes permisos', 'danger')
            return redirect(url_for('home'))
        return func(*args, **kwargs)
    wrapper.__name__ = func.__name__
    return wrapper

@app.route('/registrar_producto', methods=['GET','POST'])
@admin_required
def registrar_producto():
    form = ProductoForm()
    if form.validate_on_submit():
        nuevo = Producto(
            nombre=form.nombre.data,
            categoria=form.categoria.data,
            precio=form.precio.data,
            imagen=form.imagen.data
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('Producto registrado', 'success')
        return redirect(url_for('panel'))
    return render_template('registrar_producto.html', form=form)

@app.route('/registrar_ingrediente', methods=['GET','POST'])
@admin_required
def registrar_ingrediente():
    form = IngredienteForm()
    if form.validate_on_submit():
        nuevo = Ingrediente(
            nombre=form.nombre.data,
            unidad=form.unidad.data,
            cantidad=form.cantidad.data,
            costo_unitario=form.costo_unitario.data
        )
        db.session.add(nuevo)
        db.session.commit()
        flash('Ingrediente registrado', 'success')
        return redirect(url_for('panel'))
    return render_template('registrar_ingrediente.html', form=form)

@app.route('/registrar_receta', methods=['GET','POST'])
@admin_required
def registrar_receta():
    form = RecetaForm()
    if form.validate_on_submit():
        nueva = Receta(
            id_producto=form.id_producto.data,
            id_ingrediente=form.id_ingrediente.data,
            cantidad_necesaria=form.cantidad_necesaria.data
        )
        db.session.add(nueva)
        db.session.commit()
        flash('Receta registrada', 'success')
        return redirect(url_for('panel'))
    return render_template('registrar_receta.html', form=form)

# ========================
# Ejecutar app
# ========================
if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)
