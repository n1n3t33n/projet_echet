from datetime import datetime

class Partie:
    #Modèle représentant une partie entre deux joueurs.
    def __init__(self, j1, j2):
        self.j1, self.j2 = j1, j2
        self.date = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    def jouer(self):
        #Donne 1 pt au gagnant (simulation)
        self.j1.points += 1

    def to_dict(self):
        return {"j1": self.j1.nom, "j2": self.j2.nom, "date": self.date}
