from flask import Flask, request, redirect, url_for
from database import db
from flask_login import LoginManager
from sqlalchemy.exc import OperationalError, ProgrammingError
import os

app = Flask(__name__)

# Configuración de la base de datos
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///saludplus.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "clave-secreta-muy-segura-aqui")

# Inicializar la base de datos
db.init_app(app)

# Configurar Flask-Login
login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'auth.login'
login_manager.login_message = 'Por favor inicia sesión para acceder a esta página.'
login_manager.login_message_category = 'info'

# Configurar el loader de usuario
from models.usuario_model import Usuario

@login_manager.user_loader
def load_user(user_id):
    return Usuario.query.get(int(user_id))

# Importar y registrar blueprints después de inicializar la db y login_manager
from controllers.auth_controller import auth_bp
from controllers.admin_controller import admin_bp
from controllers.usuario_controller import usuario_bp
from controllers.medico_controller import medico_bp
from controllers.paciente_controller import paciente_bp
from controllers.especialidad_controller import especialidad_bp
from controllers.cita_controller import cita_bp
from controllers.consulta_controller import consulta_bp
from controllers.receta_controller import receta_bp
from controllers.servicio_controller import servicio_bp
from controllers.factura_controller import factura_bp
from controllers.configuracion_controller import configuracion_bp

# Registrar blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(admin_bp)
app.register_blueprint(usuario_bp)
app.register_blueprint(medico_bp)
app.register_blueprint(paciente_bp)
app.register_blueprint(especialidad_bp)
app.register_blueprint(cita_bp)
app.register_blueprint(consulta_bp)
app.register_blueprint(receta_bp)
app.register_blueprint(servicio_bp)
app.register_blueprint(factura_bp)
app.register_blueprint(configuracion_bp)

@app.context_processor
def inject_active_path():
    def is_active(path):
        return 'active' if request.path == path else ''
    return dict(is_active=is_active)

@app.route("/health")
def health():
    return "OK", 200

@app.route("/")
def home():
    return redirect(url_for('auth.login'))

# Crear usuario admin por defecto si no existe
def create_admin_user():
    from models.usuario_model import Usuario
    from werkzeug.security import generate_password_hash

    admin_user = Usuario.query.filter_by(username='admin').first()
    if not admin_user:
        admin_user = Usuario(
            username='admin',
            email='admin@clinica.com',
            password=generate_password_hash('admin123'),
            rol='admin'
        )
        db.session.add(admin_user)
        db.session.commit()
        print("✅ Usuario admin creado: admin / admin123")

def init_db():
    with app.app_context():
        db.create_all()
        try:
            create_admin_user()
        except (OperationalError, ProgrammingError) as exc:
            db.session.rollback()
            print(f"⚠️ No se pudo inicializar el usuario admin automáticamente: {exc}")

init_db()

if __name__ == "__main__":
    app.run(debug=True)