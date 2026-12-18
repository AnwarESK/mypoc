from flask import Flask, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv
load_dotenv()
import mysql.connector
import os
import csv
import re

app = Flask(__name__)
CORS(app)  # autorise Angular (localhost:4200) à appeler cette API

# Fonction rapide pour éviter de réécrire la connexion à chaque fois
def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

@app.route('/')
def home():
    return "Bienvenue sur l'API de mon application bancaire !"


#NOTRE PREMIÈRE ROUTE API : LE "READ" du CRUD
@app.route('/comptes', methods=['GET'])
def get_comptes():
    # 1. On récupère l'email qui est caché dans l'URL (?email=...)
    email_client = request.args.get('email')   
    
    # Sécurité : Si l'utilisateur a oublié de mettre l'email dans l'URL
    if not email_client:
        return jsonify({"erreur": "Le paramètre 'email' est obligatoire dans l'URL."}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 2. On cherche l'ID du client (comme dans tes scripts !)
        sql_client = "SELECT id FROM utilisateurs WHERE email = %s"
        cursor.execute(sql_client, (email_client,))
        result = cursor.fetchone()

        if result:
            id_client = result[0]

            # 3. On va chercher ses comptes actifs
            sql_comptes = "SELECT Compte, SOLDE_COMPTE FROM compte WHERE ID_CLIENT = %s"
            cursor.execute(sql_comptes, (id_client,))
            comptes_du_client = cursor.fetchall()

            # 4. On structure les données proprement en dictionnaire Python pour le JSON
            liste_comptes = []
            for c in comptes_du_client:
                liste_comptes.append({
                    "type_compte": c[0],
                    "solde": float(c[1]) # On convertit en float pour que le JSON l'accepte
                })

            # On répond proprement avec les infos du client
            return jsonify({
                "statut": "success",
                "client_id": id_client,
                "email": email_client,
                "comptes": liste_comptes
            }), 200

        else:
            return jsonify({"erreur": "Aucun client trouvé avec cet e-mail."}), 404

    except mysql.connector.Error as err:
        return jsonify({"erreur": f"Erreur base de données : {err}"}), 500

    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

#ROUTE API : LE "CREATE" DU CRUD (Créer un nouveau compte bancaire)
@app.route('/comptes', methods=['POST'])
def create_compte():
    # 1. On récupère les données JSON envoyées dans le corps de la requête
    donnees = request.get_json()
    
    # Sécurité : On vérifie si le JSON n'est pas vide
    if not donnees:
        return jsonify({"erreur": "Données JSON manquantes"}), 400
        
    email_client = donnees.get('email')
    type_de_compte = donnees.get('type_compte') # 'courant' ou 'épargne'
    solde_initial = donnees.get('solde', 0)     # 0 par défaut si non précisé

    # Sécurité : On vérifie que les champs obligatoires sont là
    if not email_client or not type_de_compte:
        return jsonify({"erreur": "Champs 'email' et 'type_compte' obligatoires."}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 2. On cherche si le client existe (exactement comme dans tes scripts !)
        sql_client = "SELECT id FROM utilisateurs WHERE email = %s"
        cursor.execute(sql_client, (email_client,))
        result = cursor.fetchone()

        if not result:
            return jsonify({"erreur": "Le client n'existe pas dans la base de données."}), 404
            
        id_client = result[0]

        # 3. On vérifie si ce type de compte existe déjà pour ce client
        sql_verif = "SELECT * FROM compte WHERE ID_CLIENT = %s AND Compte = %s"
        cursor.execute(sql_verif, (id_client, type_de_compte))
        compte_existe = cursor.fetchone()
        
        if compte_existe:
            return jsonify({"erreur": f"Ce client possède déjà un compte {type_de_compte} !"}), 400

        # 4. Si tout est OK, on fait l'insertion
        sql_insert = "INSERT INTO compte (ID_CLIENT, Compte, SOLDE_COMPTE) VALUES (%s, %s, %s)"
        cursor.execute(sql_insert, (id_client, type_de_compte, solde_initial))
        conn.commit()

        return jsonify({
            "statut": "success",
            "message": f"Compte {type_de_compte} créé avec succès !",
            "client_id": id_client
        }), 201  # 201 = Code HTTP pour 'Créé avec succès'

    except mysql.connector.Error as err:
        return jsonify({"erreur": f"Erreur base de données : {err}"}), 500

    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

#ROUTE API : CRÉER UN NOUVEAU CLIENT (CSV + MYSQL)
@app.route('/clients', methods=['POST'])
def create_client():
    donnees = request.get_json()
    
    if not donnees:
        return jsonify({"erreur": "Données JSON manquantes"}), 400
        
    nom = donnees.get('nom')
    prenom = donnees.get('prenom')
    age = donnees.get('age')
    email = donnees.get('email')
    date_naissance = donnees.get('date_naissance') # Format attendu : DD/MM/YYYY

    # 1. Vérifications de sécurité (Validation des données)
    if not all([nom, prenom, age, email, date_naissance]):
        return jsonify({"erreur": "Tous les champs sont obligatoires (nom, prenom, age, email, date_naissance)."}), 400

    # Validation du format de la date avec ton Regex
    regex_date = re.compile(r'^[0-9]{2}/[0-9]{2}/[0-9]{4}$')
    if not re.match(regex_date, str(date_naissance)):
        return jsonify({"erreur": "Le format de la date doit être DD/MM/YYYY (ex: 15/08/1995)."}), 400

    # Validation de l'âge
    if not str(age).isdigit():
        return jsonify({"erreur": "L'âge doit être un nombre valide."}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 2. Sécurité : On vérifie si l'email existe déjà dans MySQL pour éviter les doublons
        sql_verif = "SELECT id FROM utilisateurs WHERE email = %s"
        cursor.execute(sql_verif, (email,))
        if cursor.fetchone():
            return jsonify({"erreur": "Un client avec cette adresse e-mail existe déjà."}), 400

        # 3. Écriture dans le fichier CSV (Ta logique de sauvegarde locale !)
        nom_fichier = "donnees_utilisateur.csv"
        fichier_existe = os.path.isfile(nom_fichier)

        with open(nom_fichier, mode='a', newline='', encoding='utf-8-sig') as fichier:
            writer = csv.writer(fichier, delimiter=';')
            if not fichier_existe:
                writer.writerow(["NOM", "PRÉNOM", "ÂGE", "EMAIL", "DATE DE NAISSANCE"])
            writer.writerow([nom, prenom, age, email, date_naissance])

        # 4. Enregistrement dans MySQL
        sql_insert = "INSERT INTO utilisateurs (nom, prenom, age, email, date_naissance) VALUES (%s, %s, %s, %s, %s)"
        valeurs = (nom, prenom, int(age), email, date_naissance)
        cursor.execute(sql_insert, valeurs)
        conn.commit()

        return jsonify({
            "statut": "success",
            "message": f"Client {prenom} {nom} enregistré avec succès dans le CSV et MySQL !"
        }), 201

    except mysql.connector.Error as err:
        return jsonify({"erreur": f"Erreur base de données : {err}"}), 500

    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# ROUTE API : LE "UPDATE" DU CRUD (Modifier le solde d'un compte)
@app.route('/comptes', methods=['PUT'])
def update_solde():
    # 1. On récupère les données JSON envoyées
    donnees = request.get_json()
    
    if not donnees:
        return jsonify({"erreur": "Données JSON manquantes"}), 400
        
    email_client = donnees.get('email')
    choix_compte = donnees.get('type_compte') # 'courant' ou 'épargne'
    nouveau_solde = donnees.get('nouveau_solde')

    # Sécurité : On vérifie que tous les champs sont présents
    if not email_client or not choix_compte or nouveau_solde is None:
        return jsonify({"erreur": "Champs 'email', 'type_compte' et 'nouveau_solde' obligatoires."}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 2. On cherche l'ID du client avec son e-mail (Comme ton code !)
        sql_client = "SELECT id FROM utilisateurs WHERE email = %s"
        cursor.execute(sql_client, (email_client,))
        result = cursor.fetchone()

        if not result:
            return jsonify({"erreur": "Aucun client trouvé avec cette adresse e-mail."}), 404
            
        id_client = result[0]

        # 3. La requête UPDATE (Exactement la tienne !)
        sql_update = "UPDATE compte SET SOLDE_COMPTE = %s WHERE ID_CLIENT = %s AND Compte = %s"
        valeurs = (float(nouveau_solde), id_client, choix_compte)

        cursor.execute(sql_update, valeurs)
        conn.commit()

        # 4. On vérifie si MySQL a vraiment modifié une ligne
        if cursor.rowcount > 0:
            return jsonify({
                "statut": "success",
                "message": f"Le solde du compte '{choix_compte}' a été mis à jour à {nouveau_solde}€ avec succès !"
            }), 200
        else:
            return jsonify({"erreur": f"Le client n'a pas de compte '{choix_compte}' actif à modifier."}), 400

    except mysql.connector.Error as err:
        return jsonify({"erreur": f"Erreur base de données : {err}"}), 500

    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()

# ROUTE API : LE "DELETE" DU CRUD (Supprimer un compte bancaire)
@app.route('/comptes', methods=['DELETE'])
def delete_compte():
    # 1. On récupère les données JSON envoyées
    donnees = request.get_json()
    
    if not donnees:
        return jsonify({"erreur": "Données JSON manquantes"}), 400
        
    email_client = donnees.get('email')
    choix_compte = donnees.get('type_compte') # 'courant' ou 'épargne'

    # Sécurité : On vérifie que les champs nécessaires sont présents
    if not email_client or not choix_compte:
        return jsonify({"erreur": "Champs 'email' et 'type_compte' obligatoires."}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # 2. On cherche l'ID du client à partir de son adresse e-mail
        sql_client = "SELECT id FROM utilisateurs WHERE email = %s"
        cursor.execute(sql_client, (email_client,))
        result = cursor.fetchone()

        if not result:
            return jsonify({"erreur": "Aucun client trouvé avec cette adresse e-mail."}), 404
            
        id_client = result[0]

        # 3. La requête DELETE (Exactement la tienne !)
        sql_delete = "DELETE FROM compte WHERE ID_CLIENT = %s AND Compte = %s"
        cursor.execute(sql_delete, (id_client, choix_compte))
        conn.commit()

        # 4. On vérifie si MySQL a bien trouvé et supprimé la ligne
        if cursor.rowcount > 0:
            return jsonify({
                "statut": "success",
                "message": f"Le compte '{choix_compte}' a été supprimé avec succès !"
            }), 200
        else:
            return jsonify({"erreur": f"Le client n'a pas de compte '{choix_compte}' actif à supprimer."}), 400

    except mysql.connector.Error as err:
        return jsonify({"erreur": f"Erreur base de données : {err}"}), 500

    finally:
        if 'conn' in locals() and conn.is_connected():
            cursor.close()
            conn.close()
            
# On lance le serveur
if __name__ == '__main__':
    app.run(debug=True, port=5000)