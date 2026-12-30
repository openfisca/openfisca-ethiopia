"""Fringe benefits included in employment income (Federal Income Tax Regulation No. 410/2017, from 8 July 2016)."""

from openfisca_core.model_api import MONTH, Variable, max_, where

from openfisca_ethiopia.dates import date_bareme

from openfisca_ethiopia.entities import Person

REGLEMENT = "Federal Income Tax Regulation No. 410/2017"
AVANT_2016 = """
    Before 8 July 2016 (Proclamation 286/2002, art. 12(1), valuation rules not read) the formula returns 0: the
    value of the benefits is then to be entered in autres_revenus_emploi.
    """


class vehicule_cout(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Cost to the employer of the vehicle provided for private use (birr), or its fair market value at the "
        "start of the lease; duty and taxes included for a vehicle imported free of them"
    )
    reference = f"{REGLEMENT}, art. 14(2)"


class vehicule_detenu_plus_5_ans(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Vehicle held by the employer for more than five years"
    reference = f"{REGLEMENT}, art. 14(4)"


class vehicule_part_usage_professionnel(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Proportion of the use of the vehicle by the employee in the conduct of employment (0 to 1)"
    reference = f"{REGLEMENT}, art. 14(3)(b)"


class vehicule_part_mois_non_fourni(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Proportion of the month during which the vehicle was not provided for private use (0 to 1)"
    reference = f"{REGLEMENT}, art. 14(3)(c)"


class vehicule_paiement_salarie(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Payment made by the employee for the use of the vehicle or its maintenance and running costs (birr)"
    reference = f"{REGLEMENT}, art. 14(3)(a)"


class avantage_vehicule(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Value of the vehicle fringe benefit for the month (birr)"
    reference = f"{REGLEMENT}, art. 14"
    documentation = (
        """
    (A x 5%) / 12, A being the cost of the vehicle, halved when the employer has held it for more than five years
    (art. 14(2) and (4)). The text lists three reductions without saying how to combine them (art. 14(3)): the
    model applies the two proportions (business use, part of the month without the vehicle) to the value, then
    deducts the employee's payment, without going below zero.
    """
        + AVANT_2016
    )

    def formula_2016_07(person, period, parameters):
        p = parameters(date_bareme(period)).impot_revenu_emploi.avantages_en_nature.vehicule
        cout = person("vehicule_cout", period) * where(
            person("vehicule_detenu_plus_5_ans", period), p.part_cout_plus_5_ans, 1
        )
        valeur = (
            cout
            * p.taux_annuel
            / 12
            * (1 - person("vehicule_part_usage_professionnel", period))
            * (1 - person("vehicule_part_mois_non_fourni", period))
        )
        return max_(0, valeur - person("vehicule_paiement_salarie", period))


class biens_services_prix_vente_normal(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Normal selling price of the property or services supplied to the employee, when the employer supplies "
        "them to customers in the ordinary course of business (birr)"
    )
    reference = f"{REGLEMENT}, art. 16(2)(a) and 16(4)"


class biens_services_cout_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Cost to the employer of acquiring the property or services supplied to the employee, in any other case (birr)"
    )
    reference = f"{REGLEMENT}, art. 16(2)(b)"


class biens_services_paiement_salarie(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Payment made by the employee for the property or services (birr)"
    reference = f"{REGLEMENT}, art. 16(3)"


class avantage_biens_services(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Value of the property or services fringe benefit for the month (birr)"
    reference = f"{REGLEMENT}, art. 16"
    documentation = (
        """
    75% of the normal selling price if the employer supplies the property or services to customers in the ordinary
    course of business (for an airline, the standard economy fare), the cost to the employer otherwise
    (art. 16(2), (4)); reduced by the employee's payment (art. 16(3)). The model uses the selling price when it is
    entered, the cost otherwise.
    """
        + AVANT_2016
    )

    def formula_2016_07(person, period, parameters):
        part = parameters(date_bareme(period)).impot_revenu_emploi.avantages_en_nature.biens_services_part_prix
        prix = person("biens_services_prix_vente_normal", period)
        valeur = where(prix > 0, part * prix, person("biens_services_cout_employeur", period))
        return max_(0, valeur - person("biens_services_paiement_salarie", period))


class pret_interets_taux_marche(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Interest that would have been paid on the employer's loan for the month at the market lending rate (birr)"
    reference = f"{REGLEMENT}, art. 12(2)"


class pret_interets_payes(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Interest paid by the employee on the employer's loan for the month (birr)"
    reference = f"{REGLEMENT}, art. 12(2)"


class avantage_pret_taux_reduit(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Value of the discounted interest loan fringe benefit for the month (birr)"
    reference = f"{REGLEMENT}, art. 12"
    documentation = (
        "Interest at the market lending rate less the interest paid by the employee (art. 12(2))." + AVANT_2016
    )

    def formula_2016_07(person, period):
        return max_(0, person("pret_interets_taux_marche", period) - person("pret_interets_payes", period))


class autres_avantages_en_nature(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Value of the other fringe benefits, net of the employee's payments (birr): debt waiver, household "
        "personnel, housing, meals, private expenditure, employee shares, residual benefit"
    )
    reference = f"{REGLEMENT}, art. 9-11, 13, 15, 17 and 18"
    documentation = """
    Valued by the user: amount waived (art. 9), pay of the household personnel (art. 10), market rent of the housing
    owned by the employer or rent paid if leased (art. 11), cost of the meals (art. 13), private expenditure
    paid (art. 15), shares (art. 17), fair market value (art. 18); each less the employee's payment. The benefits
    excluded by art. 8(2) and 8(4) (exempt income, minor benefits, canteen open to all, housing in a remote area for
    a non-managerial employee, mobile phone, tuition, security guard, meals of hotel and restaurant staff,
    uniforms) are not to be entered.
    """


class avantages_en_nature(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Total value of the fringe benefits of the month, included in employment income (birr)"
    reference = [
        "Federal Income Tax Proclamation No. 979/2016, art. 12(1)(b) and 12(4)",
        f"{REGLEMENT}, art. 8-18",
    ]

    def formula_2016_07(person, period):
        return (
            person("avantage_vehicule", period)
            + person("avantage_biens_services", period)
            + person("avantage_pret_taux_reduit", period)
            + person("autres_avantages_en_nature", period)
        )
