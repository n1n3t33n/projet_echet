#Script d'aide pour générer un rapport flake8-html
import subprocess

if __name__ == "__main__":
    print("Génération du rapport flake8-html...")
    cmd = ["python", "-m", "flake8", "--format=html", "--htmldir=flake8_rapport", "--max-line-length=119"]
    subprocess.run(cmd)
    print("Terminé. Rapport dans flake8_rapport/")
