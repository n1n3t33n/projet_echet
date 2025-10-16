from datetime import datetime


class Match:
    """Représente un match entre deux joueurs.

    Stockage sous la forme demandée : tuple de deux listes [joueur, score].
    Les joueurs sont des références aux instances de Joueur.
    """

    def __init__(self, j1, j2):
        self.j1 = j1
        self.j2 = j2
        self.score1 = None
        self.score2 = None
        self.date = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")

    def set_resultats(self, s1, s2):
        # s1 et s2 sont des floats (1, 0.5, 0)
        s1 = float(s1)
        s2 = float(s2)
        # si des scores étaient déjà présents, retirer leur contribution
        if self.score1 is not None and self.j1 is not None:
            self.j1.points -= self.score1
        if self.score2 is not None and self.j2 is not None:
            self.j2.points -= self.score2
        # appliquer nouveaux scores
        self.score1 = s1
        self.score2 = s2
        if self.j1 is not None:
            self.j1.points += self.score1
        if self.j2 is not None:
            self.j2.points += self.score2
        # enregistrer la rencontre si pas encore
        if self.j2 is not None and self.j2.id not in self.j1.rencontres:
            self.j1.rencontres.append(self.j2.id)
        if self.j1 is not None and self.j2 is not None:
            if self.j1.id not in self.j2.rencontres:
                self.j2.rencontres.append(self.j1.id)

    def to_struct(self):
        # représentation en mémoire : tuple de deux listes [joueur_instance, score]
        return ([self.j1, self.score1], [self.j2, self.score2])

    def to_dict(self):
        # sérialisation pour stockage : liste de deux listes [player_id, score]
        return [[self.j1.id if self.j1 is not None else None, self.score1], [self.j2.id if self.j2 is not None else None, self.score2]]

    
    def from_dict(cls, data, players_by_id):
        """Accepte le format [[j1_id, score1], [j2_id, score2]] ou un dict legacy."""
        # support legacy dict
        if isinstance(data, dict):
            j1 = players_by_id.get(data.get("j1_id")) if data.get("j1_id") else None
            j2 = players_by_id.get(data.get("j2_id")) if data.get("j2_id") else None
            m = cls(j1, j2)
            s1 = data.get("score1")
            s2 = data.get("score2")
            if s1 is not None and s2 is not None:
                m.set_resultats(s1, s2)
            m.date = data.get("date", m.date)
            return m

        if isinstance(data, list) and len(data) == 2:
            j1_id, s1 = data[0]
            j2_id, s2 = data[1]
            j1 = players_by_id.get(j1_id) if j1_id else None
            j2 = players_by_id.get(j2_id) if j2_id else None
            m = cls(j1, j2)
            if s1 is not None and s2 is not None:
                m.set_resultats(s1, s2)
            return m

        # fallback: create an empty match
        return cls(None, None)

    def __repr__(self):
        name2 = self.j2.nom_complet if self.j2 else "(bye)"
        return f"{self.j1.nom_complet} vs {name2} : {self.score1}-{self.score2}"
