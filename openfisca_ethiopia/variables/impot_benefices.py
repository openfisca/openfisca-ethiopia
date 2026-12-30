"""Tax on business income (Schedule C): Proclamations 286/2002, 979/2016 and 1395/2025."""

from openfisca_core.errors import ParameterNotFoundError
from openfisca_core.indexed_enums import Enum
from openfisca_core.model_api import YEAR, Variable, max_, not_, select, where

from openfisca_ethiopia.dates import date_bareme
from openfisca_ethiopia.entities import Person

TEXTES = [
    "Income Tax Proclamation No. 286/2002, art. 17-19",
    "Council of Ministers Income Tax Regulations No. 78/2002, art. 18",
    "Federal Income Tax Proclamation No. 979/2016, art. 3 and 18-19",
    "Income Tax (Amendment) Proclamation No. 1395/2025, art. 2(2), (10), (11) and (15)",
]
DOCUMENTATION = """
    A person here stands for a business taxpayer, a body (personne_morale) or another person. The period is the
    tax year beginning on 8 July (1 Hamle), written "year:YYYY-07"; its parameters are read on 12 July
    (openfisca_ethiopia.dates). Not modelled: the presumptive assessment of category C taxpayers under Regulation
    78/2002, art. 21 and the schedule of Regulation 410/2017 (approximation: their tax is computed here with the
    rate schedule on the taxable income they would declare), the 25% rate of mining licensees and petroleum contractors (979/2016, art. 37(3)), the tax on
    windfall profits (693/2010), the credit of the minimum tax (1395/2025, art. 23(5)).
    """


class CategorieContribuable(Enum):
    a = "Category A"
    b = "Category B"
    c = "Category C"


class personne_morale(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = "The business taxpayer is a body (company, public enterprise...)"
    reference = TEXTES


class chiffre_affaires_entreprise(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Annual turnover (gross receipts) of the business"
    unit = "currency-ETB"
    reference = TEXTES


class benefice_imposable_entreprise(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Taxable business income of the tax year"
    unit = "currency-ETB"
    reference = TEXTES
    documentation = "Taxable income determined from the profit and loss account (979/2016, art. 18), losses at 0."


class exclu_impot_ventes_brutes(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = "Category B taxpayer outside the tax on gross sales (professional services, VAT-registered, or net income elected)"
    reference = ["Income Tax (Amendment) Proclamation No. 1395/2025, art. 2(15), new art. 50(4)"]


class categorie_contribuable(Variable):
    value_type = Enum
    possible_values = CategorieContribuable
    default_value = CategorieContribuable.c
    entity = Person
    definition_period = YEAR
    label = "Category of the business taxpayer"
    reference = TEXTES[1:]
    documentation = DOCUMENTATION

    def formula(person, period, parameters):
        p = parameters(date_bareme(period)).impot_benefices.categories
        ca = person("chiffre_affaires_entreprise", period)
        a = person("personne_morale", period) + (ca >= p.seuil_a)
        try:
            seuil_b = p.seuil_b
        except ParameterNotFoundError:  # category C abolished from 8 July 2025
            return where(a, CategorieContribuable.a, CategorieContribuable.b)
        b = where(p.seuil_b_inclus, ca >= seuil_b, ca > seuil_b)
        return select([a, b], [CategorieContribuable.a, CategorieContribuable.b], default=CategorieContribuable.c)


class impot_benefices_bareme(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Tax on the taxable business income (30% for a body, schedule for another person)"
    unit = "currency-ETB"
    reference = TEXTES
    documentation = DOCUMENTATION

    def formula(person, period, parameters):
        p = parameters(date_bareme(period)).impot_benefices
        benefice = max_(person("benefice_imposable_entreprise", period), 0)
        return where(
            person("personne_morale", period),
            benefice * p.taux_personnes_morales,
            p.bareme_personnes_physiques.calc(benefice),
        )


class regime_ventes_brutes(Variable):
    value_type = bool
    entity = Person
    definition_period = YEAR
    label = "Taxed on annual gross sales (category B, from 8 July 2025)"
    reference = ["Income Tax (Amendment) Proclamation No. 1395/2025, art. 2(15), new art. 50"]

    def formula_2025_07_01(person, period):
        categorie = person("categorie_contribuable", period)
        return (categorie == CategorieContribuable.b) * not_(person("exclu_impot_ventes_brutes", period))


class impot_ventes_brutes(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Tax on annual gross sales of a category B taxpayer"
    unit = "currency-ETB"
    reference = ["Income Tax (Amendment) Proclamation No. 1395/2025, art. 2(15), new art. 50"]
    documentation = "Rate of the bracket applied to the whole gross receipts (the text does not say otherwise)."

    def formula_2025_07_01(person, period, parameters):
        taux = parameters(date_bareme(period)).impot_benefices.taux_ventes_brutes
        ca = max_(person("chiffre_affaires_entreprise", period), 0)
        return person("regime_ventes_brutes", period) * ca * taux.calc(ca, right=True)


class impot_minimum_alternatif(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Alternative minimum tax due beyond the tax on business income"
    unit = "currency-ETB"
    reference = ["Income Tax (Amendment) Proclamation No. 1395/2025, art. 2(11), new art. 23"]
    documentation = """
        2.5% of the turnover, reduced by the tax on business income of the year (art. 23(1)-(3)); not due under
        the tax on gross sales (art. 23(4)).
        """

    def formula_2025_07_01(person, period, parameters):
        taux = parameters(date_bareme(period)).impot_benefices.impot_minimum
        ca = max_(person("chiffre_affaires_entreprise", period), 0)
        minimum = max_(taux * ca - person("impot_benefices_bareme", period), 0)
        return not_(person("regime_ventes_brutes", period)) * minimum


class impot_benefices_entreprise(Variable):
    value_type = float
    entity = Person
    definition_period = YEAR
    label = "Tax on business income (Schedule C), minimum tax or tax on gross sales included"
    unit = "currency-ETB"
    reference = TEXTES
    documentation = DOCUMENTATION

    def formula(person, period):
        return where(
            person("regime_ventes_brutes", period),
            person("impot_ventes_brutes", period),
            person("impot_benefices_bareme", period) + person("impot_minimum_alternatif", period),
        )
