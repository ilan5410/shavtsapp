"""
API endpoints for schedule management.
"""

from datetime import datetime
from flask import jsonify, request
from . import api_bp
from ..app import db
from ..models import Mission, Mahzor, Soldier, Unavailability, Schedule
from ..services import SchedulerService


# Unavailabilities endpoints

@api_bp.route('/unavailabilities', methods=['GET'])
def get_unavailabilities():
    """Get all unavailabilities."""
    unavailabilities = Unavailability.query.all()
    return jsonify([u.to_dict() for u in unavailabilities])


@api_bp.route('/unavailabilities', methods=['POST'])
def create_unavailability():
    """Create a new unavailability."""
    data = request.get_json()

    required = ['soldier_id', 'day', 'start_hour', 'end_hour']
    for field in required:
        if field not in data:
            return jsonify({'error': f'{field} is required'}), 400

    soldier = Soldier.query.get(data['soldier_id'])
    if not soldier:
        return jsonify({'error': 'Soldier not found'}), 400

    unavailability = Unavailability.from_dict(data)
    db.session.add(unavailability)
    db.session.commit()

    return jsonify(unavailability.to_dict()), 201


@api_bp.route('/unavailabilities/<int:unavail_id>', methods=['DELETE'])
def delete_unavailability(unavail_id):
    """Delete an unavailability."""
    unavailability = Unavailability.query.get_or_404(unavail_id)
    db.session.delete(unavailability)
    db.session.commit()
    return '', 204


@api_bp.route('/unavailabilities/bulk', methods=['POST'])
def bulk_create_unavailabilities():
    """Create multiple unavailabilities."""
    data = request.get_json()

    if not data or not isinstance(data, list):
        return jsonify({'error': 'Expected array of unavailabilities'}), 400

    created = []
    errors = []

    for idx, unavail_data in enumerate(data):
        required = ['soldier_id', 'day', 'start_hour', 'end_hour']
        missing = [f for f in required if f not in unavail_data]
        if missing:
            errors.append({'index': idx, 'error': f'Missing fields: {missing}'})
            continue

        soldier = Soldier.query.get(unavail_data['soldier_id'])
        if not soldier:
            errors.append({'index': idx, 'error': 'Soldier not found'})
            continue

        unavailability = Unavailability.from_dict(unavail_data)
        db.session.add(unavailability)
        created.append(unavailability)

    if created:
        db.session.commit()

    return jsonify({
        'created': [u.to_dict() for u in created],
        'errors': errors
    }), 201 if created else 400


@api_bp.route('/unavailabilities/clear', methods=['DELETE'])
def clear_unavailabilities():
    """Clear all unavailabilities."""
    Unavailability.query.delete()
    db.session.commit()
    return '', 204


# Schedule endpoints

@api_bp.route('/schedules', methods=['GET'])
def get_schedules():
    """Get all schedules."""
    schedules = Schedule.query.order_by(Schedule.created_at.desc()).all()
    return jsonify([s.to_dict(include_data=False) for s in schedules])


@api_bp.route('/schedules/<int:schedule_id>', methods=['GET'])
def get_schedule(schedule_id):
    """Get a specific schedule with full data."""
    schedule = Schedule.query.get_or_404(schedule_id)
    return jsonify(schedule.to_dict(include_data=True))


@api_bp.route('/schedules', methods=['POST'])
def create_schedule():
    """Create a new empty schedule."""
    data = request.get_json() or {}

    schedule = Schedule(
        name=data.get('name', f'Schedule {datetime.now().strftime("%Y-%m-%d %H:%M")}'),
        nb_days=data.get('nb_days', 2),
        status='draft'
    )

    if 'start_date' in data:
        schedule.start_date = datetime.fromisoformat(data['start_date']).date()

    db.session.add(schedule)
    db.session.commit()

    return jsonify(schedule.to_dict()), 201


