from flask_wtf import FlaskForm
from wtforms import StringField, SubmitField, SelectField, FloatField, DateTimeField
from wtforms.validators import DataRequired

class FacturaForm(FlaskForm):
    paciente_id = SelectField('Paciente', coerce=int, validators=[DataRequired()])
    numero_factura = StringField('Número de Factura', validators=[DataRequired()])
    fecha_emision = DateTimeField('Fecha Emisión', format='%Y-%m-%d %H:%M', validators=[DataRequired()])
    subtotal = FloatField('Subtotal', validators=[DataRequired()])
    impuesto = FloatField('Impuesto', validators=[DataRequired()])
    total = FloatField('Total', validators=[DataRequired()])
    estado = SelectField('Estado', choices=[
        ('pendiente', 'Pendiente'),
        ('pagada', 'Pagada'),
        ('cancelada', 'Cancelada')
    ], validators=[DataRequired()])
    metodo_pago = SelectField('Método de Pago', choices=[
        ('efectivo', 'Efectivo'),
        ('tarjeta', 'Tarjeta'),
        ('transferencia', 'Transferencia')
    ])
    submit = SubmitField('Guardar')