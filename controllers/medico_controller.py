from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from database import db
from models.medico_model import Medico
from models.usuario_model import Usuario
from models.especialidad_model import Especialidad
from models.horario_medico_model import HorarioMedico
from forms.medico_forms import MedicoForm, HorarioMedicoForm

medico_bp = Blueprint('medico', __name__, url_prefix='/medicos')

@medico_bp.route('/')
@login_required
def index():
    medicos = Medico.query.all()
    return render_template('medico/index.html', medicos=medicos)

@medico_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    form = MedicoForm()
    form.usuario_id.choices = [(u.id, u.username) for u in Usuario.query.filter_by(rol='medico', activo=True).all()]
    form.especialidad_id.choices = [(e.id, e.nombre) for e in Especialidad.query.filter_by(activa=True).all()]
    
    if form.validate_on_submit():
        medico = Medico(
            usuario_id=form.usuario_id.data,
            especialidad_id=form.especialidad_id.data,
            numero_colegiado=form.numero_colegiado.data,
            telefono=form.telefono.data,
            direccion=form.direccion.data,
            fecha_contratacion=form.fecha_contratacion.data,
            activo=form.activo.data
        )
        db.session.add(medico)
        db.session.commit()
        flash('Médico creado exitosamente', 'success')
        return redirect(url_for('medico.index'))
    
    return render_template('medico/create.html', form=form)

@medico_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit(id):
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    medico = Medico.query.get_or_404(id)
    form = MedicoForm(obj=medico)
    form.usuario_id.choices = [(u.id, u.username) for u in Usuario.query.filter_by(rol='medico', activo=True).all()]
    form.especialidad_id.choices = [(e.id, e.nombre) for e in Especialidad.query.filter_by(activa=True).all()]
    
    if form.validate_on_submit():
        medico.usuario_id = form.usuario_id.data
        medico.especialidad_id = form.especialidad_id.data
        medico.numero_colegiado = form.numero_colegiado.data
        medico.telefono = form.telefono.data
        medico.direccion = form.direccion.data
        medico.fecha_contratacion = form.fecha_contratacion.data
        medico.activo = form.activo.data
        
        db.session.commit()
        flash('Médico actualizado exitosamente', 'success')
        return redirect(url_for('medico.index'))
    
    return render_template('medico/edit.html', form=form, medico=medico)

@medico_bp.route('/horarios/<int:medico_id>', methods=['GET', 'POST'])
@login_required
def horarios(medico_id):
    medico = Medico.query.get_or_404(medico_id)
    form = HorarioMedicoForm()
    
    if form.validate_on_submit():
        horario = HorarioMedico(
            medico_id=medico_id,
            dia_semana=form.dia_semana.data,
            hora_inicio=form.hora_inicio.data,
            hora_fin=form.hora_fin.data,
            activo=form.activo.data
        )
        db.session.add(horario)
        db.session.commit()
        flash('Horario agregado exitosamente', 'success')
        return redirect(url_for('medico.horarios', medico_id=medico_id))
    
    horarios = HorarioMedico.query.filter_by(medico_id=medico_id).all()
    return render_template('medico/horarios.html', form=form, medico=medico, horarios=horarios)

@medico_bp.route('/delete/<int:id>')
@login_required
def delete(id):
    if current_user.rol != 'admin':
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    medico = Medico.query.get_or_404(id)
    db.session.delete(medico)
    db.session.commit()
    flash('Médico eliminado exitosamente', 'success')
    return redirect(url_for('medico.index'))

@medico_bp.route('/activar/<int:id>', methods=['POST', 'GET'])
@login_required
def activar(id):
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('medico.index'))

    medico = Medico.query.get_or_404(id)
    medico.activo = True
    db.session.commit()
    flash('Médico activado exitosamente', 'success')
    return redirect(url_for('medico.index'))

@medico_bp.route('/desactivar/<int:id>', methods=['POST', 'GET'])
@login_required
def desactivar(id):
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('medico.index'))

    medico = Medico.query.get_or_404(id)
    medico.activo = False
    db.session.commit()
    flash('Médico desactivado exitosamente', 'success')
    return redirect(url_for('medico.index'))

@medico_bp.route('/cancelar-citas/<int:id>', methods=['POST', 'GET'])
@login_required
def cancelar_citas(id):
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('medico.index'))

    medico = Medico.query.get_or_404(id)

    try:
        from models.cita_model import Cita
        citas_pendientes = Cita.query.filter_by(medico_id=medico.id).filter(
            Cita.estado.in_(['pendiente', 'programada', 'confirmada'])
        ).all()
        for cita in citas_pendientes:
            cita.estado = 'cancelada'
        db.session.commit()
        flash(f'Se cancelaron {len(citas_pendientes)} cita(s) del médico.', 'success')
    except Exception as exc:
        db.session.rollback()
        flash(f'No se pudieron cancelar las citas: {exc}', 'warning')

    return redirect(url_for('medico.index'))