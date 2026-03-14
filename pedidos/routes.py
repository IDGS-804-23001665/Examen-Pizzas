from . import pedidos
from flask import render_template, request, redirect, url_for, session, flash
from models import db, Cliente, Pizza, Pedido, DetallePedido
import forms
import datetime

PRECIO_INGREDIENTE = 10


def get_carrito():
    return session.get('carrito', [])

def set_carrito(carrito):
    session['carrito'] = carrito
    session.modified = True


@pedidos.route('/pedidos/nuevo', methods=['GET', 'POST'])
def nuevo_pedido():
    carrito      = get_carrito()
    cliente_tmp  = session.get('cliente_tmp', {})
    form_pizza   = forms.AgregarPizzaForm()
    form_cliente = forms.PedidoForm()
    form_cliente.nombre.data    = cliente_tmp.get('nombre', '')
    form_cliente.direccion.data = cliente_tmp.get('direccion', '')
    form_cliente.telefono.data  = cliente_tmp.get('telefono', '')
    if cliente_tmp.get('fecha'):
        try:
            form_cliente.fecha.data = datetime.date.fromisoformat(cliente_tmp['fecha'])
        except Exception:
            pass

    hoy = datetime.date.today()
    rows = (
        db.session.query(Cliente.nombre, Pedido.total)
        .join(Pedido, Pedido.id_cliente == Cliente.id_cliente)
        .filter(Pedido.fecha == hoy)
        .all()
    )
    ventas_hoy = [{'nombre': r.nombre, 'total': r.total} for r in rows]

    return render_template(
        'pedidos/nuevo_pedido.html',
        form_pizza=form_pizza,
        form_cliente=form_cliente,
        carrito=carrito,
        cliente_tmp=cliente_tmp,
        ventas_hoy=ventas_hoy
    )


@pedidos.route('/pedidos/agregar', methods=['POST'])
def agregar_pizza():
    form_cliente = forms.PedidoForm(request.form)

    if not form_cliente.validate():
        session['cliente_tmp'] = {
            'nombre':    request.form.get('nombre', '').strip(),
            'direccion': request.form.get('direccion', '').strip(),
            'telefono':  request.form.get('telefono', '').strip(),
            'fecha':     request.form.get('fecha', '').strip(),
        }
        session.modified = True

        carrito     = get_carrito()
        cliente_tmp = session.get('cliente_tmp', {})
        form_pizza  = forms.AgregarPizzaForm()

        hoy = datetime.date.today()
        rows = (
            db.session.query(Cliente.nombre, Pedido.total)
            .join(Pedido, Pedido.id_cliente == Cliente.id_cliente)
            .filter(Pedido.fecha == hoy)
            .all()
        )
        ventas_hoy = [{'nombre': r.nombre, 'total': r.total} for r in rows]

        return render_template(
            'pedidos/nuevo_pedido.html',
            form_pizza=form_pizza,
            form_cliente=form_cliente,
            carrito=carrito,
            cliente_tmp=cliente_tmp,
            ventas_hoy=ventas_hoy
        )

    session['cliente_tmp'] = {
        'nombre':    form_cliente.nombre.data.strip(),
        'direccion': form_cliente.direccion.data.strip(),
        'telefono':  form_cliente.telefono.data.strip(),
        'fecha':     form_cliente.fecha.data.isoformat(),
    }
    session.modified = True

    tamano       = request.form.get('tamano', '').strip()
    ingredientes = request.form.getlist('ingredientes')
    cantidad_str = request.form.get('cantidad', '').strip()

    ingredientes_str = ', '.join(ingredientes) if ingredientes else 'Sin ingredientes'

    pizza = Pizza.query.filter_by(
        tamano       = tamano,
        ingredientes = ingredientes_str
    ).first()

    if not pizza:
        flash('Combinacion de pizza no encontrada.', 'error')
        return redirect(url_for('pedidos.nuevo_pedido'))

    try:
        cantidad = int(cantidad_str)
        if cantidad < 1:
            raise ValueError
    except (ValueError, TypeError):
        flash('Ingresa una cantidad valida (minimo 1).', 'error')
        return redirect(url_for('pedidos.nuevo_pedido'))

    subtotal = float(pizza.precio) * cantidad

    item = {
        'id_pizza':     pizza.id_pizza,
        'tamano':       pizza.tamano,
        'ingredientes': pizza.ingredientes,
        'cantidad':     cantidad,
        'subtotal':     subtotal,
    }

    carrito = get_carrito()
    carrito.append(item)
    set_carrito(carrito)
    flash(f'Pizza {tamano} agregada al pedido.', 'success')
    return redirect(url_for('pedidos.nuevo_pedido'))


@pedidos.route('/pedidos/quitar/<int:index>', methods=['POST'])
def quitar_pizza(index):
    carrito = get_carrito()
    if 0 <= index < len(carrito):
        eliminado = carrito.pop(index)
        set_carrito(carrito)
        flash(f'Pizza {eliminado["tamano"]} eliminada.', 'success')
    return redirect(url_for('pedidos.nuevo_pedido'))


@pedidos.route('/pedidos/terminar', methods=['POST'])
def terminar_pedido():
    carrito     = get_carrito()
    cliente_tmp = session.get('cliente_tmp', {})

    if not carrito:
        flash('Agrega al menos una pizza antes de terminar.', 'error')
        return redirect(url_for('pedidos.nuevo_pedido'))

    nombre    = cliente_tmp.get('nombre', '').strip()
    direccion = cliente_tmp.get('direccion', '').strip()
    telefono  = cliente_tmp.get('telefono', '').strip()
    fecha_str = cliente_tmp.get('fecha', '').strip()

    if not nombre or not direccion or not telefono or not fecha_str:
        flash('Completa los datos del cliente antes de terminar.', 'error')
        return redirect(url_for('pedidos.nuevo_pedido'))

    try:
        fecha = datetime.date.fromisoformat(fecha_str)
    except ValueError:
        flash('La fecha no es valida.', 'error')
        return redirect(url_for('pedidos.nuevo_pedido'))

    cliente = Cliente(
        nombre    = nombre,
        direccion = direccion,
        telefono  = telefono,
    )
    db.session.add(cliente)
    db.session.flush()

    total = sum(item['subtotal'] for item in carrito)

    pedido = Pedido(
        id_cliente = cliente.id_cliente,
        fecha      = fecha,
        total      = total,
    )
    db.session.add(pedido)
    db.session.flush()

    for item in carrito:
        detalle = DetallePedido(
            id_pedido = pedido.id_pedido,
            id_pizza  = item['id_pizza'],
            cantidad  = item['cantidad'],
            subtotal  = item['subtotal'],
        )
        db.session.add(detalle)

    db.session.commit()

    session.pop('carrito', None)
    session.pop('cliente_tmp', None)

    flash(f'Pedido registrado! Total a pagar: ${total:.2f} — Cliente: {nombre}', 'success')
    return redirect(url_for('pedidos.nuevo_pedido'))