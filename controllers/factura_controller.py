from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from database import db
from models.factura_model import Factura
from models.paciente_model import Paciente
from datetime import datetime

factura_bp = Blueprint('factura', __name__, url_prefix='/facturas')

@factura_bp.route('/')
@login_required
def index():
    facturas = Factura.query.all()
    return render_template('factura/index.html', facturas=facturas)

@factura_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    pacientes = Paciente.query.filter_by(activo=True).all()
    
    if request.method == 'POST':
        try:
            paciente_id = request.form.get('paciente_id')
            numero_factura = request.form.get('numero_factura')
            fecha_emision_str = request.form.get('fecha_emision')
            subtotal = request.form.get('subtotal')
            impuesto = request.form.get('impuesto')
            total = request.form.get('total')
            estado = request.form.get('estado')
            metodo_pago = request.form.get('metodo_pago')
            
            # Validaciones
            if not paciente_id or not numero_factura or not fecha_emision_str or not subtotal or not impuesto or not total or not estado:
                flash('Todos los campos marcados con * son obligatorios', 'danger')
                return render_template('factura/create.html', pacientes=pacientes)
            
            # Verificar si el número de factura ya existe
            if Factura.query.filter_by(numero_factura=numero_factura).first():
                flash('El número de factura ya existe', 'danger')
                return render_template('factura/create.html', pacientes=pacientes)
            
            # Convertir fecha
            fecha_emision = datetime.fromisoformat(fecha_emision_str)
            
            # Crear la factura
            factura = Factura(
                paciente_id=int(paciente_id),
                numero_factura=numero_factura,
                fecha_emision=fecha_emision,
                subtotal=float(subtotal),
                impuesto=float(impuesto),
                total=float(total),
                estado=estado,
                metodo_pago=metodo_pago if metodo_pago else None
            )
            
            db.session.add(factura)
            db.session.commit()
            flash('Factura creada exitosamente', 'success')
            return redirect(url_for('factura.index'))
            
        except Exception as e:
            db.session.rollback()
            flash(f'Error al crear la factura: {str(e)}', 'danger')
            return render_template('factura/create.html', pacientes=pacientes)
    
    return render_template('factura/create.html', pacientes=pacientes)

@factura_bp.route('/detalle/<int:id>')
@login_required
def detalle(id):
    factura = Factura.query.get_or_404(id)
    return render_template('factura/detalle.html', factura=factura)

@factura_bp.route('/delete/<int:id>')
@login_required
def delete(id):
    if current_user.rol not in ['admin', 'recepcion']:
        flash('No tienes permisos para esta acción', 'danger')
        return redirect(url_for('admin.dashboard'))
    
    factura = Factura.query.get_or_404(id)
    db.session.delete(factura)
    db.session.commit()
    flash('Factura eliminada exitosamente', 'success')
    return redirect(url_for('factura.index'))