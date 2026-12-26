# -*- coding: utf-8 -*-
"""
MAISON - ÉBAUCHE 3D POUR FREECAD
================================

Ce script autonome construit quatre niveaux avec de vrais murs percés.
Il utilise uniquement les modules FreeCAD et Part, sans extension externe.

UTILISATION DANS FREECAD
------------------------
1. Ouvrir FreeCAD 0.21 ou 1.x.
2. Aller dans Macro > Macros... > Créer.
3. Donner un nom, coller tout le contenu de ce fichier, puis cliquer sur Exécuter.
   En console, on peut aussi lancer : freecadcmd maison_ebauche_freecad.py
4. Le document n'est pas enregistré automatiquement : Fichier > Enregistrer sous.

CE QUI EST RÉELLEMENT MODÉLISÉ
------------------------------
- Les murs avec ouvertures sont des objets Part::Cut paramétriques chaînés.
  Base = mur plein ou découpe précédente ; Tool = volume traversant.
- Les portes et fenêtres sont des solides séparés : cadre, vantail ou vitrage.
- Les volumes de découpe sont dans le groupe « Decoupe » de chaque niveau.
  Pour modifier une ouverture, modifier son volume de découpe et la menuiserie.
- Les cotes sont en millimètres, unité interne de FreeCAD.

LIMITES
-------
Ébauche reconstruite à partir de photos déformées : cloisons, ouvertures,
hauteurs et sens d'ouverture doivent être vérifiés sur place. Ce n'est pas un
plan d'exécution. Les surfaces des pièces ne sont pas calculées comme des
surfaces fiables. Le script ne teste pas la structure porteuse.

Pour enregistrer automatiquement après exécution, renseigner OUTPUT_FCSTD
ci-dessous avec un chemin complet se terminant par .FCStd.
"""

import FreeCAD as App
import Part
import math
import os
import re
import unicodedata

OUTPUT_FCSTD = ""
CUT_MARGIN = 60.0       # Dépassement de chaque outil de part et d'autre du mur.
FRAME_WIDTH = 60.0      # Largeur des montants de menuiserie.
FRAME_DEPTH = 90.0      # Profondeur des cadres.
DOOR_LEAF_THICKNESS = 42.0
GLASS_THICKNESS = 6.0

