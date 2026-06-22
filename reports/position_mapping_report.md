# Position Mapping Report

## Sources analysées

- `DATA_PIPELINE/NETTOYAGE/data/dataset_v2_injury.csv`: aucune colonne position fiable.
- `DATA_PIPELINE/NETTOYAGE/data/merged_dataset_clean.csv`: aucune colonne position.
- `DATA_PIPELINE/SCRAPPING/data/raw/transfermarkt/injury_history.csv`: colonne `Position`, source utilisée.
- `DATA_PIPELINE/SCRAPPING/data/raw/sofascore/**/*.csv`: fichiers match/stats sans colonne position exploitable.

## Stratégie de mapping

1. Conserver `Position` existante si elle est déjà connue dans le dataset d'entrée.
2. Fallback Transfermarkt `injury_history.csv` via nom joueur normalisé.
3. Exclure les noms homonymes avec plusieurs postes Transfermarkt contradictoires.
4. Fallback `Unknown` si aucune source fiable n'est disponible.

## Couverture

- Joueurs totaux: `2,282`
- Joueurs avec position avant mapping: `0`
- Joueurs avec position après mapping: `2,046`
- Joueurs encore Unknown: `236`
- Taux de couverture après mapping: `89.66%`

## Distribution des sources

| Position_Source          |   players |
|:-------------------------|----------:|
| injury_history           |      2046 |
| unknown                  |       231 |
| ambiguous_injury_history |         5 |

## Distribution des postes

| Position   |   players |
|:-----------|----------:|
| CB         |       392 |
| CF         |       321 |
| CM         |       317 |
| DM         |       178 |
| LW         |       166 |
| RB         |       163 |
| AM         |       156 |
| RW         |       153 |
| LB         |       135 |
| RM         |        23 |
| LM         |        15 |
| SS         |        14 |
| GK         |         9 |
| Attack     |         2 |
| Defender   |         2 |

## Exemples de mappings

| Nom                   | Team              | League         | Position   | Position_Source   | Position_Ambiguous   |
|:----------------------|:------------------|:---------------|:-----------|:------------------|:---------------------|
| Aaron Bibout          | KRC Genk          | ProLeague      | CF         | injury_history    | False                |
| Aarón Martín          | Genoa             | SerieA         | LB         | injury_history    | False                |
| Abdallah Sima         | Rc Lens           | Ligue 1        | LW         | injury_history    | False                |
| Abdel Abqar           | Getafe            | LaLiga         | CB         | injury_history    | False                |
| Abdelkader Bedrane    | Damac FC          | SaudiProLeague | CB         | injury_history    | False                |
| Abdelkahar Kadri      | KAA Gent          | ProLeague      | AM         | injury_history    | False                |
| Abdelmounaim Boutouil | Al-Hazem          | SaudiProLeague | CB         | injury_history    | False                |
| Abdessamad Ezzalzouli | Real Betis        | LaLiga         | LW         | injury_history    | False                |
| Abdoul Ouattara       | Rc Strasbourg     | Ligue 1        | RB         | injury_history    | False                |
| Abdoulaye Doucouré    | Neom SC           | SaudiProLeague | AM         | injury_history    | False                |
| Abdoulaye Faye        | Lorient           | Ligue 1        | CB         | injury_history    | False                |
| Abdoulaye Sissako     | Sint-Truidense VV | ProLeague      | DM         | injury_history    | False                |
| Abdoulaye Touré       | Le Havre          | Ligue 1        | DM         | injury_history    | False                |
| Abdukodir Khusanov    | Manchester City   | Premier        | CB         | injury_history    | False                |
| Abdulay Juma Bah      | Nice              | Ligue 1        | CB         | injury_history    | False                |
| Abdulaziz Al-Aliwa    | Al-Kholood        | SaudiProLeague | LW         | injury_history    | False                |
| Abdulaziz Al-Dwehe    | Al-Hazem          | SaudiProLeague | AM         | injury_history    | False                |
| Abdulaziz Noor        | Neom SC           | SaudiProLeague | RW         | injury_history    | False                |
| Abdulelah Al-Amri     | Al-Nassr          | SaudiProLeague | CB         | injury_history    | False                |
| Abdulkarim Darisi     | Al-Hilal          | SaudiProLeague | LW         | injury_history    | False                |
| Abdullah Al-Anazi     | Al-Fateh          | SaudiProLeague | LW         | injury_history    | False                |
| Abdullah Al-Hafith    | Al-Khaleej        | SaudiProLeague | CB         | injury_history    | False                |
| Abdullah Al-Hamdan    | Al-Nassr          | SaudiProLeague | CF         | injury_history    | False                |
| Abdullah Al-Hawsawi   | Al-Najma SC       | SaudiProLeague | CF         | injury_history    | False                |
| Abdullah Al-Khaibari  | Al-Nassr          | SaudiProLeague | DM         | injury_history    | False                |

