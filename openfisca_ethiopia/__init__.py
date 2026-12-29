"""OpenFisca model of Ethiopia. Every parameter value cites the Proclamation that sets it, with its reference in
the Federal Negarit Gazette, as established in the Ethiopia policy guide."""

import os

from openfisca_core.taxbenefitsystems import TaxBenefitSystem

from openfisca_ethiopia import entities

COUNTRY_DIR = os.path.dirname(os.path.abspath(__file__))


class CountryTaxBenefitSystem(TaxBenefitSystem):
    def __init__(self):
        super().__init__(entities.entities)
        self.add_variables_from_directory(os.path.join(COUNTRY_DIR, "variables"))
        self.load_parameters(os.path.join(COUNTRY_DIR, "parameters"))
