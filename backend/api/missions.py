"""
API endpoints for missions management.
"""

from flask import jsonify, request
from . import api_bp
from ..app import db
from ..models import Mission


@api_bp.route('/missions', methods=['GET'])
def get_missions():
    """Get all missions."""
    missions = Mission.query.all()
    return jsonify([m.to_dict() for m in missions])


@api_bp.route('/missions/<int:mission_id>', methods=['GET'])
def get_mission(mission_id):
    """Get a specific mission."""
    mission = Mission.query.get_or_404(mission_id)
    return jsonify(mission.to_dict())


@api_bp.route('/missions', methods=['POST'])
def create_mission():
    """Create a new mission."""
    data = request.get_json()

    if not data or not data.get('name'):
        return jsonify({'error': 'Mission name is required'}), 400

    # Check for duplicate name
    existing = Mission.query.filter_by(name=data['name']).first()
    if existing:
        return jsonify({'error': 'Mission with this name already exists'}), 400

    mission = Mission.from_dict(data)
    db.session.add(mission)
    db.session.commit()

    return jsonify(mission.to_dict()), 201


@api_bp.route('/missions/<int:mission_id>', methods=['PUT'])
def update_mission(mission_id):
    """Update a mission."""
    mission = Mission.query.get_or_404(mission_id)
    data = request.get_json()

    if 'name' in data:
        # Check for duplicate name
        existing = Mission.query.filter_by(name=data['name']).first()
        if existing and existing.id != mission_id:
            return jsonify({'error': 'Mission with this name already exists'}), 400
        mission.name = data['name']

    if 'duration' in data:
        mission.duration = data['duration']
    if 'night_ops' in data:
        mission.night_ops = data['night_ops']
    if 'min_rest' in data:
        mission.min_rest = data['min_rest']
    if 'nb_hapashim' in data:
        mission.nb_hapashim = data['nb_hapashim']
    if 'nb_mefakdim' in data:
        mission.nb_mefakdim = data['nb_mefakdim']
    if 'nb_nahagim' in data:
        mission.nb_nahagim = data['nb_nahagim']
    if 'nb_hamalistim' in data:
        mission.nb_hamalistim = data['nb_hamalistim']
    if 'same_mahzor' in data:
        mission.same_mahzor = data['same_mahzor']

    db.session.commit()
    return jsonify(mission.to_dict())


@api_bp.route('/missions/<int:mission_id>', methods=['DELETE'])
def delete_mission(mission_id):
    """Delete a mission."""
    mission = Mission.query.get_or_404(mission_id)
    db.session.delete(mission)
    db.session.commit()
    return '', 204


@api_bp.route('/missions/bulk', methods=['POST'])
def bulk_create_missions():
    """Create multiple missions at once."""
    data = request.get_json()

    if not data or not isinstance(data, list):
        return jsonify({'error': 'Expected array of missions'}), 400

    created = []
    errors = []

    for idx, mission_data in enumerate(data):
        if not mission_data.get('name'):
            errors.append({'index': idx, 'error': 'Mission name is required'})
            continue

        existing = Mission.query.filter_by(name=mission_data['name']).first()
        if existing:
            errors.append({'index': idx, 'error': f"Mission '{mission_data['name']}' already exists"})
            continue

        mission = Mission.from_dict(mission_data)
        db.session.add(mission)
        created.append(mission)

    if created:
        db.session.commit()

    return jsonify({
        'created': [m.to_dict() for m in created],
        'errors': errors
    }), 201 if created else 400
