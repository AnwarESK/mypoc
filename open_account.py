import mysql.connector

emailtemp = input("Entrez l'adresse e-mail du client : ")
Type_de_compte = input("Quel type de compte voulez-vous ouvrir ? (courant/épargne) : ")
Solde_initial = input("Quel est le solde initial du compte ? : ")

try:
    # 1. On ouvre la boîte de connexion (Tout ce qui est ici est protégé par le try)
    conn = mysql.connector.connect(
        host="localhost",
        user="root",         # Ton utilisateur MySQL
        password="admin123", # Ton mot de passe de connexion
        database="mon_projet"    # Le nom de ta base de données
    )
    cursor = conn.cursor()

    # 2. On cherche le client
    sql = "SELECT id FROM utilisateurs WHERE email = %s"
    cursor.execute(sql, (emailtemp,))
    result = cursor.fetchone()
    
    if result:
        print("Le client existe voici l'id : ", result[0])
        id_client = result[0]
        
        # 3. On vérifie si ce type de compte existe déjà pour ce client
        sql_verif = "SELECT * FROM compte WHERE ID_CLIENT = %s AND Compte = %s"
        cursor.execute(sql_verif, (id_client, Type_de_compte))
        compte_existe = cursor.fetchone()
        
        if compte_existe:
            print(f"Erreur : Ce client possède déjà un compte {Type_de_compte} !")
        else:
            # 4. Si ça n'existe pas, on fait l'insertion
            sql = "INSERT INTO compte (ID_CLIENT, Compte, SOLDE_COMPTE) VALUES (%s, %s, %s)"
            valeurs = (id_client, Type_de_compte, Solde_initial)
            cursor.execute(sql, valeurs)
            conn.commit()
            print("Compte créé avec succès !")
            
    else:
        print("Le client n'existe pas dans la base de données.")

# 5. La boîte "try" est finie, on met le "except" tout à gauche pour attraper les erreurs
except mysql.connector.Error as err:
    print(f"Erreur SQL : {err}")

finally:
    if 'conn' in locals() and conn.is_connected():
        cursor.close()
        conn.close()