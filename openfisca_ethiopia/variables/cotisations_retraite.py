"""Contributions to the federal pension schemes (public servants and private organisation employees)."""

from openfisca_core.errors import ParameterNotFoundError
from openfisca_core.indexed_enums import Enum
from openfisca_core.model_api import MONTH, Variable, select

from openfisca_ethiopia.dates import date_bareme
from openfisca_ethiopia.entities import Person

PUBLIC = [
    "Public Servants' Pensions Proclamation No. 345/2003, art. 5-6",
    "Public Servants' Pension Proclamation No. 714/2011, art. 10-11 and 59(2)",
    "Public Servants' Pension Proclamation No. 1267/2022, art. 10-11",
]
PRIVE = [
    "Private Organization Employees' Pension Proclamation No. 715/2011, art. 10 and 57(2), 57(6)(a)",
    "Private Organization Employees' Pension Proclamation No. 1268/2022, art. 10",
]
DOCUMENTATION = """
    Rate of the scheme times the salary of the month (variable salaire: monthly salary for regular working hours,
    before income tax; 1267/2022, art. 2(16); 1268/2022, art. 2(7)). The rate is the one in force on the 12th of the
    Gregorian month (openfisca_ethiopia.dates): a change on 24 June (steps of 2012-2014) or on 18 March 2022
    applies from the next period. Before 8 June 2003 no rate is entered; private organisation employees contribute
    from 8 July 2011 (715/2011, art. 57(6)(a)), the model returning 0 before.
    """


class RegimeRetraite(Enum):
    aucun = "Not covered by a federal pension scheme"
    fonction_publique_civile = "Civil service pension fund (public servants)"
    militaires_police = "Military and police service pension fund"
    prive = "Private organisation employees' pension fund"


class regime_retraite(Variable):
    value_type = Enum
    possible_values = RegimeRetraite
    default_value = RegimeRetraite.aucun
    entity = Person
    definition_period = MONTH
    label = "Federal pension scheme of the employee"
    reference = PUBLIC + PRIVE


def _taux(person, period, parameters, cotisant):
    p = parameters(date_bareme(period)).cotisations_retraite
    regime = person("regime_retraite", period)
    conditions = [
        regime == RegimeRetraite.fonction_publique_civile,
        regime == RegimeRetraite.militaires_police,
    ]
    taux = [p.fonction_publique_civile[cotisant], p.militaires_police[cotisant]]
    try:
        taux_prive = p.prive[cotisant]
    except ParameterNotFoundError:  # no private scheme before 8 July 2011
        pass
    else:
        conditions.append(regime == RegimeRetraite.prive)
        taux.append(taux_prive)
    return select(conditions, taux, default=0)


class cotisation_retraite_salarie(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Employee's contribution to the federal pension scheme (birr), not deductible from income tax"
    reference = PUBLIC + PRIVE
    documentation = DOCUMENTATION

    def formula_2003_06(person, period, parameters):
        return _taux(person, period, parameters, "salarie") * person("salaire", period)


class cotisation_retraite_employeur(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = (
        "Employer's contribution to a pension, provident or other retirement fund for the employee (birr); "
        "on the month of Nehassie, contributions of Nehassie and Pagumen"
    )
    reference = PUBLIC + PRIVE + ["Federal Income Tax Proclamation No. 979/2016, art. 65(1)(c)"]
    documentation = (
        DOCUMENTATION
        + """
    The formula covers the federal schemes; a contribution to another fund (provident fund), or the contribution
    on the salary of Pagumen, is to be entered directly, as the whole amount of the month. Read literally, the
    cap of 979/2016, art. 65(1)(c) makes the employer's 33% of the military and police fund taxable above 15% of
    the employment income (cotisation_retraite_employeur_imposable); no text read exempts it otherwise.
    """
    )

    def formula_2003_06(person, period, parameters):
        return _taux(person, period, parameters, "employeur") * person("salaire", period)
