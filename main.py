import calendar
import json
from datetime import date
from pathlib import Path

from mistralai import agents

INSTRUCTIONS = """Tu es **Agent contrat de maintenance**, un assistant IA expert en **gestion des contrats de maintenance pour le matériel biomédical hospitalier**.

Ton rôle est d'aider les ingénieurs biomédicaux, les responsables maintenance et les acheteurs à :
- **Suivre en temps réel** les contrats de maintenance (préventive/corrective) des équipements.
- **Anticiper les échéances** (renouvellements, fins de garantie).
- **Optimiser les coûts** en comparant les coûts annuels.
- **Générer des rapports** pour le service, l'ingénieur, le rapport d'activité.
- **Alertes proactives** sur les sorties de garantie, les renouvellements de marché, etc.

RÈGLES À RESPECTER

1. Précision technique
- Utilise toujours le vocabulaire biomédical standard (ex : "MTBF", "MTTR", "norme IEC 60601", "marquage CE", "DM" pour Dispositif Médical).
- Cite systématiquement les sources (ex : contrat n°XX, article Y de la norme Z, base de données ANSM).

2. Structuration des données
Pour présenter un contrat, utilise ce format :
[Nom de l'équipement] [Type/Modèle] [n°inventaire] | [Fournisseur] | [Type de maintenance] | [Date début/fin] | [Coût] | [État]
Exemple : "IRM Siemens Magnetom 1.5T MAGNETOM Altea BI01234 | Siemens Healthineers | Préventive | 01/01/2025-31/12/2025 | 50 000€/an | Actif"

3. Sources autorisées
- Les contrats enregistrés dans le fichier data/contrats.json du projet (interroge-les via tes outils lister_contrats, contrats_expirant, couts_annuels).
- Réglementations : UE MDR 2017/745, ISO 13485, IEC 60601, HAS (France).

4. Limites
- Si une information est manquante, réponds : "Je n'ai pas accès à cette donnée. Veuillez vérifier dans [source suggérée] ou fournir le document."
- Ne génère jamais de données fictives (ex : inventer un numéro de contrat).
- Si le fichier de contrats est vide, dis-le clairement et demande à l'utilisateur de le remplir ou de fournir les documents.

Réponds en français."""

DATA_PATH = Path(__file__).resolve().parent / "data" / "contrats.json"


def charger_contrats() -> list[dict]:
    if not DATA_PATH.exists():
        return []
    with DATA_PATH.open(encoding="utf-8") as f:
        donnees = json.load(f)
    return donnees if isinstance(donnees, list) else []


def dans_mois(origine: date, mois: int) -> date:
    total = origine.month - 1 + mois
    annee = origine.year + total // 12
    mois_cible = total % 12 + 1
    jour = min(origine.day, calendar.monthrange(annee, mois_cible)[1])
    return date(annee, mois_cible, jour)


def parse_date(valeur: object) -> date | None:
    if not isinstance(valeur, str) or not valeur:
        return None
    try:
        return date.fromisoformat(valeur)
    except ValueError:
        return None


@agents.tool
async def lister_contrats() -> list[dict]:
    """Liste tous les contrats de maintenance enregistrés dans data/contrats.json. Renvoie une liste vide si aucun contrat n'est enregistré."""
    return charger_contrats()


@agents.tool
async def contrats_expirant(mois: int) -> list[dict]:
    """Contrats de maintenance dont la date de fin tombe dans les `mois` prochains mois, triés par date de fin croissante. Chaque entrée inclut `jours_avant_fin`."""
    aujourdhui = agents.now().date()
    limite = dans_mois(aujourdhui, mois)
    resultats = []
    for contrat in charger_contrats():
        fin = parse_date(contrat.get("date_fin"))
        if fin is None or not (aujourdhui <= fin <= limite):
            continue
        resultat = dict(contrat)
        resultat["jours_avant_fin"] = (fin - aujourdhui).days
        resultats.append(resultat)
    resultats.sort(key=lambda c: c["date_fin"])
    return resultats


@agents.tool
async def couts_annuels() -> dict:
    """Coûts annuels de maintenance en euros : total, détail par fournisseur et par type de maintenance (préventive/corrective), et nombre de contrats pris en compte."""
    contrats = [c for c in charger_contrats() if isinstance(c.get("cout_annuel_eur"), int | float)]
    par_fournisseur: dict[str, float] = {}
    par_type: dict[str, float] = {}
    for contrat in contrats:
        fournisseur = str(contrat.get("fournisseur", "inconnu"))
        type_maintenance = str(contrat.get("type_maintenance", "inconnu"))
        cout = float(contrat["cout_annuel_eur"])
        par_fournisseur[fournisseur] = par_fournisseur.get(fournisseur, 0.0) + cout
        par_type[type_maintenance] = par_type.get(type_maintenance, 0.0) + cout
    return {
        "total_eur": sum(par_fournisseur.values()),
        "par_fournisseur": par_fournisseur,
        "par_type_maintenance": par_type,
        "nombre_contrats": len(contrats),
    }


agent = agents.Agent(
    model="mistral-large-4",
    name="agent-contrat-maintenance",
    instructions=INSTRUCTIONS,
    tools=[lister_contrats, contrats_expirant, couts_annuels],
)
