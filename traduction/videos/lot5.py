B = (255, 255, 255); M = (240, 0, 240)
def L(a, b, t, c=B): return {'debut': a, 'fin': b, 'fr': t, 'couleur': c}
T = {'23KOMIKE': []}
LIBRES = {'23KOMIKE': [dict(L(18, 146, "Tokyo Cube Site, Shin-Ariake"), pos=(224, 297))]}
BANDES = {'23KOMIKE': [(18, 146, (50, 262, 400, 306))]}
# MOGE : sous-titres dans la bande noire (st2.json : indices des segments raffinés)
S = {
'28MOGE01': ["Grande sœur ! Hé, grande sœur !", "Qu'y a-t-il, Mogetan ?", "Pourquoi les jeux SEGA\nsont-ils si amusants ?",
  "Bonne question, Mogetan !", "C'est grâce aux nobles geeks passionnés\nqui mettent tout leur cœur",
  "et toute leur âme, chaque jour, à créer des jeux\npour vous, les petits garçons et filles sages.",
  "Je vois !", "C'est grâce à eux que\nles jeux SEGA sont si amusants !", "Exactement !",
  "Les jeux SEGA sont les meilleurs, car ils sont\nremplis d'un amour et d'une absolution",
  "qu'on ne trouve nulle part ailleurs !", "Quand je serai grand, je veux faire\ndes jeux géniaux chez SEGA",
  "le plus vite possible !"],
'29MOGE02': ["Grande sœur ! Hé, grande sœur !", "Qu'y a-t-il, Mogetan ?", "Comment SEGA est-elle née ?",
  "Eh bien, SEGA a été fondée\npar deux Américains.", "À l'époque, l'entreprise\nfabriquait des juke-box !", "Mais...",
  "S'ils venaient d'Amérique, pourquoi s'installer\ndans ce coin perdu de geeks ?",
  "Je ne saurais pas te dire, mais\nselon une histoire...", "Ils ont senti quelque chose de si\nspécial ici, dans le quartier de Haneda,",
  "qu'ils ont décidé d'en faire\nla maison de SEGA.", "Et ce quelque chose, c'était... ?",
  "Ce quelque chose se révélera\nà toi en jouant à ce jeu !", "Ouvre l'œil !", "Waouh ! Et comment !"],
'30MOGE03': ["Grande sœur, hé, grande sœur !", "Qu'y a-t-il, Mogetan ?", "Comment sont nés les jeux vidéo ?",
  "Bonne question, Mogetan !", "Personne ne le sait avec certitude...",
  "mais on pense qu'ils ont été\nintroduits au Japon par", "un voyageur portugais\nnommé Nolan Bushnell,",
  "qui s'est échoué sur l'île de\nTanegashima en 1543.", "Ça alors !",
  "Mais à l'époque, les consoles n'étaient\nque des inventions primitives,",
  "alors s'il pleuvait, le câble était mouillé\net on ne pouvait plus jouer.", "Oh là là ! Quelle torture !",
  "Nous espérons que vous, les petits sages,", "réfléchirez à deux fois avant d'appeler\nSEGA pour râler à propos du matériel.",
  "Moi, c'est promis !"],
'31MOGE04': ["Grande sœur ! Hé, grande sœur !", "Qu'y a-t-il, Mogetan ?", "Pourquoi, dans ce jeu,",
  "tant de doubleurs jouent-ils\nplusieurs rôles ?", "Bonne question, Mogetan !", "C'est surtout une question de budget !",
  "Ah ! Ça se tient !", "Les voix n'étaient pas le seul souci.", "Le budget des cinématiques\nétait serré, lui aussi.",
  "SEGA traverse une passe\ndifficile, dis donc !", "Essayons de fermer les yeux sur les passages\ndu jeu qui font un peu « fauché », d'accord ?",
  "Moi, c'est promis !"],
'32MOGE05': ["Grande sœur ! Hé, grande sœur !", "Qu'y a-t-il, Mogetan ?", "Pourquoi la Dreamcast\nse vend-elle si mal ?",
  "Bonne question...", "Aïe !", "Pardon, grande sœur !", "Je promets de ne plus recommencer !"],
}
