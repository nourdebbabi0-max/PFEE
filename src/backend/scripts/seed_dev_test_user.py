"""
Crée (ou met à jour) un compte de test pour le développement local.

Sécurité : refusé sauf si SEED_DEV_USER=1 (évite l'exécution accidentelle en prod).

Usage (PowerShell, depuis ce dossier parent de app/) :
  cd src\\backend
  $env:SEED_DEV_USER="1"
  python scripts\\seed_dev_test_user.py

Identifiants par défaut (affichés aussi en fin de script) :
  Email : dev.pfe@example.com (domaine accepté par EmailStr / Pydantic)
  Mot de passe : DevPfeTest@2026!
"""

from __future__ import annotations

import os
import sys

if os.environ.get("SEED_DEV_USER") != "1":
    print("Refusé : définissez SEED_DEV_USER=1 pour lancer ce script (dev uniquement).")
    sys.exit(1)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if ROOT not in sys.path:
    sys.path.insert(0, ROOT)

from pathlib import Path

from dotenv import load_dotenv

load_dotenv(Path(ROOT) / ".env", override=True)

from sqlalchemy.orm import Session

from app.core.database import SessionLocal
from app.core.security import hash_password
from app.models.departement import Departement
from app.models.user import User

EMAIL = "dev.pfe@example.com"
PASSWORD = "DevPfeTest@2026!"
DEPARTEMENT_NOM = "Commercial"
NOM_COMPLET = "Compte test PFE / ML"


def _get_db() -> Session:
    return SessionLocal()


def main() -> None:
    db = _get_db()
    try:
        dep = db.query(Departement).filter(Departement.nom_departement == DEPARTEMENT_NOM).first()
        if not dep:
            dep = Departement(nom_departement=DEPARTEMENT_NOM)
            db.add(dep)
            db.flush()
            print(f"Département créé : {DEPARTEMENT_NOM}")

        user = db.query(User).filter(User.email == EMAIL).first()
        h = hash_password(PASSWORD)
        if user:
            user.mot_de_passe_hash = h
            user.mot_de_passe_temporaire_hash = None
            user.est_actif = True
            user.est_supprime = False
            user.compte_active = True
            user.premiere_connexion = False
            user.departement_id = dep.id
            user.nom_complet = NOM_COMPLET
            print(f"Utilisateur existant mis à jour : {EMAIL}")
        else:
            user = User(
                email=EMAIL,
                nom_complet=NOM_COMPLET,
                mot_de_passe_hash=h,
                mot_de_passe_temporaire_hash=None,
                est_actif=True,
                est_supprime=False,
                premiere_connexion=False,
                compte_active=True,
                departement_id=dep.id,
            )
            db.add(user)
            print(f"Utilisateur créé : {EMAIL}")

        db.commit()
    finally:
        db.close()

    print()
    print("=== Connexion application (dev) ===")
    print(f"  Email             : {EMAIL}")
    print(f"  Mot de passe      : {PASSWORD}")
    print(f"  Département       : {DEPARTEMENT_NOM} (accès menu ML / Commercial)")
    print()


if __name__ == "__main__":
    main()
