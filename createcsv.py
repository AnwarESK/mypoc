import csv
import os
import mysql.connector

# 1. Vérification de l'âge (doit être un nombre)
while True:
    age = input("Entre ton âge : ")
    if age.isdigit(): # On vérifie que c'est bien des chiffres
        break
    else:
        print("Erreur : L'âge doit être un nombre (ex: 25).")

nom = input("Entre ton nom : ")
prenom = input("Entre ton prénom : ")

# On retire "workspace" et "mypoc" car tu es déjà dedans !
nom_fichier = "donnees_utilisateur.csv"

# 3. Écriture dans le fichier
fichier_existe = os.path.isfile(nom_fichier)

with open(nom_fichier, mode='a', newline='', encoding='utf-8-sig') as fichier:
    writer = csv.writer(fichier, delimiter=';')
    
    if not fichier_existe:
        writer.writerow(["NOM", "PRÉNOM", "ÂGE"])
    
    writer.writerow([nom, prenom, age])

print(f"Terminé ! Le fichier est bien dans : {nom_fichier}")

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",         # Ton utilisateur MySQL
        password="admin123", # Ton mot de passe de connexion
        database="mon_projet"    # Le nom de ta base de données
    )
    cursor = conn.cursor()

    # Requête pour insérer les données
    sql = "INSERT INTO utilisateurs (nom, prenom, age) VALUES (%s, %s, %s)"
    valeurs = (nom, prenom, int(age))
    
    cursor.execute(sql, valeurs)
    conn.commit() # Très important pour valider l'enregistrement !

    print("Données enregistrées avec succès dans MySQL !")

except mysql.connector.Error as err:
    print(f"Erreur SQL : {err}")

finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()