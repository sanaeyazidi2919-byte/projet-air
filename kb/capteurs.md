# Dataset UCI Air Quality : description
Source : https://archive.ics.uci.edu/dataset/360/air+quality
Appareil multicapteur déployé au niveau de la route, dans une zone polluée d'une ville italienne (ville non précisée). 9358 moyennes horaires à partir de mars 2004. Les valeurs manquantes sont codées -200. Usage réservé à la recherche.

# Capteurs PT08 : ce que mesurent les colonnes
Source : https://archive.ics.uci.edu/dataset/360/air+quality
Cinq capteurs chimiques à oxyde métallique. PT08.S1 (oxyde d'étain) visant le CO. PT08.S2 (dioxyde de titane) visant les NMHC. PT08.S3 (oxyde de tungstène) visant les NOx. PT08.S4 (oxyde de tungstène) visant le NO2. PT08.S5 (oxyde d'indium) visant l'ozone O3.
Les colonnes PT08 sont des réponses brutes de capteur, PAS des concentrations. Elles n'ont pas d'unité de concentration et ne peuvent pas être comparées à un seuil réglementaire.

# Mesures de référence (GT)
Source : https://archive.ics.uci.edu/dataset/360/air+quality
Les colonnes GT (ground truth) viennent d'un analyseur certifié placé au même endroit. CO(GT) en mg/m³. NMHC(GT), hydrocarbures non méthaniques, en µg/m³. C6H6(GT), benzène, en µg/m³. NOx(GT) en ppb. NO2(GT) en µg/m³.

# Limites des capteurs
Source : De Vito et al., Sensors and Actuators B, vol. 129, 2008
Des sensibilités croisées et des dérives (du capteur et du concept) sont documentées : un capteur réagit à plusieurs gaz et sa réponse évolue dans le temps. L'estimation des concentrations à partir des réponses PT08 nécessite un étalonnage sur site et se dégrade avec le temps.

# Polluants absents du dataset
Source : liste des variables UCI
Le dataset ne contient AUCUNE mesure de particules PM2.5 ou PM10, de dioxyde de soufre SO2, de plomb ou de cadmium. Il n'y a pas de mesure de référence de l'ozone O3 : seul un capteur brut PT08.S5 le vise. Il n'y a ni vitesse ni direction du vent, ni comptage du trafic. Les variables météo sont la température T (°C), l'humidité relative RH (%) et l'humidité absolue AH.
