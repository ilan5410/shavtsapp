from ..app import db


class Mahzor(db.Model):
    __tablename__ = 'mahzorim'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    soldiers = db.relationship('Soldier', backref='mahzor', lazy='dynamic')

    def to_dict(self, include_soldiers=False):
        result = {
            'id': self.id,
            'name': self.name
        }
        if include_soldiers:
            result['soldiers'] = [s.to_dict() for s in self.soldiers]
        return result


class Soldier(db.Model):
    __tablename__ = 'soldiers'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    mahzor_id = db.Column(db.Integer, db.ForeignKey('mahzorim.id'), nullable=False)
    soldier_type = db.Column(db.String(20), nullable=False)  # hapash, mefaked, nahag, hamal

    __table_args__ = (
        db.UniqueConstraint('name', 'mahzor_id', name='unique_soldier_per_mahzor'),
    )

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'mahzor_id': self.mahzor_id,
            'mahzor_name': self.mahzor.name if self.mahzor else None,
            'soldier_type': self.soldier_type
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data.get('name'),
            mahzor_id=data.get('mahzor_id'),
            soldier_type=data.get('soldier_type', 'hapash')
        )
