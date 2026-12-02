B = (255, 255, 255); J = (255, 245, 45); V = (20, 235, 20)
def L(a, b, t, c=B): return {'debut': a, 'fin': b, 'fr': t, 'couleur': c}
T = {'16R_720': [], '22AKIBA': []}
LIBRES = {
'16R_720': [
 L(31, 199, "Labo R&D Mécatronique SEGA", J),
 L(651, 740, "Ils se battent encore dans l'espace."),
 L(741, 830, "Tant que les deux moitiés de la Dolmexica\nne seront pas réunies,"),
 L(831, 920, "elle ne pourra pas le sceller pour de bon."),
 L(961, 1030, "Alors quelqu'un doit lui apporter ça !"),
 L(1096, 1133, "Compris.", V),
 L(1134, 1201, "Allez ! Protège-la !", V),
 L(1213, 1225, "Compte sur moi !"),
 L(1712, 1806, "Des forces ennemies se dirigent vers le R-720.", J),
 L(1808, 1871, "(On dirait qu'ils nous ont repérés, nous aussi...)", V),
 L(1889, 1947, "Tous les trains sont en mode interception.", J),
 L(1948, 2003, "Tous les personnages SEGA décollent !", J),
 L(2004, 2091, "Compris. Allons-y, nous aussi.", V),
 L(2105, 2151, "Nous devons soutenir le R-720 !", V),
 L(2152, 2197, "Bien reçu !", J),
 L(2232, 2291, "Avec le soutien d'Overworks"),
 L(2292, 2350, "Avec le soutien de la Team Andromeda"),
 L(2351, 2411, "Avec le soutien d'Overworks / Yoshibon-sama"),
 L(2412, 2471, "Avec le soutien de Vic Tokai"),
 L(2472, 2531, "Avec le soutien de WOW Entertainment"),
],
'22AKIBA': [L(0, 342, "Akihabara : la ville électrique")],
}
BANDES = {
'16R_720': [(31, 199, (50, 272, 410, 320)), (2232, 2531, (26, 272, 456, 328))],
'22AKIBA': [(0, 342, (70, 274, 396, 322))],
}
