import csv
import os

# 1. On demande les infos
nom = input("Entre ton nom : ")
prenom = input("Entre ton prénom : ")
age = input("Entre ton âge : ")

nom_fichier = "donnees_utilisateur.csv"

# 2. On vérifie si le fichier existe déjà pour savoir s'il faut mettre les titres
fichier_existe = os.path.isfile(nom_fichier)

# 3. On écrit dans le fichier
# Note : on utilise delimiter=';' pour qu'Excel sépare bien les colonnes tout seul
with open(nom_fichier, mode='a', newline='', encoding='utf-8-sig') as fichier:
    writer = csv.writer(fichier, delimiter=';')
    
    # Si le fichier est nouveau, on ajoute la ligne de titres
    if not fichier_existe:
        writer.writerow(["NOM", "PRÉNOM", "ÂGE"])
    
    # On ajoute les données de l'utilisateur
    writer.writerow([nom, prenom, age])

print(f"Terminé ! Ouvre à nouveau {nom_fichier} avec Excel, tu verras la différence.")