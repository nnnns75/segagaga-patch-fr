import sys, json; sys.path.insert(0,'/home/claude/outils_sfd')
import fabriquer as F
txt=["Il y a longtemps, quelqu'un a donné aux humains une volonté unique.",
 "On dit qu'elle devait",
 "aider les humains à n'être plus de simples\ncréatures qui naissent et qui meurent,",
 "mais quelque chose de plus.",
 "Mais cette volonté n'a pas été\ntransmise à la plupart des gens.",
 "C'est ça, la Dolmexica ?",
 "Tu veux dire que les jeux en sont le résultat ?",
 "Oui.",
 "Les jeux sont une infime manifestation de la Dolmexica.",
 "Jouer est essentiel pour que les humains\ncomprennent la vraie nature de l'univers.",
 "Si les humains saisissent le vrai sens du jeu...",
 "... un nouveau monde apparaîtra.",
 "Mais si nous le comprenons mal,\nil pourrait devenir un terrible cimetière.",
 "C'est...",
 "Ce n'est rien.",
 "Ce n'est que le début.",
 "Ce qui compte, c'est ce que tu créeras désormais.",
 "Ça prendra peut-être une éternité, mais\nje ferai un jeu vraiment amusant !",
 "Il ne sera peut-être pas le plus populaire,\nni le plus acclamé par la critique,",
 "mais si ceux qui y jouent y prennent du plaisir,",
 "alors c'est ce genre de jeu\nque je ferai !",
 "J'y arriverai !"]
st=json.load(open('st_17ENDING/st2.json'))['st']
assert len(st)==len(txt)
def col(c): return [240,60,240] if c[1]<80 else [255,255,255]
sts=[{'debut':s['debut'],'fin':s['fin'],'fr':t,'couleur':col(s['couleur'])} for s,t in zip(st,txt)]
print(F.sous_titres('JP/17ENDING.SFD', sts, 'sortie/17ENDING.SFD'))
