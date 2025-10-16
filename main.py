from controllers.controleur import Controleur


def main():
	#Point d'entrée de l'application : lance le menu du contrôleur.
	app = Controleur()
	app.run()


if __name__ == "__main__":
	main()
