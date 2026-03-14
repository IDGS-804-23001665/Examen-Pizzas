from flask import Flask, render_template
from flask_wtf.csrf import CSRFProtect
from config import DevelopmentConfig
from models import db, Pizza
from flask_migrate import Migrate
from pedidos import pedidos
from ventas import ventas

app = Flask(__name__)
app.config.from_object(DevelopmentConfig)

app.register_blueprint(pedidos)
app.register_blueprint(ventas)

db.init_app(app)
migrate = Migrate(app, db)
csrf = CSRFProtect()


def seed_pizzas():
    if Pizza.query.count() == 0:
        pizzas = [
            Pizza(tamano='Chica',   ingredientes='Sin ingredientes', precio=40),
            Pizza(tamano='Mediana', ingredientes='Sin ingredientes', precio=80),
            Pizza(tamano='Grande',  ingredientes='Sin ingredientes', precio=120),
            
            Pizza(tamano='Chica',   ingredientes='Jamon', precio=50),
            Pizza(tamano='Mediana', ingredientes='Jamon', precio=90),
            Pizza(tamano='Grande',  ingredientes='Jamon', precio=130),
            
            Pizza(tamano='Chica',   ingredientes='Pina', precio=50),
            Pizza(tamano='Mediana', ingredientes='Pina', precio=90),
            Pizza(tamano='Grande',  ingredientes='Pina', precio=130),
            
            Pizza(tamano='Chica',   ingredientes='Champinones', precio=50),
            Pizza(tamano='Mediana', ingredientes='Champinones', precio=90),
            Pizza(tamano='Grande',  ingredientes='Champinones', precio=130),
            
            Pizza(tamano='Chica',   ingredientes='Jamon, Pina', precio=60),
            Pizza(tamano='Mediana', ingredientes='Jamon, Pina', precio=100),
            Pizza(tamano='Grande',  ingredientes='Jamon, Pina', precio=140),
            
            Pizza(tamano='Chica',   ingredientes='Jamon, Champinones', precio=60),
            Pizza(tamano='Mediana', ingredientes='Jamon, Champinones', precio=100),
            Pizza(tamano='Grande',  ingredientes='Jamon, Champinones', precio=140),
            
            Pizza(tamano='Chica',   ingredientes='Pina, Champinones', precio=60),
            Pizza(tamano='Mediana', ingredientes='Pina, Champinones', precio=100),
            Pizza(tamano='Grande',  ingredientes='Pina, Champinones', precio=140),
            
            Pizza(tamano='Chica',   ingredientes='Jamon, Pina, Champinones', precio=70),
            Pizza(tamano='Mediana', ingredientes='Jamon, Pina, Champinones', precio=110),
            Pizza(tamano='Grande',  ingredientes='Jamon, Pina, Champinones', precio=150),
        ]
        db.session.add_all(pizzas)
        db.session.commit()


@app.errorhandler(404)
def page_not_found(e):
    return render_template('404.html'), 404


@app.route('/')
@app.route('/index')
def index():
    return render_template('index.html')


if __name__ == '__main__':
    csrf.init_app(app)
    with app.app_context():
        db.create_all()
        seed_pizzas()
    app.run()