@api_bp.route('/schedules/<int:schedule_id>', methods=['PUT'])
def update_schedule(schedule_id):
    """Update a schedule."""
    schedule = Schedule.query.get_or_404(schedule_id)
    data = request.get_json()

    if 'name' in data:
        schedule.name = data['name']
    if 'nb_days' in data:
        schedule.nb_days = data['nb_days']
    if 'start_date' in data:
        schedule.start_date = datetime.fromisoformat(data['start_date']).date() if data['start_date'] else None
    if 'status' in data:
        schedule.status = data['status']
    if 'data' in data:
        schedule.set_data(data['data'])

    db.session.commit()
    return jsonify(schedule.to_dict())


@api_bp.route('/schedules/<int:schedule_id>', methods=['DELETE'])
def delete_schedule(schedule_id):
    """Delete a schedule."""
    schedule = Schedule.query.get_or_404(schedule_id)
    db.session.delete(schedule)
    db.session.commit()
    return '', 204


@api_bp.route('/schedule/generate', methods=['POST'])
def generate_schedule():
    """Generate a new schedule using the auto-complete algorithm."""
    data = request.get_json() or {}

    nb_days = data.get('nb_days', 2)
    pre_assigned = data.get('pre_assigned', {})
    schedule_name = data.get('name', f'Schedule {datetime.now().strftime("%Y-%m-%d %H:%M")}')

    # Get all missions
    missions = Mission.query.all()
    if not missions:
        return jsonify({'error': 'No missions defined'}), 400

    # Get all mahzorim with soldiers
    mahzorim = Mahzor.query.all()
    if not mahzorim:
        return jsonify({'error': 'No mahzorim defined'}), 400

    mahzorim_with_soldiers = []
    for mahzor in mahzorim:
        soldiers = list(mahzor.soldiers)
        if soldiers:
            mahzorim_with_soldiers.append((mahzor, soldiers))

    if not mahzorim_with_soldiers:
        return jsonify({'error': 'No soldiers defined'}), 400

    # Get unavailabilities
    unavailabilities = Unavailability.query.all()

    # Generate schedule
    scheduler = SchedulerService()
    try:
        result = scheduler.generate_schedule(
            missions=missions,
            mahzorim_with_soldiers=mahzorim_with_soldiers,
            unavailabilities=unavailabilities,
            nb_days=nb_days,
            pre_assigned=pre_assigned
        )
    except Exception as e:
        return jsonify({'error': f'Schedule generation failed: {str(e)}'}), 500

    # Save schedule
    schedule = Schedule(
        name=schedule_name,
        nb_days=nb_days,
        status='generated'
    )
    schedule.set_data({
        'assignments': result['assignments'],
        'stats': result['stats'],
        'violations': result['violations']
    })

    db.session.add(schedule)
    db.session.commit()

    return jsonify({
        'schedule': schedule.to_dict(),
        'stats': result['stats'],
        'violations': result['violations']
    }), 201


@api_bp.route('/schedule/<int:schedule_id>/timetable', methods=['GET'])
def get_schedule_timetable(schedule_id):
    """Get schedule formatted as a timetable."""
    schedule = Schedule.query.get_or_404(schedule_id)
    missions = Mission.query.all()

    scheduler = SchedulerService()
    timetable = scheduler.parse_schedule_for_timetable(
        schedule_data=schedule.get_data(),
        missions=missions,
        nb_days=schedule.nb_days
    )

    return jsonify(timetable)


# Statistics endpoint

@api_bp.route('/stats', methods=['GET'])
def get_stats():
    """Get overall statistics."""
    missions_count = Mission.query.count()
    mahzorim_count = Mahzor.query.count()
    soldiers_count = Soldier.query.count()
    schedules_count = Schedule.query.count()

    # Soldier breakdown by type
    soldiers_by_type = db.session.query(
        Soldier.soldier_type,
        db.func.count(Soldier.id)
    ).group_by(Soldier.soldier_type).all()

    # Soldiers per mahzor
    soldiers_by_mahzor = db.session.query(
        Mahzor.name,
        db.func.count(Soldier.id)
    ).join(Soldier).group_by(Mahzor.id).all()

    return jsonify({
        'missions': missions_count,
        'mahzorim': mahzorim_count,
        'soldiers': soldiers_count,
        'schedules': schedules_count,
        'soldiers_by_type': dict(soldiers_by_type),
        'soldiers_by_mahzor': dict(soldiers_by_mahzor)
    })
