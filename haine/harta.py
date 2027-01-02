"""Ce personaj Rocketbox inlocuieste fiecare skin din joc: id skin -> (personaj, marca, pret, nume in magazin). Numai skinuri obisnuite, nu personaje din poveste."""
HAINE = {
 15: ('ma11', 'BINCO', 150, 'Camasa neagra si blugi'), 202: ('ma09', 'BINCO', 220, 'Tricou cu desen si blugi'), 188: ('ma16', 'BINCO', 250, 'Tricou albastru si blugi'), 60: ('ma14', 'BINCO', 280, 'Camasa gri, pantaloni bej'),
 88: ('fa01', 'BINCO', 180, 'Camasa roz si blugi'), 231: ('fa08', 'BINCO', 220, 'Tricou cu desen si blugi'), 157: ('fa17', 'BINCO', 250, 'Bluza verde si blugi'),
 170: ('ma06', 'SUBURBAN', 450, 'Bluza rosie si blugi'), 250: ('ma20', 'SUBURBAN', 520, 'Hanorac maro si blugi'), 47: ('ma04', 'SUBURBAN', 560, 'Hanorac negru deschis'), 29: ('ma18', 'SUBURBAN', 600, 'Hanorac gri cu gluga'), 7: ('ma12', 'SUBURBAN', 650, 'Geaca de blugi'),
 56: ('fa13', 'SUBURBAN', 520, 'Vesta gri si blugi'), 131: ('fa04', 'SUBURBAN', 650, 'Geaca maro, pantaloni cargo'),
 36: ('ma01', 'PROLAPS', 450, 'Tricou polo, pantaloni scurti'), 24: ('ma10', 'PROLAPS', 800, 'Trening rosu'), 66: ('ma17', 'PROLAPS', 900, 'Hanorac sport albastru'), 41: ('fa12', 'PROLAPS', 800, 'Hanorac si pantaloni scurti'),
 20: ('ma02', 'ZIP', 850, 'Pulover bej'), 46: ('ma08', 'ZIP', 900, 'Camasa albastra'), 98: ('ma13', 'ZIP', 1000, 'Jacheta cu romburi'), 258: ('ma05', 'ZIP', 1050, 'Vesta cu buzunare'), 223: ('ma07', 'ZIP', 1200, 'Sacou gri si blugi'),
 226: ('fa03', 'ZIP', 750, 'Bluza mov si blugi negri'), 225: ('fp01', 'ZIP', 800, 'Maiou alb si cizme albe'), 69: ('fa02', 'ZIP', 950, 'Pulover si fusta de blugi'), 233: ('fa14', 'ZIP', 1050, 'Cardigan bej si blugi'), 93: ('fa05', 'ZIP', 1200, 'Sacou roz si blugi'),
 240: ('bm06', 'VICTIM', 2000, 'Camasa alba eleganta'), 185: ('bm07', 'VICTIM', 2300, 'Camasa cu cravata si blugi'), 126: ('bm04', 'VICTIM', 2800, 'Vesta eleganta gri'), 43: ('ma03', 'VICTIM', 3500, 'Sacou din stofa'),
 263: ('fp02', 'VICTIM', 2200, 'Bluza cu model si fusta'), 12: ('fa09', 'VICTIM', 2400, 'Cardigan lung maro'), 216: ('fa15', 'VICTIM', 2800, 'Camasa mov, fusta si cizme'), 224: ('fa07', 'VICTIM', 3000, 'Sacou de catifea si cizme'), 169: ('fa11', 'VICTIM', 3200, 'Rochie maro si cizme'),
 187: ('bm02', 'DIDIER', 7000, 'Costum bleumarin'), 147: ('bm03', 'DIDIER', 8000, 'Costum negru, cravata verde'), 17: ('bm05', 'DIDIER', 9000, 'Costum in carouri'), 228: ('bm01', 'DIDIER', 10000, 'Costum negru, cravata rosie'),
 76: ('bf03', 'DIDIER', 7000, 'Costum bej cu fusta'), 9: ('bf02', 'DIDIER', 7500, 'Costum visiniu'), 150: ('bf04', 'DIDIER', 8500, 'Costum negru cu dungi'), 141: ('bf01', 'DIDIER', 9500, 'Costum negru, camasa alba'),
}
# Nu folosi 163 (bmyboun) si 164 (wmyboun): SA-MP are modelele lor in SAMP.img si le acopera pe ale noastre.
# Numai pentru /aduty, nu in magazine (admin.html, admin.js): skin -> (varianta, personaj)
ADMIN = {171: ("trening", "Male_Adult_10"), 172: ("fhanorac", "Female_Adult_12")}
# Personajele de inceput (gInceput de pe server), nu se vand: skin -> (varianta din admin.html sau None, personaj)
INCEPUT = {18: (None, "Delivery_Male_01"), 45: (None, "Wood_Male_01"), 97: ("stricou", "Male_Adult_16"), 154: ("shanorac", "Male_Adult_20"),
           138: ("scamasa", "Female_Adult_01"), 139: ("sbluza", "Female_Adult_17"), 140: (None, "Sports_Female_02"), 251: ("sfhanorac", "Female_Adult_12")}
# Uniformele de politie (gUniforme de pe server), facute cu politie() din admin.html
POLITIE = {281: ("camasa", "Pilot_Male_03"), 280: ("polo", "Pilot_Male_03"), 285: ("interventie", "Police_Male_04"), 282: ("geaca", "Police_Male_01"), 284: ("rutiera", "Police_Male_01"),
           190: ("camasaf", "Pilot_Female_02"), 191: ("polof", "Pilot_Female_02"), 11: ("geacaf", "Security_Female_01"), 194: ("rutieraf", "Security_Female_01")}   # Pilot_*: cu FARA_SAPCA=1
