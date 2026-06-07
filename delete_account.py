
import mysql.connector

emailtemp= input("Entrez votre adresse e-mail : ")

try:
    conn= mysql.connector.connect(
        host="Localhost",
        user="root",
        password="admin123",
        database="mon_projet",
    )
    cursor= conn.cursor()

    #ON cherche l'ID du client à partir de son adresse e-mail
    sql= "SELECT id FROM utilisateurs WHERE email = %s"
    cursor.execute(sql,(emailtemp,))
    result=cursor.fetchone()

    #On vérifie si le client existe bel et vu avant de continuer
    if result:
        id_client=result[0]
        print(f"Client trouvé ! (ID : {id_client})")

    #On va chercher tous les comptes qui appartiennent à cet ID
        # 23. On ajoute SOLDE_COMPTE ici pour que la ligne 29 fonctionne !
        sql_comptes = "SELECT Compte, SOLDE_COMPTE FROM compte WHERE ID_CLIENT = %s"
        cursor.execute(sql_comptes,(id_client,))
        comptes_du_client= cursor.fetchall()

        #On affiche la liste des comptes trouvés
        print("\n--- Voici vos comptes actifs ---")
        for c in comptes_du_client:
            print(f"- Compte {c[0]}| Solde actuel : {c[1]}€")
            print("---------------------------------\n")

        #On demande quel compte le client veut supprimer
        choix_compte= input("Quel compte voulez-vous supprimer ? (courant/épargne) : ")
        sql_delete= "DELETE FROM compte WHERE ID_CLIENT = %s AND Compte = %s"
        cursor.execute(sql_delete,(id_client,choix_compte))
        conn.commit()

        if cursor.rowcount > 0:
            print(f"Le compte '{choix_compte}' a été supprimé avec succès !")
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


