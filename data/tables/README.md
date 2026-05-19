# 📁 Descriptions de tables Infor LN

Place ici tes fichiers `.md` de description de tables.

Format attendu : un fichier par table, nommé `NomDeLaTable.md`.

Exemple :

```markdown
# tdsls400 — Sales Orders

## Description
Table principale des commandes clients.

## Colonnes principales
- | tdsls400.order | int | Numéro de commande |
- | tdsls400.status | char(2) | Statut commande |
- | tdsls400.customer | char(8) | Code client |
- | tdsls400.order_date | date | Date de commande |

## Index
- PRIMARY KEY (order)
- INDEX (customer, order_date)
```

Les fichiers sont chargés automatiquement par `src/index.py`.
