"""Value added tax borne by households on their purchases (Proclamations 285/2002 and 1341/2024)."""

from openfisca_core.errors import ParameterNotFoundError
from openfisca_core.model_api import MONTH, Variable, max_, where

from openfisca_ethiopia.dates import date_bareme
from openfisca_ethiopia.entities import Household

TEXTES = [
    "Value Added Tax Proclamation No. 285/2002, art. 7-8",
    "Value Added Tax Proclamation No. 1341/2024, art. 8-12 and Schedules 1-2",
]
ELECTRICITE_EAU = TEXTES + [
    "Directive No. 1021/2024 (electricity and water for domestic use exempt from VAT), art. 2(1)",
]
DOCUMENTATION = """
    Expenditure is entered tax included, as recorded by household surveys; the tax it contains is expenditure x
    rate / (1 + rate). The user classifies the purchases: only those made from registered sellers and subject to the
    standard rate go into depenses_tva_taux_normal; zero-rated and exempt supplies (Schedules 1-2 of 1341/2024,
    art. 7(2) and 8 of 285/2002, regulations and directives) and purchases from unregistered sellers bear no VAT.
    Parameters read on the 12th of the Gregorian month (openfisca_ethiopia.dates); no VAT before 15 January 2003.
    """


def _taux(period, parameters):
    try:
        return parameters(date_bareme(period)).tva.taux_normal
    except ParameterNotFoundError:  # before 15 January 2003
        return 0


def _tva_avec_plafond(household, period, parameters, consommation, depenses, plafond):
    """Tax contained in a bill whose consumption up to the ceiling is exempt and the excess taxable.

    With a price p excluding tax, the bill is D = p x q + t x p x excess, so that the tax t x p x excess is
    D x t x excess / (q + t x excess).
    """
    taux = _taux(period, parameters)
    try:
        plafond = parameters(date_bareme(period)).tva.electricite_eau[plafond]
    except ParameterNotFoundError:  # exemption without limit (285/2002, art. 8(2)(i)) or no VAT
        return household.empty_array()
    q = household(consommation, period)
    d = household(depenses, period)
    excedent = max_(q - plafond, 0)
    denominateur = q + taux * excedent
    return where(denominateur > 0, d * taux * excedent / where(denominateur > 0, denominateur, 1), 0)


class depenses_tva_taux_normal(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "Purchases from VAT-registered sellers subject to the standard rate, tax included"
    unit = "currency-ETB"
    reference = TEXTES
    documentation = DOCUMENTATION


class tva_taux_normal(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "VAT contained in the purchases subject to the standard rate"
    unit = "currency-ETB"
    reference = TEXTES
    documentation = DOCUMENTATION

    def formula(household, period, parameters):
        taux = _taux(period, parameters)
        return household("depenses_tva_taux_normal", period) * taux / (1 + taux)


class consommation_electricite(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "Electricity consumed for domestic use in the month (kWh)"
    unit = "kWh"
    reference = ELECTRICITE_EAU


class depenses_electricite(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "Electricity bill for domestic use, tax included"
    unit = "currency-ETB"
    reference = ELECTRICITE_EAU


class tva_electricite(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "VAT contained in the electricity bill"
    unit = "currency-ETB"
    reference = ELECTRICITE_EAU
    documentation = """
        Exempt without limit under 285/2002 (art. 8(2)(i)) and until Directive 1021/2024 (5 September 2024); then
        the first 200 kWh of the month are exempt and the excess bears the standard rate.
        """

    def formula(household, period, parameters):
        return _tva_avec_plafond(
            household, period, parameters, "consommation_electricite", "depenses_electricite", "plafond_electricite"
        )


class consommation_eau(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "Water consumed for domestic use in the month, bottled water excluded (cubic metres)"
    unit = "m3"
    reference = ELECTRICITE_EAU


class depenses_eau(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "Water bill for domestic use, bottled water excluded, tax included"
    unit = "currency-ETB"
    reference = ELECTRICITE_EAU


class tva_eau(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "VAT contained in the water bill"
    unit = "currency-ETB"
    reference = ELECTRICITE_EAU
    documentation = """
        Exempt without limit under 285/2002 (art. 8(2)(i)) and until Directive 1021/2024 (5 September 2024); then
        the first 15 cubic metres of the month are exempt and the excess bears the standard rate.
        """

    def formula(household, period, parameters):
        return _tva_avec_plafond(household, period, parameters, "consommation_eau", "depenses_eau", "plafond_eau")


class tva(Variable):
    value_type = float
    entity = Household
    definition_period = MONTH
    label = "Value added tax borne by the household on its purchases"
    unit = "currency-ETB"
    reference = ELECTRICITE_EAU
    documentation = DOCUMENTATION

    def formula(household, period):
        return (
            household("tva_taux_normal", period) + household("tva_electricite", period) + household("tva_eau", period)
        )
