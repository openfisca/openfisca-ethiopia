# Changelog

## 0.2.0

* Aggregation of Nehassie and Pagumen into one tax month (286/2002, art. 10(2); 979/2016, art. 10(4)):
  variables revenu_emploi_pagumen (entered on August) and revenu_emploi_mois_fiscal.
* Cap of 15% of the monthly employment income on the exempt employer's pension contribution (286/2002,
  art. 13(b); 979/2016, art. 65(1)(c), renumbered 68(1)(c) by 1395/2025): parameter
  impot_revenu_emploi.plafond_cotisation_retraite_employeur, variables cotisation_retraite_employeur,
  cotisation_retraite_employeur_imposable, revenu_emploi_imposable. revenu_emploi now excludes the employer's
  contribution. 8 tests, computed by hand.

## 0.1.0

* Skeleton (MOD-18): entities, parameter tree, units, CI on the model of openfisca-jordan.
* Tax on employment income (Schedule A): monthly schedules of Proclamations 286/2002, 979/2016 and 1395/2025,
  dated and referenced in the Federal Negarit Gazette. Variables revenu_emploi, impot_revenu_emploi. 10 tests.