DATA = {'units': 'mm',
 'levels': [{'id': 'L0',
             'name': 'Sous-sol',
             'elevation': -2620.0,
             'floor_thickness': 0.0,
             'height': 2500.0,
             'walls': [{'id': 'W0',
                        'name': 'Mur extérieur 01',
                        'exterior': True,
                        'a': [0.0, -0.0],
                        'b': [12003.0, -0.0],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W1',
                        'name': 'Mur extérieur 02',
                        'exterior': True,
                        'a': [12003.0, -0.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W2',
                        'name': 'Mur extérieur 03',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W3',
                        'name': 'Mur extérieur 04',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [0.0, -0.0],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W4',
                        'name': 'Cloison 05',
                        'exterior': False,
                        'a': [5281.32, -0.0],
                        'b': [5166.49848, 8207.84],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O0',
                                      'kind': 'door',
                                      't': 0.58,
                                      'width': 900.0,
                                      'bottom': -2620.0,
                                      'top': -520.0}]},
                       {'id': 'W5',
                        'name': 'Cloison 06',
                        'exterior': False,
                        'a': [6858.81816, 5451.4784],
                        'b': [6810.38436, 8016.88],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 100.0,
                        'openings': []},
                       {'id': 'W6',
                        'name': 'Cloison 07',
                        'exterior': False,
                        'a': [5203.24137, 5581.3312],
                        'b': [6858.81816, 5451.4784],
                        'z_bottom': -2620.0,
                        'height': 2500.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O1',
                                      'kind': 'door',
                                      't': 0.550000003,
                                      'width': 800.0,
                                      'bottom': -2620.0,
                                      'top': -520.0}]}],
             'outline': [[0.0, -0.0], [12003.0, -0.0], [11742.042, 7444.0], [0.0, 8808.0]]},
            {'id': 'L1',
             'name': 'Rez-de-chaussée',
             'elevation': 0.0,
             'floor_thickness': 120.0,
             'height': 2600.0,
             'walls': [{'id': 'W7',
                        'name': 'Mur extérieur 01',
                        'exterior': True,
                        'a': [0.0, -0.0],
                        'b': [12003.0, -0.0],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 200.0,
                        'openings': [{'id': 'O2',
                                      'kind': 'window',
                                      't': 0.16,
                                      'width': 1200.0,
                                      'bottom': 900.0,
                                      'top': 2100.0},
                                     {'id': 'O3',
                                      'kind': 'door',
                                      't': 0.43,
                                      'width': 900.0,
                                      'bottom': 0.0,
                                      'top': 2100.0},
                                     {'id': 'O4',
                                      'kind': 'window',
                                      't': 0.6,
                                      'width': 1000.0,
                                      'bottom': 900.0,
                                      'top': 2100.0}]},
                       {'id': 'W8',
                        'name': 'Mur extérieur 02',
                        'exterior': True,
                        'a': [12003.0, -0.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W9',
                        'name': 'Mur extérieur 03',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 200.0,
                        'openings': [{'id': 'O5',
                                      'kind': 'window',
                                      't': 0.55,
                                      'width': 900.0,
                                      'bottom': 900.0,
                                      'top': 2100.0},
                                     {'id': 'O6',
                                      'kind': 'window',
                                      't': 0.78,
                                      'width': 1200.0,
                                      'bottom': 900.0,
                                      'top': 2100.0}]},
                       {'id': 'W10',
                        'name': 'Mur extérieur 04',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [0.0, -0.0],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W11',
                        'name': 'Cloison 05',
                        'exterior': False,
                        'a': [5281.32, -0.0],
                        'b': [5166.49848, 8207.84],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O7',
                                      'kind': 'door',
                                      't': 0.2,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0},
                                     {'id': 'O8',
                                      'kind': 'door',
                                      't': 0.55,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0},
                                     {'id': 'O9',
                                      'kind': 'door',
                                      't': 0.82,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]},
                       {'id': 'W12',
                        'name': 'Cloison 06',
                        'exterior': False,
                        'a': [0.0, 2818.56],
                        'b': [5244.57711, 2626.5088],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O10',
                                      'kind': 'door',
                                      't': 0.840000001,
                                      'width': 800.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]},
                       {'id': 'W13',
                        'name': 'Cloison 07',
                        'exterior': False,
                        'a': [7921.98, -0.0],
                        'b': [7749.74772, 7907.76],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O11',
                                      'kind': 'door',
                                      't': 0.2,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0},
                                     {'id': 'O12',
                                      'kind': 'door',
                                      't': 0.75,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]},
                       {'id': 'W14',
                        'name': 'Cloison 08',
                        'exterior': False,
                        'a': [5227.35389, 3857.6848],
                        'b': [7841.03083, 3716.6472],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O13',
                                      'kind': 'door',
                                      't': 0.5,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]},
                       {'id': 'W15',
                        'name': 'Cloison 09',
                        'exterior': False,
                        'a': [7841.03083, 3716.6472],
                        'b': [11880.34974, 3498.68],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O14',
                                      'kind': 'door',
                                      't': 0.250000001,
                                      'width': 850.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]},
                       {'id': 'W16',
                        'name': 'Cloison 10',
                        'exterior': False,
                        'a': [5252.61462, 2051.96],
                        'b': [7878.92193, 1976.94],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O15',
                                      'kind': 'door',
                                      't': 0.299999999,
                                      'width': 750.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]},
                       {'id': 'W17',
                        'name': 'Cloison 11',
                        'exterior': False,
                        'a': [6601.65, -0.0],
                        'b': [6534.19236, 3787.166],
                        'z_bottom': -120.0,
                        'height': 2720.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O16',
                                      'kind': 'door',
                                      't': 0.65,
                                      'width': 750.0,
                                      'bottom': 0.0,
                                      'top': 2100.0}]}],
             'outline': [[0.0, -0.0], [12003.0, -0.0], [11742.042, 7444.0], [0.0, 8808.0]]},
            {'id': 'L2',
             'name': 'Étage',
             'elevation': 2720.0,
             'floor_thickness': 120.0,
             'height': 2500.0,
             'walls': [{'id': 'W18',
                        'name': 'Mur extérieur 01',
                        'exterior': True,
                        'a': [0.0, -0.0],
                        'b': [12003.0, -0.0],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 200.0,
                        'openings': [{'id': 'O17',
                                      'kind': 'window',
                                      't': 0.24,
                                      'width': 1200.0,
                                      'bottom': 3620.0,
                                      'top': 4820.0},
                                     {'id': 'O18',
                                      'kind': 'window',
                                      't': 0.55,
                                      'width': 1000.0,
                                      'bottom': 3620.0,
                                      'top': 4820.0},
                                     {'id': 'O19',
                                      'kind': 'window',
                                      't': 0.82,
                                      'width': 1000.0,
                                      'bottom': 3620.0,
                                      'top': 4820.0}]},
                       {'id': 'W19',
                        'name': 'Mur extérieur 02',
                        'exterior': True,
                        'a': [12003.0, -0.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W20',
                        'name': 'Mur extérieur 03',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 200.0,
                        'openings': [{'id': 'O20',
                                      'kind': 'window',
                                      't': 0.28,
                                      'width': 1200.0,
                                      'bottom': 3620.0,
                                      'top': 4820.0},
                                     {'id': 'O21',
                                      'kind': 'window',
                                      't': 0.72,
                                      'width': 1200.0,
                                      'bottom': 3620.0,
                                      'top': 4820.0}]},
                       {'id': 'W21',
                        'name': 'Mur extérieur 04',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [0.0, -0.0],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W22',
                        'name': 'Cloison 05',
                        'exterior': False,
                        'a': [5281.32, -0.0],
                        'b': [5166.49848, 8207.84],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O22',
                                      'kind': 'door',
                                      't': 0.2,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0},
                                     {'id': 'O23',
                                      'kind': 'door',
                                      't': 0.55,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0},
                                     {'id': 'O24',
                                      'kind': 'door',
                                      't': 0.82,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W23',
                        'name': 'Cloison 06',
                        'exterior': False,
                        'a': [0.0, 3963.6],
                        'b': [5229.65032, 3693.528],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O25',
                                      'kind': 'door',
                                      't': 0.88,
                                      'width': 800.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W24',
                        'name': 'Cloison 07',
                        'exterior': False,
                        'a': [4041.09343, 3754.908],
                        'b': [4025.1228, 5256.8712],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O26',
                                      'kind': 'door',
                                      't': 0.5,
                                      'width': 750.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W25',
                        'name': 'Cloison 08',
                        'exterior': False,
                        'a': [4025.1228, 5256.8712],
                        'b': [5208.98244, 5170.9392],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': []},
                       {'id': 'W26',
                        'name': 'Cloison 09',
                        'exterior': False,
                        'a': [5229.65032, 3693.528],
                        'b': [7844.47547, 3558.492],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O27',
                                      'kind': 'door',
                                      't': 0.500000002,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W27',
                        'name': 'Cloison 10',
                        'exterior': False,
                        'a': [7844.47547, 3558.492],
                        'b': [11885.5689, 3349.8],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O28',
                                      'kind': 'door',
                                      't': 0.200000001,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W28',
                        'name': 'Cloison 11',
                        'exterior': False,
                        'a': [7921.98, -0.0],
                        'b': [7844.47547, 3558.492],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O29',
                                      'kind': 'door',
                                      't': 0.55,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W29',
                        'name': 'Cloison 12',
                        'exterior': False,
                        'a': [5206.68601, 5335.096],
                        'b': [8875.03298, 5060.25],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O30',
                                      'kind': 'door',
                                      't': 0.249999999,
                                      'width': 750.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0},
                                     {'id': 'O31',
                                      'kind': 'door',
                                      't': 0.749999998,
                                      'width': 750.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W30',
                        'name': 'Cloison 13',
                        'exterior': False,
                        'a': [6508.35752, 5237.57],
                        'b': [6458.1231, 8057.8],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O32',
                                      'kind': 'door',
                                      't': 0.35,
                                      'width': 750.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W31',
                        'name': 'Cloison 14',
                        'exterior': False,
                        'a': [7810.02902, 5140.044],
                        'b': [7749.74772, 7907.76],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O33',
                                      'kind': 'door',
                                      't': 0.3,
                                      'width': 750.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]},
                       {'id': 'W32',
                        'name': 'Cloison 15',
                        'exterior': False,
                        'a': [8914.17667, 3503.25],
                        'b': [8806.5315, 7785.0],
                        'z_bottom': 2600.0,
                        'height': 2620.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O34',
                                      'kind': 'door',
                                      't': 0.3,
                                      'width': 850.0,
                                      'bottom': 2720.0,
                                      'top': 4820.0}]}],
             'outline': [[0.0, -0.0], [12003.0, -0.0], [11742.042, 7444.0], [0.0, 8808.0]]},
            {'id': 'L3',
             'name': 'Grenier',
             'elevation': 5340.0,
             'floor_thickness': 120.0,
             'height': 2300.0,
             'walls': [{'id': 'W33',
                        'name': 'Mur extérieur 01',
                        'exterior': True,
                        'a': [0.0, -0.0],
                        'b': [12003.0, -0.0],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W34',
                        'name': 'Mur extérieur 02',
                        'exterior': True,
                        'a': [12003.0, -0.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W35',
                        'name': 'Mur extérieur 03',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [11742.042, 7444.0],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W36',
                        'name': 'Mur extérieur 04',
                        'exterior': True,
                        'a': [0.0, 8808.0],
                        'b': [0.0, -0.0],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 200.0,
                        'openings': []},
                       {'id': 'W37',
                        'name': 'Cloison 05',
                        'exterior': False,
                        'a': [5281.32, -0.0],
                        'b': [5166.49848, 8207.84],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O35',
                                      'kind': 'door',
                                      't': 0.58,
                                      'width': 900.0,
                                      'bottom': 5340.0,
                                      'top': 7440.0}]},
                       {'id': 'W38',
                        'name': 'Cloison 06',
                        'exterior': False,
                        'a': [6858.81816, 5451.4784],
                        'b': [6810.38436, 8016.88],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 100.0,
                        'openings': []},
                       {'id': 'W39',
                        'name': 'Cloison 07',
                        'exterior': False,
                        'a': [5203.24137, 5581.3312],
                        'b': [6858.81816, 5451.4784],
                        'z_bottom': 5220.0,
                        'height': 2420.0,
                        'thickness': 100.0,
                        'openings': [{'id': 'O36',
                                      'kind': 'door',
                                      't': 0.550000003,
                                      'width': 800.0,
                                      'bottom': 5340.0,
                                      'top': 7440.0}]}],
             'outline': [[0.0, -0.0], [12003.0, -0.0], [11742.042, 7444.0], [0.0, 8808.0]]}]}


