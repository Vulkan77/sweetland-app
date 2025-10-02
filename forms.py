from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, Length

# --- Formulario de Registro ---
class RegistroUsuarioForm(FlaskForm):
    nombre = StringField("Nombre", validators=[DataRequired()])
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(min=6)])  # 👈 nuevo campo
    telefono = StringField("Teléfono")
    direccion = StringField("Dirección")
    rol = SelectField("Rol", choices=[
        ("cliente", "Cliente"),
        ("empleado", "Empleado"),
        ("admin", "Admin")
    ])
    submit = SubmitField("Registrar")

# --- Formulario de Login ---
class LoginForm(FlaskForm):
    email = StringField("Email", validators=[DataRequired(), Email()])
    password = PasswordField("Contraseña", validators=[DataRequired(), Length(min=6)])
    submit = SubmitField("Iniciar sesión")

from flask_wtf import FlaskForm
from wtforms import StringField, DecimalField, IntegerField, SelectField, SubmitField
from wtforms.validators import DataRequired

# Formulario Producto
class ProductoForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired()])
    categoria = SelectField('Categoría', choices=[('tortas','Tortas'),('postres','Postres'),('detalles','Detalles')])
    precio = DecimalField('Precio', validators=[DataRequired()])
    imagen = StringField('Nombre de archivo imagen')
    submit = SubmitField('Registrar Producto')

# Formulario Ingrediente
class IngredienteForm(FlaskForm):
    nombre = StringField('Nombre', validators=[DataRequired()])
    unidad = StringField('Unidad (ej. kg, litro, pieza)')
    cantidad = DecimalField('Cantidad', validators=[DataRequired()])
    costo_unitario = DecimalField('Costo unitario', validators=[DataRequired()])
    submit = SubmitField('Registrar Ingrediente')

# Formulario Receta
class RecetaForm(FlaskForm):
    id_producto = IntegerField('ID Producto', validators=[DataRequired()])
    id_ingrediente = IntegerField('ID Ingrediente', validators=[DataRequired()])
    cantidad_necesaria = DecimalField('Cantidad necesaria', validators=[DataRequired()])
    submit = SubmitField('Registrar Receta')

    from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField
from wtforms.validators import DataRequired

class PedidoForm(FlaskForm):
    direccion = StringField("Dirección", validators=[DataRequired()])
    telefono = StringField("Teléfono", validators=[DataRequired()])
    submit = SubmitField("Finalizar Pedido")