## Exemples encore Unknown

| Nom                    | Team             | League         | Position   | Position_Source          | Position_Ambiguous   |
|:-----------------------|:-----------------|:---------------|:-----------|:-------------------------|:---------------------|
| Abdul Fatawu Issahaku  | Leicester City   | Championship   | Unknown    | unknown                  | False                |
| Abdulaziz Al Fawaz     | Al-Fateh         | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulaziz Al Hatila    | Al-Okhdood       | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulaziz Al-Swealem   | Al-Fateh         | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulelah Al Khaibari  | Al-Riyadh        | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulelah Alshamary    | Al-Najma SC      | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulmalik Al Oyayari  | Neom SC          | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulrahman Al-Dosari  | Al-Kholood       | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdulrahman Alobud     | Al-Ittihad       | SaudiProLeague | Unknown    | unknown                  | False                |
| Abdurahman Al-Dakheel  | Al-Hazem         | SaudiProLeague | Unknown    | unknown                  | False                |
| Ahmad Asiri            | Al-Khaleej       | SaudiProLeague | Unknown    | unknown                  | False                |
| Ahmadou Bamba Dieng    | Lorient          | Ligue 1        | Unknown    | unknown                  | False                |
| Ahmed Al Siyahi        | Al-Riyadh        | SaudiProLeague | Unknown    | unknown                  | False                |
| Ahmed Bamasud          | Al-Fayha         | SaudiProLeague | Unknown    | unknown                  | False                |
| Ala'a Al-Hejji         | Neom SC          | SaudiProLeague | Unknown    | unknown                  | False                |
| Albert Guðmundsson     | Fiorentina       | SerieA         | Unknown    | unknown                  | False                |
| Ali Al Asmari          | Al-Shabab        | SaudiProLeague | Unknown    | unknown                  | False                |
| Ali Al Azaizah         | Al-Shabab        | SaudiProLeague | Unknown    | unknown                  | False                |
| Ali Al-Bulaihi         | Al-Shabab        | SaudiProLeague | Unknown    | unknown                  | False                |
| Amir Saâyoud           | Al-Hazem         | SaudiProLeague | Unknown    | unknown                  | False                |
| Ammar Al Harfi         | Al-Riyadh        | SaudiProLeague | Unknown    | unknown                  | False                |
| Andri Guðjohnsen       | Blackburn Rovers | Championship   | Unknown    | unknown                  | False                |
| André Silva            | Elche            | LaLiga         | Unknown    | ambiguous_injury_history | True                 |
| Anselmo Garcia McNulty | Pec Zwolle       | Eredivisie     | Unknown    | unknown                  | False                |
| Antonio Caracciolo     | Pisa             | SerieA         | Unknown    | unknown                  | False                |

## Homonymes / positions contradictoires

| position_key   | positions   |   position_count |
|:---------------|:------------|-----------------:|
| andre silva    | CF, DM      |                2 |
| antony         | LW, RW      |                2 |
| guga           | CM, RB      |                2 |
| joao pedro     | CF, CM      |                2 |
| pedro          | LW, RW      |                2 |
