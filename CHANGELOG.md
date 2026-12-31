# Changelog

## 0.6.1

* CI: YAML validation of the parameters by the Tax-Benefit control center (workflow validate_yaml.yml of
  tax-benefit/actions @v2.2.0, parameters_path openfisca_ethiopia/parameters).
* openfisca_ethiopia/units.yaml: units used by the parameters (/1, currency, currency-ETB, kWh, m3), required by
  the validator.

## 0.6.0

* Tax on business income (Schedule C), annual, on a tax year beginning on 8 July (period "year:YYYY-07"):
  30% for a body; annual schedule of the other persons (286/2002, art. 19; 979/2016, art. 19(2); 1395/2025,
  new art. 19(2)); categories A/B/C of taxpayers (Regulation 78/2002, art. 18; 979/2016, art. 3; 1395/2025, new
  art. 3, category C abolished); from 8 July 2025, alternative minimum tax of 2.5% of the turnover (new art. 23)
  and tax on annual gross sales of category B taxpayers (new art. 50, rate of the bracket applied to the whole
  gross receipts). Variables personne_morale, chiffre_affaires_entreprise, benefice_imposable_entreprise,
  exclu_impot_ventes_brutes, categorie_contribuable, impot_benefices_bareme, regime_ventes_brutes,
  impot_ventes_brutes, impot_minimum_alternatif, impot_benefices_entreprise.
* Not modelled: presumptive assessment of category C (Regulations 78/2002 and 410/2017), mining and petroleum
  rate, windfall profits tax, credit of the minimum tax.
* 11 tests, computed by hand.

## 0.5.0

* Value added tax borne by households (Proclamations 285/2002 and 1341/2024, Directive No. 1021/2024):
  parameters tva (standard rate 15% from 15 January 2003, registration threshold 500,000 then 2,000,000 birr,
  monthly ceilings of exempt electricity and water from 5 September 2024); household variables
  depenses_tva_taux_normal, consommation_electricite, depenses_electricite, consommation_eau, depenses_eau,
  tva_taux_normal, tva_electricite, tva_eau and tva. Expenditure entered tax included; zero-rated and exempt
  supplies are left to the user's classification. Proclamation 1341/2024 dated from its publication
  (21 August 2024), the day of its approval by the House not being identified; the consumption above the ceilings
  read as taxable, the part below staying exempt.
* 12 tests, computed by hand.

## 0.4.0

* Contributions to the federal pension schemes (Proclamations 345/2003, 714/2011 with its steps of 2011-2014,
  715/2011 from 8 July 2011, 1267/2022 and 1268/2022): parameters cotisations_retraite (civil service, military
  and police, private; employer and employee), variables regime_retraite, cotisation_retraite_salarie.
* cotisation_retraite_employeur now has a formula (rate x salaire); it can still be entered directly. Read
  literally, 979/2016, art. 65(1)(c) makes the military and police employer's 33% taxable above 15% of the
  employment income.
* 16 tests, computed by hand.

## 0.3.0

* Exempt allowances (Directive No. 200/2013, from 9 April 2019): itinerant and home-workplace transport, per diem
  (general, meals only, manager, public body), hazardous working conditions; excess taxable (art. 11). Variables
  salaire, indemnite_*, per_diem*, dirigeant, degre_penibilite_conditions, indemnites_imposables.
* Fringe benefits (Regulation No. 410/2017, from 8 July 2016): vehicle (art. 14), property or services (art. 16),
  discounted interest loan (art. 12), other benefits valued by the user; cap of the tax on fringe benefits at 10%
  of the salary (art. 19). Variables avantage_*, avantages_en_nature, autres_avantages_en_nature.
* revenu_emploi is now the sum of salaire, autres_revenus_emploi, indemnites_imposables and avantages_en_nature
  (it can still be entered directly).
* Parameters of a monthly period read on its 12th day instead of the 8th, so that every Ethiopian month is matched
  (openfisca_ethiopia.dates). 24 tests, computed by hand.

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