def safe_name(text):
    text = unicodedata.normalize('NFKD', text).encode('ascii', 'ignore').decode('ascii')
    text = re.sub(r'[^A-Za-z0-9_]+', '_', text).strip('_')
    if not text or text[0].isdigit():
        text = 'Objet_' + text
    return text


def set_visibility(obj, visible):
    try:
        obj.Visibility = visible
    except Exception:
        try:
            obj.ViewObject.Visibility = visible
        except Exception:
            pass


def set_color(obj, color, transparency=0):
    try:
        if obj.ViewObject:
            obj.ViewObject.ShapeColor = color
            obj.ViewObject.Transparency = transparency
    except Exception:
        pass


def add_properties(obj, properties):
    for property_type, name, value in properties:
        try:
            obj.addProperty(property_type, name, 'Maison')
            setattr(obj, name, value)
        except Exception:
            pass


def wall_geometry(wall):
    ax, ay = wall['a']
    bx, by = wall['b']
    dx, dy = bx - ax, by - ay
    length = math.hypot(dx, dy)
    angle = math.atan2(dy, dx)
    center = ((ax + bx) / 2.0, (ay + by) / 2.0)
    return length, angle, center


def opening_center(wall, opening):
    ax, ay = wall['a']
    bx, by = wall['b']
    t = opening['t']
    return (ax + (bx - ax) * t, ay + (by - ay) * t)


