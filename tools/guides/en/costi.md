nav: What Odoo.sh costs
title: Odoo.sh pricing: what it costs, examples, alternatives
description: Odoo.sh prices read on 23 December 2026: workers, storage, staging, dedicated server and licence. With examples for 10, 25 and 50 users and self-hosting.
keywords: Odoo.sh pricing, Odoo.sh cost, how much is Odoo.sh, Odoo hosting price, Odoo Enterprise licence cost
h1: What Odoo.sh costs.
intro: You pay for Odoo.sh in two parts: hosting, and the Odoo licence for each user. Here are the official prices, three worked examples and what changes with your own server.

> note Prices read on 23 December 2026 | They come from the official [Odoo.sh](https://www.odoo.sh/pricing) and [Odoo](https://www.odoo.com/pricing) pages, as seen from Italy. They can change and they vary by country: check them again before you decide.

## Hosting prices
| Item, per month | Paid yearly | Paid monthly |
| Worker (shared hosting) | $57.60 / €48.00 | $72.00 / €60.00 |
| Storage, per GB | $0.20 / €0.16 | $0.25 / €0.20 |
| Staging environment | $14.40 / €12.00 | $18.00 / €15.00 |
| Dedicated hosting, from 8 workers | from $480.00 / €400.00 | from $600.00 / €500.00 |

Development branches are not charged separately.

### How many workers and how much storage
Odoo recommends one additional worker per 25 back-end users and one more per 5000 website visitors a day. For storage it recommends starting with 1 GB per user; production, staging and three backups all count.

## The licence is separate
The hosting price **does not include the Enterprise licence**. Odoo.sh requires the Custom plan: in Italy, paid yearly, €22.90 per user per month for the first 12 months, then €27.90. Paid monthly it is €27.90, then €33.90. Other countries have different prices.

## Three examples
Our own calculation with the euro prices above, paid yearly, with the discounted licence of the first year. Amounts are per month; check whether taxes have to be added.
| Company | Hosting | Licences | Total per month |
| 10 users: 1 worker, 10 GB, 1 staging | €61.60 | €229.00 | €290.60 |
| 25 users: 2 workers, 25 GB, 1 staging | €112.00 | €572.50 | €684.50 |
| 50 users: 3 workers, 50 GB, 2 staging | €176.00 | €1,145.00 | €1,321.00 |

From the second year, at the same prices, the licences become €279.00, €697.50 and €1,395.00. As you can see, **the biggest item is the licence**, not the hosting.

## And with your own server?
With [Forgia](page:index) there is no hosting fee: you pay your provider for the VPS, plus the storage for off-site copies. The software is free and open source, and staging and branches have no price.
| Item | Odoo.sh | Forgia on your server |
| Hosting | Workers, storage and staging | Only the VPS, at a fixed price |
| Licence with Enterprise | Yes | Yes, the same |
| Licence with Community | Not available: a subscription is required | None |
| Server management | Included | Up to you |
| Monitoring and system updates | Included | Up to you |

> tip When it really pays off | If you use Enterprise you save only on hosting, and the time spent looking after the server is worth money. The saving is large if Community is enough for you, or if you keep several customers or many staging branches on the same VPS.

## When Odoo.sh is still the right choice
- Nobody in the company can look after a Linux server.
- You want a single supplier responsible for hosting and software.
- You have few Enterprise users: the difference on hosting is small.

If you would rather do the sums with your own numbers, start from the [comparison between Forgia and Odoo.sh](page:confronto), then read [how to move to your own server](page:guida-migra).
