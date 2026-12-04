# pmf-suits-1-0
Dépôt officiel pour l'ensemble des sites du PMFSUITS 1.0.
# PMF Suits 1.0 — portail des participants

Application Streamlit du Barreau PMF permettant à chaque participant de retrouver son affectation, de consulter le programme et de découvrir les cinq dossiers.

## Fichiers

- `app.py` : interface Streamlit et moteur de recherche tolérant aux variations d'écriture.
- `data.json` : base des affectations, programme et résumés des cinq cours.
- `requirements.txt` : dépendances Python.

## Lancer en local

1. Installer Python 3.10 ou plus récent.
2. Ouvrir un terminal dans ce dossier.
3. Installer les dépendances :

   ```bash
   pip install -r requirements.txt
   ```

4. Démarrer l'application :

   ```bash
   streamlit run app.py
   ```

## Déployer avec GitHub et Streamlit Community Cloud

1. Créer un dépôt GitHub (par exemple `pmf-suits-1-0`).
2. Ajouter `app.py`, `data.json` et `requirements.txt` à la racine du dépôt.
3. Ouvrir https://share.streamlit.io/ et se connecter avec GitHub.
4. Choisir **Create app**, sélectionner le dépôt, la branche et `app.py`.
5. Cliquer sur **Deploy**.

Chaque modification poussée sur la branche suivie pourra ensuite être redéployée automatiquement.

## Modifier les affectations

Les affectations sont centralisées dans `data.json`, dans la liste `participants`.
Chaque entrée contient :

- `name` : nom complet du participant tel qu'il doit être affiché ;
- `case_id` : numéro de la cour (1 à 5) ;
- `role` : fonction du participant ;
- `character` : personnage ou fonction représentée ;
- `description` : courte description ;
- `order` : ordre de passage (nombre) ou `null` si aucun ordre individuel n'est indiqué.

Les dossiers et le programme sont également dans ce fichier.

## À savoir sur la recherche

La recherche ignore les accents, la casse, l'ordre des mots et les espaces superflus. Elle tolère les petites fautes de frappe et peut retrouver un nom composé à partir de deux de ses éléments. Si plusieurs personnes sont trop proches, elle demande une confirmation pour éviter une attribution erronée.

Le site étant volontairement public, les affectations peuvent être consultées par toute personne connaissant le nom d'un participant.
