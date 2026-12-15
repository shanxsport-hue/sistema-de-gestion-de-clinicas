from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from database import db
from models.usuario_model import Usuario
from forms.usuario_forms import UsuarioForm
from werkzeug.security import generate_password_hash

usuario_bp = Blueprint('usuario', __name__, url_prefix='/usuarios')

@usuario_bp.route('/')
@login_required
def index():
    if current_user.rol != 'admin':
        flash('No tienes permisos para ver esta página', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    usuarios = Usuario.query.all()
    return render_template('usuario/index.html', usuarios=usuarios)

@usuario_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.rol != 'admin':
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    form = UsuarioForm()
    if form.validate_on_submit():
        hashed_password = generate_password_hash(form.password.data) if form.password.data else ''
        usuario = Usuario(
            username=form.username.data,
            email=form.email.data,
            password=hashed_password,
            rol=form.rol.data,
            activo=form.activo.data
        )
        db.session.add(usuario)
        db.session.commit()
        flash('Usuario creado exitosamente', 'success')
        return redirect(url_for('usuario.index'))
    
    return render_template('usuario/create.html', form=form)

@usuario_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    if current_user.rol != 'admin':
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    usuario = Usuario.query.get_or_404(id)
    form = UsuarioForm(obj=usuario)
    
    if form.validate_on_submit():
        usuario.username = form.username.data
        usuario.email = form.email.data
        if form.password.data:
            usuario.password = generate_password_hash(form.password.data)
        usuario.rol = form.rol.data
        usuario.activo = form.activo.data
        
        db.session.commit()
        flash('Usuario actualizado exitosamente', 'success')
        return redirect(url_for('usuario.index'))
    
    return render_template('usuario/edit.html', form=form, usuario=usuario)

@usuario_bp.route('/delete/<int:id>')
@login_required
def delete(id):
    if current_user.rol != 'admin':
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    usuario = Usuario.query.get_or_404(id)
    db.session.delete(usuario)
    db.session.commit()
    flash('Usuario eliminado exitosamente', 'success')
    return redirect(url_for('usuario.index'))