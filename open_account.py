import mysql.connector

emailtemp= input("Entrez l'adresse e-mail du client : ")

Type_de_compte = input("Quel type de compte voulez-vous ouvrir ? (courant/épargne) : ")
Solde_initial = input("Quel est le solde initial du compte ? : ")

try:
    conn = mysql.connector.connect(
        host="localhost",
        user="root",         # Ton utilisateur MySQL
        password="admin123", # Ton mot de passe de connexion
        database="mon_projet"    # Le nom de ta base de données
    )
    cursor = conn.cursor()

    sql= "SELECT id FROM utilisateurs WHERE email = %s"

    cursor.execute(sql, (emailtemp,))
    result = cursor.fetchone()
    if result:
        print("Le client existe voici l'id : ", result[0])
    else:
        print("Le client n'existe pas dans la base de données.")

    if result:
        sql = "INSERT INTO compte (ID_CLIENT , Compte, SOLDE_COMPTE) VALUES (%s,%s, %s)"
        valeurs = (result[0] ,Type_de_compte, Solde_initial)
        cursor.execute(sql, valeurs)
        conn.commit() # Très important pour valider l'enregistrement !
        print("Compte créé avec succès dans MySQL !")

except mysql.connector.Error as err:
    print(f"Erreur SQL : {err}")