def configure_box(obj, center, length, depth, height, angle, z_bottom):
    """Part::Box centré sur center en XY, avec sa base à z_bottom."""
    ca, sa = math.cos(angle), math.sin(angle)
    local_x, local_y = -length / 2.0, -depth / 2.0
    base_x = center[0] + ca * local_x - sa * local_y
    base_y = center[1] + sa * local_x + ca * local_y
    obj.Length = length
    obj.Width = depth
    obj.Height = height
    obj.Placement = App.Placement(
        App.Vector(base_x, base_y, z_bottom),
        App.Rotation(App.Vector(0, 0, 1), math.degrees(angle)),
    )


def oriented_box_shape(center, length, depth, height, angle, z_bottom):
    shape = Part.makeBox(length, depth, height, App.Vector(-length / 2.0, -depth / 2.0, 0))
    shape.rotate(App.Vector(0, 0, 0), App.Vector(0, 0, 1), math.degrees(angle))
    shape.translate(App.Vector(center[0], center[1], z_bottom))
    return shape


def add_shape_object(doc, group, name, label, shape, color, transparency=0, properties=None):
    obj = doc.addObject('Part::Feature', safe_name(name))
    obj.Label = label
    obj.Shape = shape
    group.addObject(obj)
    set_color(obj, color, transparency)
    if properties:
        add_properties(obj, properties)
    return obj


