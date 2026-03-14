from . import ventas
from flask import render_template, request
from models import db, Pedido, Cliente, DetallePedido, Pizza
from sqlalchemy import func
import forms

DIAS_ES = {
    'lunes':     'Monday',
    'martes':    'Tuesday',
    'miercoles': 'Wednesday',
    'miércoles': 'Wednesday',
    'jueves':    'Thursday',
    'viernes':   'Friday',
    'sabado':    'Saturday',
    'sábado':    'Saturday',
    'domingo':   'Sunday',
}

MESES_ES = {
    'enero':      'January',
    'febrero':    'February',
    'marzo':      'March',
    'abril':      'April',
    'mayo':       'May',
    'junio':      'June',
    'julio':      'July',
    'agosto':     'August',
    'septiembre': 'September',
    'octubre':    'October',
    'noviembre':  'November',
    'diciembre':  'December',
}


@ventas.route('/ventas', methods=['GET', 'POST'])
def index():
    form            = forms.ConsultaForm(request.form)
    resultados      = []
    total_acumulado = None
    titulo          = ''
    error           = None

    if request.method == 'POST' and form.validate():
        tipo  = form.tipo.data
        valor = form.valor.data.strip().lower()

        if tipo == 'dia':
            dia_en = DIAS_ES.get(valor)
            if not dia_en:
                error = f'Rrror: "{valor}". Usa: lunes, martes, miercoles...'
            else:
                titulo = f'Ventas del dia: {valor.capitalize()}'
                rows = (
                    db.session.query(Cliente.nombre, Pedido.fecha, Pedido.total, Pedido.id_pedido)
                    .join(Pedido, Pedido.id_cliente == Cliente.id_cliente)
                    .filter(func.dayname(Pedido.fecha) == dia_en)
                    .order_by(Pedido.fecha.desc())
                    .all()
                )
                resultados = [
                    {'nombre': r.nombre, 'fecha': r.fecha,
                     'total': r.total, 'id_pedido': r.id_pedido}
                    for r in rows
                ]
                total_acumulado = sum(r['total'] for r in resultados)

        elif tipo == 'mes':
            mes_en = MESES_ES.get(valor)
            if not mes_en:
                error = f'Mes no valido: "{valor}". Usa: enero, febrero...'
            else:
                titulo = f'Ventas del mes: {valor.capitalize()}'
                rows = (
                    db.session.query(Cliente.nombre, Pedido.fecha, Pedido.total, Pedido.id_pedido)
                    .join(Pedido, Pedido.id_cliente == Cliente.id_cliente)
                    .filter(func.monthname(Pedido.fecha) == mes_en)
                    .order_by(Pedido.fecha.desc())
                    .all()
                )
                resultados = [
                    {'nombre': r.nombre, 'fecha': r.fecha,
                     'total': r.total, 'id_pedido': r.id_pedido}
                    for r in rows
                ]
                total_acumulado = sum(r['total'] for r in resultados)

    return render_template(
        'ventas/index.html',
        form=form,
        resultados=resultados,
        total_acumulado=total_acumulado,
        titulo=titulo,
        error=error,
    )


@ventas.route('/ventas/detalle/<int:id_pedido>')
def detalle(id_pedido):
    pedido   = Pedido.query.get_or_404(id_pedido)
    detalles = (
        db.session.query(DetallePedido, Pizza)
        .join(Pizza, DetallePedido.id_pizza == Pizza.id_pizza)
        .filter(DetallePedido.id_pedido == id_pedido)
        .all()
    )
    return render_template('ventas/detalle.html', pedido=pedido, detalles=detalles)