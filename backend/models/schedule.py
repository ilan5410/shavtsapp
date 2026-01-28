from datetime import datetime
import json
from ..app import db


class Unavailability(db.Model):
    __tablename__ = 'unavailabilities'

    id = db.Column(db.Integer, primary_key=True)
    soldier_id = db.Column(db.Integer, db.ForeignKey('soldiers.id'), nullable=False)
    day = db.Column(db.Integer, nullable=False)  # day number (1-based)
    start_hour = db.Column(db.Integer, nullable=False)  # 0-23
    end_hour = db.Column(db.Integer, nullable=False)  # 0-23 (can wrap around)

    soldier = db.relationship('Soldier', backref='unavailabilities')

    def to_dict(self):
        return {
            'id': self.id,
            'soldier_id': self.soldier_id,
            'soldier_name': self.soldier.name if self.soldier else None,
            'day': self.day,
            'start_hour': self.start_hour,
            'end_hour': self.end_hour
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            soldier_id=data.get('soldier_id'),
            day=data.get('day'),
            start_hour=data.get('start_hour'),
            end_hour=data.get('end_hour')
        )


class Schedule(db.Model):
    __tablename__ = 'schedules'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    start_date = db.Column(db.Date, nullable=True)
    nb_days = db.Column(db.Integer, nullable=False, default=2)
    data = db.Column(db.Text, nullable=True)  # JSON serialized schedule data
    status = db.Column(db.String(20), default='draft')  # draft, generated, finalized

    def to_dict(self, include_data=True):
        result = {
            'id': self.id,
            'name': self.name,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'start_date': self.start_date.isoformat() if self.start_date else None,
            'nb_days': self.nb_days,
            'status': self.status
        }
        if include_data and self.data:
            result['data'] = json.loads(self.data)
        return result

    def set_data(self, data_dict):
        self.data = json.dumps(data_dict)

    def get_data(self):
        return json.loads(self.data) if self.data else {}