def make_floor(doc, group, level):
    if not level['outline']:
        return None
    z = level['elevation']
    points = [App.Vector(x, y, z) for x, y in level['outline']]
    wire = Part.makePolygon(points + [points[0]])
    face = Part.Face(wire)
    slab_thickness = level['floor_thickness'] if level['floor_thickness'] > 0 else 120.0
    shape = face.extrude(App.Vector(0, 0, -slab_thickness))
    return add_shape_object(
        doc, group, level['id'] + '_Dalle', 'Dalle - ' + level['name'], shape,
        (0.72, 0.72, 0.68),
        properties=[
            ('App::PropertyString', 'TypeElement', 'Dalle indicative'),
            ('App::PropertyString', 'Niveau', level['name']),
            ('App::PropertyLength', 'Epaisseur', slab_thickness),
        ],
    )


def build_walls(doc, level, groups):
    wall_objects = {}
    base_objects = {}
    cutter_objects = {}
    for wall in level['walls']:
        length, angle, center = wall_geometry(wall)
        prefix = level['id'] + '_' + wall['id']
        base = doc.addObject('Part::Box', safe_name(prefix + '_Base'))
        base.Label = 'Mur plein - ' + wall['name']
        configure_box(base, center, length, wall['thickness'], wall['height'], angle, wall['z_bottom'])
        base_objects[wall['id']] = base

        if not wall['openings']:
            groups['walls'].addObject(base)
            final = base
        else:
            groups['cuts'].addObject(base)
            set_visibility(base, False)
            previous = base
            opening_count = len(wall['openings'])
            for opening_index, opening in enumerate(wall['openings']):
                tool = doc.addObject('Part::Box', safe_name(prefix + '_' + opening['id'] + '_Decoupe'))
                tool.Label = 'Découpe - ' + opening['kind'] + ' - ' + wall['name']
                configure_box(
                    tool, opening_center(wall, opening), opening['width'],
                    wall['thickness'] + 2.0 * CUT_MARGIN,
                    opening['top'] - opening['bottom'], angle, opening['bottom'],
                )
                groups['cuts'].addObject(tool)
                set_visibility(tool, False)
                set_color(tool, (0.9, 0.2, 0.2), 70)
                cutter_objects[opening['id']] = tool

                cut = doc.addObject('Part::Cut', safe_name(prefix + '_' + opening['id'] + '_Cut'))
                cut.Label = wall['name'] + ' - découpe ' + str(opening_index + 1)
                cut.Base = previous
                cut.Tool = tool
                previous = cut
                if opening_index == opening_count - 1:
                    groups['walls'].addObject(cut)
                    final = cut
                    final.Label = wall['name'] + ' avec ouvertures'
                else:
                    groups['cuts'].addObject(cut)
                    set_visibility(cut, False)

        set_color(final, (0.32, 0.34, 0.36) if wall['exterior'] else (0.82, 0.80, 0.74))
        add_properties(final, [
            ('App::PropertyString', 'TypeElement', 'Mur extérieur' if wall['exterior'] else 'Cloison'),
            ('App::PropertyString', 'Niveau', level['name']),
            ('App::PropertyLength', 'Longueur', length),
            ('App::PropertyLength', 'Epaisseur', wall['thickness']),
            ('App::PropertyInteger', 'NombreOuvertures', len(wall['openings'])),
        ])
        wall_objects[wall['id']] = final
    return wall_objects, base_objects, cutter_objects


