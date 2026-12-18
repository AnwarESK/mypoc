"""Définit le mot de passe (haché) et le rôle d'un utilisateur existant.

Utilisation : python definir_mot_de_passe.py
Le mot de passe est saisi dans le terminal (il ne s'affiche pas) et n'est
jamais enregistré en clair : on stocke seulement son hachage.
"""
import getpass
import os

import mysql.connector
from dotenv import load_dotenv
from werkzeug.security import generate_password_hash

load_dotenv()

ROLES = ("client", "conseiller", "admin")


def main():
    email = input("Email de l'utilisateur : ").strip()
    role = input("Rôle (client / conseiller / admin) : ").strip().lower()
    if role not in ROLES:
        print(f"Rôle invalide. Choisis parmi : {', '.join(ROLES)}.")
        return

    mot_de_passe = getpass.getpass("Mot de passe (8 caractères minimum) : ")
    if len(mot_de_passe) < 8:
        print("Mot de passe trop court.")
        return
    if mot_de_passe != getpass.getpass("Confirme le mot de passe : "):
        print("Les deux mots de passe sont différents.")
        return

    mot_de_passe_hash = generate_password_hash(mot_de_passe)

    conn = mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME"),
    )
    try:
        cursor = conn.cursor()
        cursor.execute(
            "UPDATE utilisateurs SET mot_de_passe_hash = %s, role = %s WHERE email = %s",
            (mot_de_passe_hash, role, email),
        )
        conn.commit()
        if cursor.rowcount > 0:
            print(f"OK : {email} peut maintenant se connecter en tant que {role}.")
        else:
            print("Aucun utilisateur trouvé avec cet email.")
    finally:
        conn.close()


if __name__ == "__main__":
    main()
