"""
API endpoints for soldiers and mahzorim management.
"""

from flask import jsonify, request
from . import api_bp
from ..app import db
from ..models import Mahzor, Soldier


# Mahzorim endpoints

@api_bp.route('/mahzorim', methods=['GET'])
def get_mahzorim():
    """Get all mahzorim with their soldiers."""
    mahzorim = Mahzor.query.all()
    return jsonify([m.to_dict(include_soldiers=True) for m in mahzorim])


@api_bp.route('/mahzorim/<int:mahzor_id>', methods=['GET'])
def get_mahzor(mahzor_id):
    """Get a specific mahzor with soldiers."""
    mahzor = Mahzor.query.get_or_404(mahzor_id)
    return jsonify(mahzor.to_dict(include_soldiers=True))


@api_bp.route('/mahzorim', methods=['POST'])
def create_mahzor():
    """Create a new mahzor."""
    data = request.get_json()

    if not data or not data.get('name'):
        return jsonify({'error': 'Mahzor name is required'}), 400

    existing = Mahzor.query.filter_by(name=data['name']).first()
    if existing:
        return jsonify({'error': 'Mahzor with this name already exists'}), 400

    mahzor = Mahzor(name=data['name'])
    db.session.add(mahzor)
    db.session.commit()

    return jsonify(mahzor.to_dict()), 201


@api_bp.route('/mahzorim/<int:mahzor_id>', methods=['PUT'])
def update_mahzor(mahzor_id):
    """Update a mahzor."""
    mahzor = Mahzor.query.get_or_404(mahzor_id)
    data = request.get_json()

    if 'name' in data:
        existing = Mahzor.query.filter_by(name=data['name']).first()
        if existing and existing.id != mahzor_id:
            return jsonify({'error': 'Mahzor with this name already exists'}), 400
        mahzor.name = data['name']

    db.session.commit()
    return jsonify(mahzor.to_dict())


@api_bp.route('/mahzorim/<int:mahzor_id>', methods=['DELETE'])
def delete_mahzor(mahzor_id):
    """Delete a mahzor and all its soldiers."""
    mahzor = Mahzor.query.get_or_404(mahzor_id)

    # Delete all soldiers in this mahzor
    Soldier.query.filter_by(mahzor_id=mahzor_id).delete()

    db.session.delete(mahzor)
    db.session.commit()
    return '', 204


# Soldiers endpoints

@api_bp.route('/mahzorim/<int:mahzor_id>/soldiers', methods=['GET'])
def get_soldiers_by_mahzor(mahzor_id):
    """Get all soldiers in a mahzor."""
    mahzor = Mahzor.query.get_or_404(mahzor_id)
    return jsonify([s.to_dict() for s in mahzor.soldiers])


@api_bp.route('/mahzorim/<int:mahzor_id>/soldiers', methods=['POST'])
def add_soldier_to_mahzor(mahzor_id):
    """Add a soldier to a mahzor."""
    mahzor = Mahzor.query.get_or_404(mahzor_id)
    data = request.get_json()

    if not data or not data.get('name'):
        return jsonify({'error': 'Soldier name is required'}), 400

    soldier_type = data.get('soldier_type', 'hapash')
    if soldier_type not in ['hapash', 'mefaked', 'nahag', 'hamal']:
        return jsonify({'error': 'Invalid soldier type'}), 400

    # Check for duplicate
    existing = Soldier.query.filter_by(name=data['name'], mahzor_id=mahzor_id).first()
    if existing:
        return jsonify({'error': 'Soldier with this name already exists in this mahzor'}), 400

    soldier = Soldier(
        name=data['name'],
        mahzor_id=mahzor_id,
        soldier_type=soldier_type
    )
    db.session.add(soldier)
    db.session.commit()

    return jsonify(soldier.to_dict()), 201


@api_bp.route('/mahzorim/<int:mahzor_id>/soldiers/bulk', methods=['POST'])
def bulk_add_soldiers(mahzor_id):
    """Add multiple soldiers to a mahzor."""
    mahzor = Mahzor.query.get_or_404(mahzor_id)
    data = request.get_json()

    if not data or not isinstance(data, list):
        return jsonify({'error': 'Expected array of soldiers'}), 400

    created = []
    errors = []

    for idx, soldier_data in enumerate(data):
        if not soldier_data.get('name'):
            errors.append({'index': idx, 'error': 'Soldier name is required'})
            continue

        soldier_type = soldier_data.get('soldier_type', 'hapash')
        if soldier_type not in ['hapash', 'mefaked', 'nahag', 'hamal']:
            errors.append({'index': idx, 'error': 'Invalid soldier type'})
            continue

        existing = Soldier.query.filter_by(name=soldier_data['name'], mahzor_id=mahzor_id).first()
        if existing:
            errors.append({'index': idx, 'error': f"Soldier '{soldier_data['name']}' already exists"})
            continue

        soldier = Soldier(
            name=soldier_data['name'],
            mahzor_id=mahzor_id,
            soldier_type=soldier_type
        )
        db.session.add(soldier)
        created.append(soldier)

    if created:
        db.session.commit()

    return jsonify({
        'created': [s.to_dict() for s in created],
        'errors': errors
    }), 201 if created else 400


@api_bp.route('/soldiers', methods=['GET'])
def get_all_soldiers():
    """Get all soldiers."""
    soldiers = Soldier.query.all()
    return jsonify([s.to_dict() for s in soldiers])


@api_bp.route('/soldiers/<int:soldier_id>', methods=['GET'])
def get_soldier(soldier_id):
    """Get a specific soldier."""
    soldier = Soldier.query.get_or_404(soldier_id)
    return jsonify(soldier.to_dict())


@api_bp.route('/soldiers/<int:soldier_id>', methods=['PUT'])
def update_soldier(soldier_id):
    """Update a soldier."""
    soldier = Soldier.query.get_or_404(soldier_id)
    data = request.get_json()

    if 'name' in data:
        existing = Soldier.query.filter_by(name=data['name'], mahzor_id=soldier.mahzor_id).first()
        if existing and existing.id != soldier_id:
            return jsonify({'error': 'Soldier with this name already exists in this mahzor'}), 400
        soldier.name = data['name']

    if 'soldier_type' in data:
        if data['soldier_type'] not in ['hapash', 'mefaked', 'nahag', 'hamal']:
            return jsonify({'error': 'Invalid soldier type'}), 400
        soldier.soldier_type = data['soldier_type']

    if 'mahzor_id' in data:
        new_mahzor = Mahzor.query.get(data['mahzor_id'])
        if not new_mahzor:
            return jsonify({'error': 'Mahzor not found'}), 400
        soldier.mahzor_id = data['mahzor_id']

    db.session.commit()
    return jsonify(soldier.to_dict())


@api_bp.route('/soldiers/<int:soldier_id>', methods=['DELETE'])
def delete_soldier(soldier_id):
    """Delete a soldier."""
    soldier = Soldier.query.get_or_404(soldier_id)
    db.session.delete(soldier)
    db.session.commit()
    return '', 204
