from datetime import datetime
from .ronde import Ronde


class Tournoi:
    """Modèle de tournoi enrichi selon la spécification.

    Champs : nom, lieu, dates (str), nombre_tours par défaut 4, controle_temps, description,
    liste de rondes et liste de joueurs (instances de Joueur).
    """

    def __init__(self, nom, joueurs=None, lieu=None, dates=None, nombre_tours=4, controle_temps="bullet", description=""):
        self.nom = nom
        self.lieu = lieu
        self.dates = dates
        self.nombre_tours = int(nombre_tours)
        self.controle_temps = controle_temps
        self.description = description
        # stocker les joueurs comme liste d'indices (références vers la base mémoire)
        self.joueurs = joueurs or []
        self.rondes = []
        self.date_creation = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    def ajouter_joueur(self, joueur):
        # ici "joueur" est attendu comme un index vers la base globale
        self.joueurs.append(joueur)

    def to_dict(self):
        return {
            "nom": self.nom,
            "lieu": self.lieu,
            "dates": self.dates,
            "nombre_tours": self.nombre_tours,
            "controle_temps": self.controle_temps,
            "description": self.description,
            # self.joueurs contient des indices vers la base globale des joueurs
            "joueurs": list(self.joueurs),
            "rondes": [r.to_dict() for r in self.rondes],
            "date_creation": self.date_creation,
        }
    
    def from_dict(cls, data, players_by_id=None):
        # 'joueurs' est une liste d'indices vers la base globale, on la conserve telle quelle
        t = cls(data.get("nom"), data.get("joueurs", []), data.get("lieu"), data.get("dates"), data.get("nombre_tours", 4), data.get("controle_temps", "bullet"), data.get("description", ""))
        t.date_creation = data.get("date_creation", t.date_creation)
        # reconstruire les rondes et matchs si une table players_by_id est fournie
        if players_by_id is not None:
            for rdata in data.get("rondes", []):
                from .ronde import Ronde

                r = Ronde.from_dict(rdata, players_by_id)
                t.rondes.append(r)
        return t

