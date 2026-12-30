from openfisca_core.model_api import MONTH, Variable, max_

from openfisca_ethiopia.entities import Person

NEHASSIE = 8  # Gregorian month in which Nehassie begins (1 Nehassie = 7 August)


def date_bareme(period):
    """Day on which the parameters are read: the 8th of the month, so that "2016-07" is Hamle 2008 E.C."""
    return period.start.offset(7, "day")


class revenu_emploi(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Employment income of the month (birr): salary, wages, allowances and benefits that are not exempt, "
        "excluding the employer's pension contribution"
    )
    reference = "Federal Income Tax Proclamation No. 979/2016, art. 10(1)-(3)"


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
    ]
    documentation = """
    A period is a Gregorian month; it stands for the Ethiopian pay month that begins in it (each Ethiopian month
    begins between the 7th and the 12th day of a Gregorian month; Hamle, which opens the fiscal year, on 8 July).
    The schedule is therefore read on the 8th day of the month, so that "2016-07" is Hamle 2008 E.C., the first
    month of the schedule of Proclamation 979/2016. The period of Nehassie ("YYYY-08") carries the tax on
    Nehassie and Pagumen aggregated (979/2016, art. 10(4)).
    """

    def formula_2002_07(person, period, parameters):
        bareme = parameters(date_bareme(period)).impot_revenu_emploi.bareme
        return bareme.calc(person("revenu_emploi_imposable", period))
