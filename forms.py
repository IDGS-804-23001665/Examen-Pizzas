from wtforms import Form, StringField, IntegerField, SelectField, SelectMultipleField, DateField, widgets, validators

TAMANOS = [
    ('Chica',   'Chica  — $40'),
    ('Mediana', 'Mediana — $80'),
    ('Grande',  'Grande  — $120'),
]

INGREDIENTES = [
    ('Jamon',       'Jamón  +$10'),
    ('Pina',        'Piña   +$10'),
    ('Champinones', 'Champiñones +$10'),
]

class PedidoForm(Form):
    nombre    = StringField('Nombre completo', [
        validators.DataRequired(message='El nombre es requerido'),
        validators.Length(min=3, max=100)
    ])
    direccion = StringField('Dirección', [
        validators.DataRequired(message='La dirección es requerida')
    ])
    telefono  = StringField('Teléfono', [
        validators.DataRequired(message='El teléfono es requerido')
    ])
    fecha     = DateField('Fecha del pedido', [
        validators.DataRequired(message='La fecha es requerida')
    ], format='%Y-%m-%d')

class AgregarPizzaForm(Form):
    tamano       = SelectField('Tamaño', choices=TAMANOS)
    ingredientes = SelectMultipleField('Ingredientes', choices=INGREDIENTES,
                                       option_widget=widgets.CheckboxInput(),
                                       widget=widgets.ListWidget(prefix_label=False))
    cantidad     = IntegerField('Num. de pizzas', [
        validators.DataRequired(message='Indica la cantidad'),
        validators.NumberRange(min=1, max=99)
    ])

class ConsultaForm(Form):
    tipo  = SelectField('Tipo de consulta', choices=[
        ('dia', 'Por día de la semana'),
        ('mes', 'Por mes'),
    ])
    valor = StringField('Día o mes', [
        validators.DataRequired(message='Ingresa el día o mes'),
        validators.Length(max=20)
    ])