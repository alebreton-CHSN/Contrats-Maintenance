# Contrats-Maintenance

Agent permanent de suivi des contrats de maintenance pour le matériel biomédical hospitalier (Mistral Agents SDK).

## Fonctions

- Suivi des contrats de maintenance préventive/corrective des équipements biomédicaux.
- Anticipation des échéances : fins de contrat, renouvellements de marché, sorties de garantie.
- Optimisation des coûts : comparaison des coûts annuels par fournisseur et par type de maintenance.
- Génération de rapports d'activité pour le service biomédical.

## Sources de données

Les contrats sont lus dans [`data/contrats.json`](data/contrats.json). Le fichier est livré vide : aucune donnée fictive n'est générée. Remplissez-le avec vos contrats réels (PDF/Excel internes) au format suivant :

```json
{
  "numero_contrat": "C-2025-001",
  "equipement": "IRM Siemens Magnetom 1.5T MAGNETOM Altea",
  "n_inventaire": "BI01234",
  "service": "Imagerie",
  "fournisseur": "Siemens Healthineers",
  "type_maintenance": "preventive",
  "date_debut": "2025-01-01",
  "date_fin": "2025-12-31",
  "cout_annuel_eur": 50000,
  "etat": "actif"
}
```

Champs : `numero_contrat`, `equipement`, `n_inventaire`, `service`, `fournisseur`, `type_maintenance` (`preventive` | `corrective` | `mixte`), `date_debut`, `date_fin` (ISO `YYYY-MM-DD`), `cout_annuel_eur` (nombre), `etat` (`actif` | `inactif`).

## Outils exposés à l'agent

| Outil | Description |
| --- | --- |
| `lister_contrats` | Liste tous les contrats enregistrés |
| `contrats_expirant(mois)` | Contrats finissant dans les N prochains mois, triés par date de fin, avec `jours_avant_fin` |
| `couts_annuels` | Totaux par fournisseur et par type de maintenance |

## Prompt permanent

Le rôle système est aussi enregistré comme prompt versionné dans le Prompt Registry Studio : `agent_contrat_maintenance` (source de vérité, réutilisable hors SDK).

## Développement

```bash
uv sync
uv run agents info
uv run --env-file .env python main.py
```

`.env` doit contenir `MISTRAL_API_KEY` (hors git).

## Déploiement

Le déploiement Mistral-managé construit le `Dockerfile` depuis le commit poussé :

```bash
uv run agents deploy
```