def validate_walls(doc, level, wall_objects, base_objects):
    doc.recompute()
    for wall in level['walls']:
        final = wall_objects[wall['id']]
        base = base_objects[wall['id']]
        if final.Shape.isNull() or final.Shape.Volume <= 0:
            raise RuntimeError('Le mur est vide ou invalide : ' + level['name'] + ' / ' + wall['name'])
        if wall['openings']:
            removed = base.Shape.Volume - final.Shape.Volume
            expected = sum(
                opening['width'] * wall['thickness'] * (opening['top'] - opening['bottom'])
                for opening in wall['openings']
            )
            tolerance = max(1000.0, expected * 0.02)
            if abs(removed - expected) > tolerance:
                raise RuntimeError(
                    'Découpe incorrecte : ' + level['name'] + ' / ' + wall['name'] +
                    '. Volume retiré=' + str(round(removed, 2)) +
                    ', attendu=' + str(round(expected, 2))
                )


def opening_shapes(wall, opening):
    """Retourne (cadre, vantail ou vitrage) dans le repère du mur."""
    _, angle, _ = wall_geometry(wall)
    center = opening_center(wall, opening)
    ca, sa = math.cos(angle), math.sin(angle)
    width = opening['width']
    bottom = opening['bottom']
    top = opening['top']
    height = top - bottom
    frame_width = min(FRAME_WIDTH, width / 4.0, height / 4.0)
    frame_depth = min(FRAME_DEPTH, wall['thickness'] + 40.0)

    def local_center(u, v):
        return (center[0] + ca * u - sa * v, center[1] + sa * u + ca * v)

    def box(u, v, z, length, depth, box_height):
        return oriented_box_shape(local_center(u, v), length, depth, box_height, angle, z)

    side_u = width / 2.0 - frame_width / 2.0
    inner_width = max(10.0, width - 2.0 * frame_width)
    inner_height = max(10.0, height - 2.0 * frame_width)
    pieces = [
        box(-side_u, 0, bottom, frame_width, frame_depth, height),
        box(side_u, 0, bottom, frame_width, frame_depth, height),
    ]
    if opening['kind'] == 'door':
        pieces.append(box(0, 0, top - frame_width, inner_width, frame_depth, frame_width))
        frame = Part.makeCompound(pieces)
        leaf_width = max(10.0, inner_width - 6.0)
        leaf_height = max(10.0, height - frame_width - 6.0)
        leaf = box(0, 0, bottom + 3.0, leaf_width, DOOR_LEAF_THICKNESS, leaf_height)
        return frame, leaf

    pieces.extend([
        box(0, 0, bottom, inner_width, frame_depth, frame_width),
        box(0, 0, top - frame_width, inner_width, frame_depth, frame_width),
        box(0, 0, bottom + frame_width, min(40.0, inner_width / 3.0), frame_depth * 0.8, inner_height),
    ])
    frame = Part.makeCompound(pieces)
    glass = box(
        0, 0, bottom + frame_width + 3.0,
        max(10.0, inner_width - 6.0), GLASS_THICKNESS,
        max(10.0, inner_height - 6.0),
    )
    return frame, glass


