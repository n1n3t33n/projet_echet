class Vue:
    """Vue console affichant les informations à l'utilisateur et gérant la saisie."""

    def menu_principal(self):
        print("\n=== Menu principal ===")
        print("1. Créer un tournoi")
        print("2. Ajouter un joueur")
        print("2.5 Modifier le classement d'un joueur")
        print("3. Générer paires pour la ronde suivante")
        print("4. Saisir résultats de la ronde")
        print("5. Rapports")
        print("6. Sauvegarder")
        print("7. Charger sauvegarde")
        print("8. Générer rapport flake8 (instructions)")
        print("0. Quitter")
        return input("Choix: ").strip()

    def afficher_message(self, msg):
        print(msg)

    def saisir_infos_tournoi(self):
        nom = input("Nom du tournoi: ").strip()
        lieu = input("Lieu (optionnel): ").strip() or None
        dates = input("Dates (optionnel): ").strip() or None
        nombre_tours = input("Nombre de tours [4]: ").strip() or 4
        controle = input("Contrôle du temps (bullet/blitz/rapide) [bullet]: ").strip() or "bullet"
        desc = input("Description (optionnel): ").strip() or ""
        return {"nom": nom, "lieu": lieu, "dates": dates, "nombre_tours": int(nombre_tours), "controle_temps": controle, "description": desc}

    def saisir_joueur(self):
        prenom = input("Prénom: ").strip()
        nom = input("Nom de famille: ").strip()
        date_naissance = input("Date de naissance (YYYY-MM-DD) (optionnel): ").strip() or None
        sexe = input("Sexe (M/F/Autre) (optionnel): ").strip() or None
        classement = input("Classement (entier) [0]: ").strip() or 0
        return {"prenom": prenom, "nom": nom, "date_naissance": date_naissance, "sexe": sexe, "classement": int(classement)}

    def afficher_ronde(self, ronde):
        print(f"\n=== {ronde.nom} ===")
        for m in ronde.matchs:
            if m.j2 is None:
                print(f"{m.j1.nom_complet} (bye)")
            else:
                print(f"{m.j1.nom_complet} vs {m.j2.nom_complet}")

    def saisir_resultat_match(self, j1, j2):
        print(f"Saisir résultat pour {j1.nom_complet} vs {j2.nom_complet}")
        while True:
            r = input("Entrer '1-0', '0-1' ou '0.5-0.5': ").strip()
            if r in ("1-0", "0-1", "0.5-0.5"):
                if r == "1-0":
                    return 1.0, 0.0
                if r == "0-1":
                    return 0.0, 1.0
                return 0.5, 0.5
            print("Format invalide")

    def afficher_sauvegarde(self):
        print("\n✅ Données sauvegardées dans data/tournoi.json")

    def menu_rapports(self):
        print("\n=== Rapports ===")
        print("1. Tous les joueurs (alphabétique)")
        print("2. Tous les joueurs (par classement)")
        print("3. Liste des tournois")
        print("4. Liste des rondes du tournoi")
        print("5. Liste des matchs du tournoi")
        return input("Choix rapport: ").strip()

    def liste_joueurs(self, joueurs, key=None):
        if key:
            joueurs = sorted(joueurs, key=key)
        print("\nJoueurs:")
        for j in joueurs:
            print(f"- {j.nom_complet} | Rtg: {j.classement} | Points: {j.points}")

    def afficher_tournois(self, tournois):
        print("\nTournois:")
        for t in tournois:
            print(f"- {t.nom} ({t.date_creation})")

    def afficher_rondes(self, rondes):
        print("\nRondes:")
        for r in rondes:
            print(f"- {r.nom} | {r.debut} -> {r.fin}")

    def afficher_matchs(self, matchs):
        print("\nMatchs:")
        for m in matchs:
            print(repr(m))

