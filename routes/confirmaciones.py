from flask import Blueprint, request, jsonify
from services.google_sheets import add_confirmation, initialize_sheet

confirmaciones_bp = Blueprint('confirmaciones', __name__)

initialize_sheet()

@confirmaciones_bp.route('/', methods=['POST'])
def crear_confirmacion():
    data = request.get_json()

    if not data or not data.get('nombre') or not data.get('telefono') or not data.get('asistencia'):
        return jsonify({'success': False, 'message': 'Nombre, teléfono y asistencia son requeridos'}), 400

    try:
        add_confirmation(data)
        return jsonify({'success': True, 'message': 'Confirmación registrada'}), 201
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500