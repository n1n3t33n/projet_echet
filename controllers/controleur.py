"""Contrôleur principal de l'application tournoi MVC."""

import json
import os
import random
try:
    from tinydb import TinyDB
    HAS_TINYDB = True
except Exception:
    TinyDB = None
    HAS_TINYDB = False
from models.match import Match
from models.ronde import Ronde
from models.tournoi import Tournoi
from models.joueur import Joueur
from views.vue_console import Vue


class Controleur:
    DATA_PATH = os.path.join("data", "tournoi.json")

    def __init__(self, tournoi=None):
        self.vue = Vue()
        # base de données mémoire des joueurs (référencée par index)
        self.players = []
        self.tournoi = tournoi or Tournoi("Tournoi local")

    def run(self):
        """Boucle principale interactive."""
        while True:
            choix = self.vue.menu_principal()
            if choix == "1":
                self.creer_tournoi()
            elif choix == "2":
                self.ajouter_joueur_interactif()
            elif choix == "2.5":
                self.editer_classement()
            elif choix == "3":
                self.generer_paires_round()
            elif choix == "4":
                self.saisir_resultats()
            elif choix == "5":
                self.rapports()
            elif choix == "6":
                self.sauvegarde()
            elif choix == "7":
                self.charger()
            elif choix == "8":
                self.generer_rapport_flake8()
            elif choix == "0":
                self.vue.afficher_message("Au revoir !")
                break
            else:
                self.vue.afficher_message("Option invalide")

    # Actions
    def creer_tournoi(self):
        data = self.vue.saisir_infos_tournoi()
        # nouveau tournoi démarre sans joueurs (on utilisera des indices vers self.players)
        self.tournoi = Tournoi(data["nom"], [], data.get("lieu"), data.get("dates"), data.get("nombre_tours", 4), data.get("controle_temps", "bullet"), data.get("description", ""))
        self.vue.afficher_message(f"Tournoi '{self.tournoi.nom}' créé.")

    def ajouter_joueur_interactif(self):
        info = self.vue.saisir_joueur()
        j = Joueur(info["prenom"], info["nom"], info.get("date_naissance"), info.get("sexe"), info.get("classement", 0))
        # ajouter dans la base globale et référencer par index dans le tournoi courant
        self.players.append(j)
        idx = len(self.players) - 1
        # si le tournoi n'a pas encore de liste d'indices, l'initialiser
        if not hasattr(self.tournoi, "joueurs") or self.tournoi.joueurs is None:
            self.tournoi.joueurs = []
        self.tournoi.joueurs.append(idx)
        self.vue.afficher_message(f"Joueur {j.nom_complet} ajouté (index {idx}).")

    def editer_classement(self):
        # modifier le classement d'un joueur
        self.vue.afficher_message("Liste des joueurs:")
        for i, p in enumerate(self.players):
            self.vue.afficher_message(f"{i+1}. {p.nom_complet} | Rtg: {p.classement}")
        idx = input("Numéro du joueur à modifier (ou Enter pour annuler): ").strip()
        if not idx:
            return
        try:
            idx = int(idx) - 1
            p = self.players[idx]
        except Exception:
            self.vue.afficher_message("Sélection invalide")
            return
        new = input(f"Nouveau classement pour {p.nom_complet} (actuel {p.classement}): ").strip()
        try:
            p.classement = int(new)
            # resort
            # ne pas réordonner self.players; les tournois utilisent des indices. On affiche mis à jour.
            self.vue.afficher_message("Classement mis à jour.")
        except Exception:
            self.vue.afficher_message("Valeur invalide")

    def generer_paires_round(self):
        num = len(self.tournoi.rondes) + 1
        # ne pas dépasser le nombre de tours configuré
        if len(self.tournoi.rondes) >= getattr(self.tournoi, "nombre_tours", 4):
            self.vue.afficher_message("Nombre maximum de rondes atteint pour ce tournoi.")
            return
        # ne pas générer une nouvelle ronde si la précédente n'est pas close
        if self.tournoi.rondes and self.tournoi.rondes[-1].fin is None:
            self.vue.afficher_message("Veuillez d'abord clore la ronde en cours avant d'en générer une nouvelle.")
            return
        num = len(self.tournoi.rondes) + 1
        ronde = Ronde(f"Round {num}")
        # récupérer instances de joueurs à partir des indices stockés dans le tournoi
        joueurs = [self.players[i] for i in getattr(self.tournoi, "joueurs", [])]
        if num == 1:
            # diviser en deux moitiés selon la méthode suisse (moitié haute + moitié basse)
            mid = (len(joueurs) + 1) // 2
            haut = joueurs[:mid]
            bas = joueurs[mid:]
            # appairer le i-ème de la moitié haute avec le i-ème de la moitié basse
            for i in range(len(bas)):
                j1 = haut[i]
                j2 = bas[i]
                m = Match(j1, j2)
                ronde.matchs.append(m)
            # si impair, attribuer un bye : choisir le joueur le plus bas dans la moitié haute
            if len(joueurs) % 2 == 1:
                # préférer un joueur n'ayant pas déjà eu un bye
                def had_bye(p):
                    for r in self.tournoi.rondes:
                        for mm in r.matchs:
                            # mm peut être Match instance; consider its structure
                            if mm.j2 is None and mm.j1 is not None and mm.j1.id == p.id:
                                return True
                    return False

                bye_candidate = None
                for p in reversed(haut):
                    if not had_bye(p):
                        bye_candidate = p
                        break
                if bye_candidate is None:
                    bye_candidate = haut[-1]
                m = Match(bye_candidate, None)
                m.set_resultats(1, 0)
                ronde.matchs.append(m)
        else:
            # trier par points desc puis classement
            joueurs.sort(key=lambda j: (-j.points, -j.classement))
            # pairing by index ordering: 1-2,3-4 etc with simple swap avoidance of rematch
            # appairer 1-2, 3-4, ... si deux joueurs se sont déjà rencontrés, essayer swap avec le suivant
            i = 0
            while i < len(joueurs) - 1:
                p1 = joueurs[i]
                p2 = joueurs[i + 1]
                if p2.id in p1.rencontres:
                    # essayer trouver un échange possible
                    swap_done = False
                    for j in range(i + 2, len(joueurs)):
                        candidate = joueurs[j]
                        if candidate.id not in p1.rencontres and candidate.id not in p2.rencontres:
                            # swap positions i+1 and j
                            joueurs[i + 1], joueurs[j] = joueurs[j], joueurs[i + 1]
                            p2 = joueurs[i + 1]
                            swap_done = True
                            break
                    # si aucun swap trouvé, on laisse la paire même si rematch
                m = Match(p1, p2)
                ronde.matchs.append(m)
                i += 2

        self.tournoi.rondes.append(ronde)
        self.vue.afficher_ronde(ronde)

    def saisir_resultats(self):
        if not self.tournoi.rondes:
            self.vue.afficher_message("Aucune ronde à saisir.")
            return
        ronde = self.tournoi.rondes[-1]
        for m in ronde.matchs:
            if m.j2 is None:
                continue
            s1, s2 = self.vue.saisir_resultat_match(m.j1, m.j2)
            m.set_resultats(s1, s2)
        ronde.clore()
        self.vue.afficher_message("Résultats enregistrés pour la ronde.")

    def sauvegarde(self):
        os.makedirs("data", exist_ok=True)
        if HAS_TINYDB:
            # Utiliser TinyDB avec deux tables : players et tournaments
            dbfile = os.path.join("data", "db.json")
            db = TinyDB(dbfile)
            players_table = db.table("players")
            tournaments_table = db.table("tournaments")
            # sérialiser les joueurs en conservant l'ordre
            # sérialiser la base globale de joueurs
            serialized_players = [p.to_dict() for p in self.players]
            players_table.truncate()
            if serialized_players:
                players_table.insert_multiple(serialized_players)
            # sérialiser le tournoi (un seul enregistrement pour l'instant)
            tournaments_table.truncate()
            # sérialiser le tournoi (qui contient indices vers self.players)
            tournaments_table.insert(self.tournoi.to_dict())
            db.close()
        else:
            # Fallback simple JSON dump si TinyDB non installé
            with open(self.DATA_PATH, "w", encoding="utf-8") as f:
                json.dump(self.tournoi.to_dict(), f, indent=2, ensure_ascii=False)
        self.vue.afficher_sauvegarde()

    def charger(self):
        # Charger selon la disponibilité de TinyDB
        dbfile = os.path.join("data", "db.json")
        if HAS_TINYDB and os.path.exists(dbfile):
            db = TinyDB(dbfile)
            players_table = db.table("players")
            tournaments_table = db.table("tournaments")
            serialized_players = players_table.all()
            # reconstruire d'abord la liste des joueurs et un mapping id -> instance
            joueurs = [Joueur.from_dict(p) for p in serialized_players]
            players_by_id = {p.id: p for p in joueurs}
            tour_data = None
            tours = tournaments_table.all()
            if tours:
                tour_data = tours[0]
            if tour_data is None:
                # pas de données de tournoi, on crée un tournoi simple contenant les joueurs
                self.tournoi = Tournoi("Tournoi local", joueurs)
            else:
                # passer une factory qui renvoie les instances déjà créées
                factory = lambda serialized: players_by_id.get(serialized.get("id"))
                self.tournoi = Tournoi.from_dict(tour_data, factory)
                # s'assurer que la liste de joueurs du tournoi correspond à l'ordre fourni par players_table
                self.tournoi.joueurs = joueurs
            db.close()
            self.vue.afficher_message("Sauvegarde TinyDB chargée.")
        else:
            # fallback JSON file
            if not os.path.exists(self.DATA_PATH):
                self.vue.afficher_message("Aucune sauvegarde trouvée (ni TinyDB ni JSON).")
                return
            with open(self.DATA_PATH, "r", encoding="utf-8") as f:
                data = json.load(f)
            joueurs = [Joueur.from_dict(j) for j in data.get("joueurs", [])]
            # reconstruire la base globale et mettre à jour indices dans le tournoi
            self.players = joueurs
            players_by_id = {p.id: p for p in joueurs}
            factory = lambda serialized: players_by_id.get(serialized.get("id"))
            self.tournoi = Tournoi.from_dict(data, factory)
            # la méthode from_dict pour Tournoi attend que 'joueurs' soit des indices ;
            # actuellement on stocke des instances dans tournament.joueurs, on convertit en indices
            if isinstance(self.tournoi.joueurs, list) and self.tournoi.joueurs and isinstance(self.tournoi.joueurs[0], dict):
                # convert serialized joueurs to indices
                self.tournoi.joueurs = [next((i for i, p in enumerate(self.players) if p.id == j.get('id')), None) for j in data.get('joueurs', [])]
            self.vue.afficher_message("Sauvegarde JSON chargée.")

    def rapports(self):
        choix = self.vue.menu_rapports()
        if choix == "1":
            self.vue.liste_joueurs(self.players, key=lambda j: j.nom_complet)
        elif choix == "2":
            self.vue.liste_joueurs(sorted(self.players, key=lambda j: -j.classement))
        elif choix == "3":
            self.vue.afficher_tournois([self.tournoi])
        elif choix == "4":
            self.vue.afficher_rondes(self.tournoi.rondes)
        elif choix == "5":
            matchs = []
            for r in self.tournoi.rondes:
                matchs.extend(r.matchs)
            self.vue.afficher_matchs(matchs)
        else:
            self.vue.afficher_message("Rapport inconnu")

    def generer_rapport_flake8(self):
        self.vue.afficher_message("Pour générer le rapport flake8-html, installez flake8 et flake8-html puis exécutez le script flake8_report.py")

