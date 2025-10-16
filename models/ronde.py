from datetime import datetime


class Ronde:
    """Représente une round d'un tournoi.

    Contient une liste d'objets Match, un nom, date/heure début et fin.
    """

    def __init__(self, nom):
        self.nom = nom
        self.debut = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
        self.fin = None
        self.matchs = []

    def clore(self):
        if self.fin is None:
            self.fin = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    def to_dict(self):
        return {"nom": self.nom, "debut": self.debut, "fin": self.fin, "matchs": [m.to_dict() for m in self.matchs]}

    def from_dict(cls, data, players_by_id):
        r = cls(data.get("nom", ""))
        r.debut = data.get("debut", r.debut)
        r.fin = data.get("fin", r.fin)
        from .match import Match
        for mdata in data.get("matchs", []):
            m = Match.from_dict(mdata, players_by_id)
            r.matchs.append(m)
        return r

    def __repr__(self):
        return f"{self.nom} ({len(self.matchs)} matchs)"
