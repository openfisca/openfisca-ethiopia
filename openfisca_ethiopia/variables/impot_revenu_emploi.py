from openfisca_core.model_api import MONTH, Variable, max_, min_

from openfisca_ethiopia.dates import NEHASSIE, date_bareme
from openfisca_ethiopia.entities import Person


class autres_revenus_emploi(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Other taxable employment income of the month (birr): wages, bonuses, overtime, taxable allowances not "
        "covered by Directive 200/2013, excluding the employer's pension contribution"
    )
    reference = "Federal Income Tax Proclamation No. 979/2016, art. 12(1)"


class revenu_emploi(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Employment income of the month (birr): salary, other employment income, taxable part of the allowances "
        "and fringe benefits, excluding the employer's pension contribution"
    )
    reference = "Federal Income Tax Proclamation No. 979/2016, art. 10(1)-(3) and 12"
    documentation = """
    Computed from its components; it may also be entered directly, as a whole.
    """

    def formula_2002_07(person, period):
        return (
            person("salaire", period)
            + person("autres_revenus_emploi", period)
            + person("indemnites_imposables", period)
            + person("avantages_en_nature", period)
        )


class revenu_emploi_pagumen(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Employment income attributable to Pagumen (birr), entered on the month of Nehassie (August)"
    reference = [
        "Income Tax Proclamation No. 286/2002, art. 10(2)",
        "Federal Income Tax Proclamation No. 979/2016, art. 10(4)",
    ]
    documentation = """
    Pagumen, the thirteenth Ethiopian month of five or six days, begins on 6 September and has no period of its own
    in the model. Its employment income is entered on the period of Nehassie ("YYYY-08"); entered on another month,
    it is ignored.
    """


class revenu_emploi_mois_fiscal(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Employment income of the tax month (birr): Nehassie and Pagumen aggregated into one month"
    reference = [
        "Income Tax Proclamation No. 286/2002, art. 10(2)",
        "Federal Income Tax Proclamation No. 979/2016, art. 10(4)",
    ]
    documentation = """
    "The employment income attributable to the months of Nehassie and Pagumen shall be aggregated and treated as
    the employment income of a single calendar month" (979/2016, art. 10(4); same rule in 286/2002, art. 10(2)).
    Proclamation 1395/2025 leaves article 10 unchanged.
    """

    def formula_2002_07(person, period):
        revenu = person("revenu_emploi", period)
        if period.start.month == NEHASSIE:
            return revenu + person("revenu_emploi_pagumen", period)
        return revenu


class cotisation_retraite_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Employer's contribution to a pension, provident or other retirement fund for the employee (birr); "
        "on the month of Nehassie, contributions of Nehassie and Pagumen"
    )
    reference = "Federal Income Tax Proclamation No. 979/2016, art. 65(1)(c)"


class cotisation_retraite_employeur_imposable(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Employer's pension contribution above the exempt cap of 15% of the monthly employment income (birr)"
    reference = [
        "Income Tax Proclamation No. 286/2002, art. 13(b)",
        "Federal Income Tax Proclamation No. 979/2016, art. 65(1)(c) (art. 68(1)(c) as renumbered by 1395/2025)",
    ]

    def formula_2002_07(person, period, parameters):
        plafond = parameters(date_bareme(period)).impot_revenu_emploi.plafond_cotisation_retraite_employeur
        cotisation = person("cotisation_retraite_employeur", period)
        return max_(0, cotisation - plafond * person("revenu_emploi_mois_fiscal", period))


class revenu_emploi_imposable(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Taxable employment income of the tax month (birr)"
    reference = [
        "Federal Income Tax Proclamation No. 979/2016, art. 10(2), 10(4) and 65(1)(c)",
    ]

    def formula_2002_07(person, period):
        return person("revenu_emploi_mois_fiscal", period) + person("cotisation_retraite_employeur_imposable", period)


class impot_revenu_emploi(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Tax on employment income withheld for the month (Schedule A, birr)"
    reference = [
        "Income Tax Proclamation No. 286/2002, art. 10-11",
        "Federal Income Tax Proclamation No. 979/2016, art. 10-11",
        "Income Tax (Amendment) Proclamation No. 1395/2025, art. 2(6)",
        "Federal Income Tax Regulation No. 410/2017, art. 19",
    ]
    documentation = """
    A period is a Gregorian month; it stands for the Ethiopian pay month that begins in it, and the parameters are
    read on its 12th day (openfisca_ethiopia.dates), so that "2016-07" is Hamle 2008 E.C., the first month of the
    schedule of Proclamation 979/2016. The period of Nehassie ("YYYY-08") carries the tax on Nehassie and Pagumen
    aggregated (979/2016, art. 10(4)). From 8 July 2016 the tax due because of the fringe benefits cannot exceed
    10% of the salary (Regulation 410/2017, art. 19): the text does not say how to isolate it; the model takes the
    difference between the tax on the taxable income and the tax on the same income without the fringe benefits.
    """

    def formula_2002_07(person, period, parameters):
        bareme = parameters(date_bareme(period)).impot_revenu_emploi.bareme
        return bareme.calc(person("revenu_emploi_imposable", period))

    def formula_2016_07(person, period, parameters):
        p = parameters(date_bareme(period)).impot_revenu_emploi
        imposable = person("revenu_emploi_imposable", period)
        impot = p.bareme.calc(imposable)
        impot_hors_avantages = p.bareme.calc(imposable - person("avantages_en_nature", period))
        plafond = impot_hors_avantages + p.avantages_en_nature.plafond_impot_part_salaire * person("salaire", period)
        return min_(impot, plafond)
