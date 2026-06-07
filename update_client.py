import mysql.connector

emailtemp = input("Entrez l'adresse e-mail du client : ")

try:
    # 1. Connexion à la base de données
    conn = mysql.connector.connect(
        host="localhost",
        user="root",         
        password="admin123", 
        database="mon_projet"    
    )
    cursor = conn.cursor()

    # 2. On cherche l'ID du client avec son e-mail
    sql = "SELECT id FROM utilisateurs WHERE email = %s"
    cursor.execute(sql, (emailtemp,))
    result = cursor.fetchone()

    # 🚨 SÉCURITÉ : On vérifie si le client existe bel et vu avant de continuer
    if result:
        id_client = result[0]
        print(f"Client trouvé ! (ID : {id_client})")

        # 3. On va chercher TOUS les comptes qui appartiennent à cet ID
        sql_comptes = "SELECT Compte, SOLDE_COMPTE FROM compte WHERE ID_CLIENT = %s"
        cursor.execute(sql_comptes, (id_client,))
        comptes_du_client = cursor.fetchall() 

        # 4. On affiche la liste des comptes trouvés
        print("\n--- Voici vos comptes actifs ---")
        for c in comptes_du_client:
            print(f"- Compte {c[0]} | Solde actuel : {c[1]}€")
        print("---------------------------------\n")

        # 5. On demande les modifications
        choix_compte = input("Quel compte voulez-vous modifier ? (courant/épargne) : ")
        nouveau_solde = input("Entrez le nouveau solde : ")

# 6. La requête UPDATE
        sql_update = "UPDATE compte SET SOLDE_COMPTE = %s WHERE ID_CLIENT = %s AND Compte = %s"
        valeurs = (nouveau_solde, id_client, choix_compte)

        cursor.execute(sql_update, valeurs)
        conn.commit()

        # 🔍 SÉCURITÉ : On vérifie si MySQL a vraiment trouvé et modifié une ligne
        if cursor.rowcount > 0:
            print(f"Le solde du compte '{choix_compte}' a été mis à jour avec succès !")
        else:
            print(f"Erreur : Le client n'a pas de compte '{choix_compte}' actif.")

    else:
        print("Erreur : Aucun client trouvé avec cette adresse e-mail.")

except mysql.connector.Error as err:
    print(f"Erreur SQL : {err}")

finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()