def build_openings(doc, level, groups, wall_objects, cutter_objects):
    for wall in level['walls']:
        for opening in wall['openings']:
            frame_shape, inner_shape = opening_shapes(wall, opening)
            is_door = opening['kind'] == 'door'
            group = groups['doors'] if is_door else groups['windows']
            prefix = level['id'] + '_' + wall['id'] + '_' + opening['id']
            common_properties = [
                ('App::PropertyString', 'Niveau', level['name']),
                ('App::PropertyString', 'MurSource', wall['name']),
                ('App::PropertyLength', 'LargeurOuverture', opening['width']),
                ('App::PropertyLength', 'HauteurOuverture', opening['top'] - opening['bottom']),
                ('App::PropertyLink', 'MurAssocie', wall_objects[wall['id']]),
                ('App::PropertyLink', 'DecoupeAssociee', cutter_objects[opening['id']]),
            ]
            frame = add_shape_object(
                doc, group, prefix + '_Cadre',
                ('Porte' if is_door else 'Fenêtre') + ' - cadre - ' + wall['name'],
                frame_shape,
                (0.38, 0.22, 0.12) if is_door else (0.86, 0.86, 0.82),
                properties=[('App::PropertyString', 'TypeElement', 'Cadre de ' + ('porte' if is_door else 'fenêtre'))] + common_properties,
            )
            inner = add_shape_object(
                doc, group, prefix + ('_Vantail' if is_door else '_Vitrage'),
                ('Porte' if is_door else 'Fenêtre') + (' - vantail' if is_door else ' - vitrage') + ' - ' + wall['name'],
                inner_shape,
                (0.55, 0.32, 0.16) if is_door else (0.55, 0.75, 0.85),
                0 if is_door else 65,
                properties=[('App::PropertyString', 'TypeElement', 'Vantail' if is_door else 'Vitrage')] + common_properties,
            )
            set_color(frame, (0.38, 0.22, 0.12) if is_door else (0.86, 0.86, 0.82))
            set_color(inner, (0.55, 0.32, 0.16) if is_door else (0.55, 0.75, 0.85), 0 if is_door else 65)


def build_house():
    base_name = 'Maison_ebauche'
    doc_name = base_name
    index = 2
    while doc_name in App.listDocuments():
        doc_name = base_name + '_' + str(index)
        index += 1
    doc = App.newDocument(doc_name)
    doc.Label = 'Maison - ébauche à vérifier'
    root_group = doc.addObject('App::DocumentObjectGroup', 'Maison')
    root_group.Label = 'Maison - ébauche à vérifier'

    all_wall_objects = {}
    all_base_objects = {}
    all_cutter_objects = {}
    level_groups = {}
    for level in DATA['levels']:
        level_group = doc.addObject('App::DocumentObjectGroup', safe_name(level['id'] + '_Niveau'))
        level_group.Label = level['name']
        root_group.addObject(level_group)
        groups = {'level': level_group}
        for key, suffix, label in [
            ('floors', 'Dalles', 'Dalles'),
            ('walls', 'Murs', 'Murs percés'),
            ('cuts', 'Decoupe', 'Decoupe - volumes à modifier'),
            ('doors', 'Portes', 'Portes'),
            ('windows', 'Fenetres', 'Fenêtres'),
        ]:
            group = doc.addObject('App::DocumentObjectGroup', safe_name(level['id'] + '_' + suffix))
            group.Label = label
            level_group.addObject(group)
            groups[key] = group
        level_groups[level['id']] = groups
        make_floor(doc, groups['floors'], level)
        walls, bases, cutters = build_walls(doc, level, groups)
        all_wall_objects[level['id']] = walls
        all_base_objects[level['id']] = bases
        all_cutter_objects[level['id']] = cutters

    # Recalcul et contrôle des soustractions avant de créer les menuiseries.
    for level in DATA['levels']:
        validate_walls(doc, level, all_wall_objects[level['id']], all_base_objects[level['id']])
    for level in DATA['levels']:
        build_openings(
            doc, level, level_groups[level['id']],
            all_wall_objects[level['id']], all_cutter_objects[level['id']],
        )

    doc.recompute()
    wall_count = sum(len(level['walls']) for level in DATA['levels'])
    opening_count = sum(len(wall['openings']) for level in DATA['levels'] for wall in level['walls'])
    message = (
        'Maison créée : ' + str(len(DATA['levels'])) + ' niveaux, ' +
        str(wall_count) + ' murs, ' + str(opening_count) + ' ouvertures. ' +
        'Les découpes booléennes ont été contrôlées. Pensez à enregistrer le document.'
    )
    print(message)
    App.Console.PrintMessage(message + '\n')

    if OUTPUT_FCSTD:
        doc.saveAs(os.path.expanduser(OUTPUT_FCSTD))
    try:
        import FreeCADGui as Gui
        Gui.SendMsgToActiveView('ViewFit', '')
        Gui.activeDocument().activeView().viewAxonometric()
    except Exception:
        pass
    return doc


build_house()
