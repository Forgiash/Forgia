nav: Combien coûte Odoo.sh
title: Prix d'Odoo.sh : combien ça coûte, exemples, alternatives
description: Prix d'Odoo.sh relevés le 23 décembre 2026 : workers, stockage, staging, serveur dédié et licence. Exemples pour 10, 25 et 50 utilisateurs et auto-hébergement.
keywords: prix Odoo.sh, coût Odoo.sh, tarif Odoo.sh, prix hébergement Odoo, prix licence Odoo Enterprise
h1: Combien coûte Odoo.sh.
intro: Odoo.sh se paie en deux parties : l'hébergement et la licence Odoo de chaque utilisateur. Voici les prix officiels, trois exemples déjà calculés et ce qui change avec votre propre serveur.

> note Prix relevés le 23 décembre 2026 | Ils viennent des pages officielles d'[Odoo.sh](https://www.odoo.sh/pricing) et d'[Odoo](https://www.odoo.com/pricing), vues d'Italie. Ils peuvent changer et varient selon les pays : vérifiez-les avant de décider.

## Les prix de l'hébergement
| Poste, par mois | Paiement annuel | Paiement mensuel |
| Worker (hébergement partagé) | 48,00 € | 60,00 € |
| Stockage, par Go | 0,16 € | 0,20 € |
| Environnement de staging | 12,00 € | 15,00 € |
| Hébergement dédié, à partir de 8 workers | dès 400,00 € | dès 500,00 € |

En dollars, avec paiement annuel : 57,60 $ par worker, 0,20 $ par Go, 14,40 $ par staging et dès 480 $ pour le dédié. Les branches de développement ne sont pas facturées à part.

### Combien de workers et de stockage
Odoo conseille un worker de plus par tranche de 25 utilisateurs internes et un de plus par 5000 visiteurs du site par jour. Pour le stockage, il conseille de partir de 1 Go par utilisateur ; la production, le staging et trois sauvegardes comptent dans le total.

## La licence se paie à part
Le prix de l'hébergement **ne comprend pas la licence Enterprise**. Odoo.sh demande l'offre Personnalisé : en Italie, avec paiement annuel, 22,90 € par utilisateur et par mois les 12 premiers mois, puis 27,90 €. Avec paiement mensuel, 27,90 €, puis 33,90 €. Les prix sont différents dans les autres pays.

## Trois exemples
Notre calcul avec les prix ci-dessus, paiement annuel et licence remisée de la première année. Les montants sont par mois ; vérifiez s'il faut ajouter des taxes.
| Entreprise | Hébergement | Licences | Total par mois |
| 10 utilisateurs : 1 worker, 10 Go, 1 staging | 61,60 € | 229,00 € | 290,60 € |
| 25 utilisateurs : 2 workers, 25 Go, 1 staging | 112,00 € | 572,50 € | 684,50 € |
| 50 utilisateurs : 3 workers, 50 Go, 2 stagings | 176,00 € | 1 145,00 € | 1 321,00 € |

Dès la deuxième année, à prix égaux, les licences passent à 279,00 €, 697,50 € et 1 395,00 €. On le voit, **le plus gros poste est la licence**, pas l'hébergement.

## Et avec votre propre serveur ?
Avec [Forgia](page:index), il n'y a pas de frais d'hébergement : vous payez le VPS à votre fournisseur, plus le stockage des copies externes. Le logiciel est gratuit et open source, et les stagings et les branches n'ont pas de prix.
| Poste | Odoo.sh | Forgia sur votre serveur |
| Hébergement | Workers, stockage et staging | Seulement le VPS, à prix fixe |
| Licence avec Enterprise | Oui | Oui, la même |
| Licence avec Community | Non prévu : il faut l'abonnement | Aucune |
| Gestion du serveur | Comprise | À votre charge |
| Surveillance et mises à jour du système | Comprises | À votre charge |

> tip Quand c'est vraiment avantageux | Avec Enterprise, vous n'économisez que sur l'hébergement, et le temps passé sur le serveur a un prix. L'économie est grande si Community vous suffit, ou si vous gardez plusieurs clients ou beaucoup de stagings sur le même VPS.

## Quand Odoo.sh reste le bon choix
- Personne dans l'entreprise ne peut s'occuper d'un serveur Linux.
- Vous voulez un seul fournisseur responsable de l'hébergement et du logiciel.
- Vous avez peu d'utilisateurs Enterprise : la différence sur l'hébergement est faible.

Si vous préférez faire le calcul avec vos chiffres, partez de la [comparaison entre Forgia et Odoo.sh](page:confronto), puis lisez [comment passer à votre propre serveur](page:guida-migra).
