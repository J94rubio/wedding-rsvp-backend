from flask import Blueprint, jsonify, request
from services.google_sheets import get_invitado_by_slug

invitados_bp = Blueprint('invitados', __name__)

@invitados_bp.route('/buscar', methods=['GET'])
def buscar_invitado():
    slug = request.args.get('slug', '')
    if not slug:
        return jsonify({'success': False, 'message': 'Slug requerido'}), 400
    try:
        invitado = get_invitado_by_slug(slug)
        if not invitado:
            return jsonify({'success': False, 'message': 'Invitado no encontrado'}), 404
        return jsonify({'success': True, 'invitado': invitado}), 200
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500