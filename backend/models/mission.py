from ..app import db


class Mission(db.Model):
    __tablename__ = 'missions'

    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    duration = db.Column(db.Integer, nullable=False)  # hours: 2, 3, 4, 6, 8, 12
    night_ops = db.Column(db.Boolean, default=True)  # whether mission runs at night
    min_rest = db.Column(db.Integer, default=4)  # minimum rest hours after mission
    nb_hapashim = db.Column(db.Integer, default=0)  # regular soldiers needed
    nb_mefakdim = db.Column(db.Integer, default=0)  # commanders needed
    nb_nahagim = db.Column(db.Integer, default=0)  # drivers needed
    nb_hamalistim = db.Column(db.Integer, default=0)  # radio operators needed
    same_mahzor = db.Column(db.Boolean, default=True)  # must be same unit

    def to_dict(self):
        return {
            'id': self.id,
            'name': self.name,
            'duration': self.duration,
            'night_ops': self.night_ops,
            'min_rest': self.min_rest,
            'nb_hapashim': self.nb_hapashim,
            'nb_mefakdim': self.nb_mefakdim,
            'nb_nahagim': self.nb_nahagim,
            'nb_hamalistim': self.nb_hamalistim,
            'same_mahzor': self.same_mahzor
        }

    @classmethod
    def from_dict(cls, data):
        return cls(
            name=data.get('name'),
            duration=data.get('duration', 4),
            night_ops=data.get('night_ops', True),
            min_rest=data.get('min_rest', 4),
            nb_hapashim=data.get('nb_hapashim', 0),
            nb_mefakdim=data.get('nb_mefakdim', 0),
            nb_nahagim=data.get('nb_nahagim', 0),
            nb_hamalistim=data.get('nb_hamalistim', 0),
            same_mahzor=data.get('same_mahzor', True)
        )
