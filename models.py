from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin

db = SQLAlchemy()

# ================================
# Tabla: usuarios
# ================================
class Usuario(db.Model, UserMixin):
    __tablename__ = 'usuarios'
    id_usuario = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(255), nullable=False)
    telefono = db.Column(db.String(50))
    direccion = db.Column(db.String(255))
    rol = db.Column(db.Enum('cliente', 'empleado', 'admin'), default='cliente')
    fecha_registro = db.Column(db.DateTime)

    pedidos = db.relationship('Pedido', backref='usuario', lazy=True)
    resenas = db.relationship('Resena', backref='usuario', lazy=True)

    def get_id(self):
        return str(self.id_usuario)


# ================================
# Tabla: productos
# ================================
class Producto(db.Model):
    __tablename__ = "productos"
    id_producto = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    categoria = db.Column(db.Enum('tortas', 'postres', 'detalles'), nullable=False)
    descripcion = db.Column(db.Text)
    precio = db.Column(db.Numeric(10, 2), nullable=False)
    imagen = db.Column(db.String(255))

    detalles = db.relationship('DetallePedido', backref='producto', lazy=True)
    recetas = db.relationship('Receta', backref='producto', lazy=True)
    resenas = db.relationship('Resena', backref='producto', lazy=True)


# ================================
# Tabla: ingredientes
# ================================
class Ingrediente(db.Model):
    __tablename__ = 'ingredientes'
    id_ingrediente = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    unidad = db.Column(db.String(20), nullable=False)
    cantidad = db.Column(db.Numeric(10, 2), nullable=False)
    costo_unitario = db.Column(db.Numeric(10, 2))

    recetas = db.relationship('Receta', backref='ingrediente', lazy=True)


# ================================
# Tabla: pedidos
# ================================
class Pedido(db.Model):
    __tablename__ = 'pedidos'
    id_pedido = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id_usuario'), nullable=False)
    fecha_pedido = db.Column(db.DateTime)
    total = db.Column(db.Numeric(10,2))
    direccion = db.Column(db.String(255))   # ← nuevo campo
    telefono = db.Column(db.String(50))     # ← nuevo campo

    detalles = db.relationship('DetallePedido', backref='pedido', lazy=True)
    pagos = db.relationship('Pago', backref='pedido', lazy=True)


# ================================
# Tabla: detalle_pedidos
# ================================
class DetallePedido(db.Model):
    __tablename__ = 'detalle_pedidos'
    id_detalle = db.Column(db.Integer, primary_key=True)
    pedido_id = db.Column(db.Integer, db.ForeignKey('pedidos.id_pedido'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id_producto'), nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    subtotal = db.Column(db.Numeric(10,2))


# ================================
# Tabla: pagos
# ================================
class Pago(db.Model):
    __tablename__ = 'pagos'
    id_pago = db.Column(db.Integer, primary_key=True)
    id_pedido = db.Column(db.Integer, db.ForeignKey('pedidos.id_pedido'), nullable=False)
    metodo = db.Column(db.Enum('efectivo', 'tarjeta', 'transferencia', 'nequi', 'daviplata'), nullable=False)
    monto = db.Column(db.Numeric(10,2), nullable=False)
    fecha_pago = db.Column(db.DateTime, server_default=db.func.current_timestamp())
    estado = db.Column(db.Enum('pendiente', 'confirmado', 'fallido'), default='pendiente')


# ================================
# Tabla: recetas
# ================================
class Receta(db.Model):
    __tablename__ = 'recetas'
    id_receta = db.Column(db.Integer, primary_key=True)
    id_producto = db.Column(db.Integer, db.ForeignKey('productos.id_producto'), nullable=False)
    id_ingrediente = db.Column(db.Integer, db.ForeignKey('ingredientes.id_ingrediente'), nullable=False)
    cantidad_necesaria = db.Column(db.Numeric(10,2), nullable=False)


# ================================
# Tabla: resenas
# ================================
class Resena(db.Model):
    __tablename__ = 'resenas'
    id_resena = db.Column(db.Integer, primary_key=True)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuarios.id_usuario'), nullable=False)
    producto_id = db.Column(db.Integer, db.ForeignKey('productos.id_producto'), nullable=False)
    calificacion = db.Column(db.Integer)
    comentario = db.Column(db.Text)
    fecha = db.Column(db.DateTime)
