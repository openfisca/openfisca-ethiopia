from openfisca_core.model_api import MONTH, Variable

from openfisca_ethiopia.entities import Person


class revenu_emploi(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Total employment income of the month (birr): salary, wages, allowances and benefits that are not exempt; "
        "the employer's pension contribution above 15% of the monthly income is to be included by the user"
    )
    reference = "Federal Income Tax Proclamation No. 979/2016, art. 10(1)-(3) and 65(1)(c)"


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
    month of the schedule of Proclamation 979/2016. The aggregation of Nehassie and Pagumen into one month
    (979/2016, art. 10(4)) is not modelled.
    """

    def formula_2002_07(person, period, parameters):
        bareme = parameters(period.start.offset(7, "day")).impot_revenu_emploi.bareme
        return bareme.calc(person("revenu_emploi", period))
