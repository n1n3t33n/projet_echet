import uuid
from datetime import datetime


class Joueur:
    """Modèle représentant un joueur.

    Attributs essentiels : nom de famille, prénom, date de naissance (YYYY-MM-DD),
    sexe, classement (entier positif), points (float) et liste d'identifiants des
    rencontres déjà jouées.
    """

    def __init__(self, prenom, nom, date_naissance=None, sexe=None, classement=0):
        self.id = str(uuid.uuid4())
        self.prenom = prenom
        self.nom = nom
        # stocker la date comme string ISO si fournie
        self.date_naissance = date_naissance
        self.sexe = sexe
        self.classement = int(classement)
        self.points = 0.0
        self.rencontres = []

    def nom_complet(self):
        return f"{self.prenom} {self.nom}"

    def to_dict(self):
        return {
            "id": self.id,
            "prenom": self.prenom,
            "nom": self.nom,
            "date_naissance": self.date_naissance,
            "sexe": self.sexe,
            "classement": self.classement,
            "points": self.points,
            "rencontres": list(self.rencontres),
        }

    def from_dict(cls, data):
        j = cls(data.get("prenom", ""), data.get("nom", ""), data.get("date_naissance"),
                data.get("sexe"), data.get("classement", 0))
        j.id = data.get("id", j.id)
        j.points = data.get("points", 0.0)
        j.rencontres = data.get("rencontres", [])
        return j

    def __repr__(self):
        return f"{self.nom_complet} ({self.points} pts, Rtg: {self.classement})"
