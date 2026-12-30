"""Allowances of employees and their exempt part (Directive No. 200/2013, in force from 9 April 2019)."""

from openfisca_core.indexed_enums import Enum
from openfisca_core.model_api import MONTH, Variable, max_, min_, where

from openfisca_ethiopia.entities import Person
from openfisca_ethiopia.dates import date_bareme

DIRECTIVE = "Directive No. 200/2013 on the implementation of income exempt from income tax"
AVANT_2019 = """
    Before 9 April 2019 (ERCA directives 21/2001 and 102/2007, not read) the formula returns 0: the taxable part of
    the allowances is then to be entered in autres_revenus_emploi.
    """


class salaire(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Monthly salary (birr): pay of the position, excluding allowances and benefits"
    reference = f"{DIRECTIVE}, art. 3(a); Regulation No. 410/2017, art. 19(2)"


class indemnite_transport_itinerant(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Transport allowance, or fuel paid in cash, of an employee whose work requires moving from place to place (birr)"
    reference = f"{DIRECTIVE}, art. 5(1)-(2)"


class indemnite_transport_domicile_travail(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Transport allowance, or fuel paid in cash, between home and workplace (birr)"
    reference = f"{DIRECTIVE}, art. 5(3)-(4)"


class per_diem(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Per diem paid in the month for travel in the country (birr)"
    reference = f"{DIRECTIVE}, art. 6(1)"


class indemnite_penibilite_conditions(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Allowance for hazardous working conditions (birr)"
    reference = f"{DIRECTIVE}, art. 8"


class per_diem_jours(Variable):
    value_type = int
    entity = Person
    definition_period = MONTH
    label = "Number of days of travel covered by the per diem of the month"
    reference = f"{DIRECTIVE}, art. 3(c) and 6(1)"


class per_diem_hebergement_rembourse(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Lodging reimbursed on receipt: the per diem covers meals and incidentals only"
    reference = f"{DIRECTIVE}, art. 6(1)(b) and 6(1)(d)"


class dirigeant(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Manager or deputy manager of the organisation"
    reference = f"{DIRECTIVE}, art. 6(1)(c)-(d)"


class per_diem_administration_publique(Variable):
    value_type = bool
    entity = Person
    definition_period = MONTH
    label = "Per diem paid by a public body for travel beyond 25 km from the usual place of work: wholly exempt"
    reference = f"{DIRECTIVE}, art. 6(4)"


class DegrePenibilite(Enum):
    sans_preuve = "Degree of harm not evidenced or not measurable"
    faible = "Low harm"
    moyen = "Medium harm"
    eleve = "High harm"


class degre_penibilite_conditions(Variable):
    value_type = Enum
    possible_values = DegrePenibilite
    default_value = DegrePenibilite.sans_preuve
    entity = Person
    definition_period = MONTH
    label = "Degree of harm of the hazardous working conditions"
    reference = f"{DIRECTIVE}, art. 8(2)-(4)"


class indemnites_imposables(Variable):
    value_type = float
    entity = Person
    definition_period = MONTH
    label = "Allowances paid above the caps of Directive 200/2013, taxable (birr)"
    reference = f"{DIRECTIVE}, art. 5, 6, 8 and 11"
    documentation = (
        """
    Each allowance is taxable above its cap (art. 11). Transport of an itinerant employee: a quarter of the total
    monthly salary, at most 2,200 birr (art. 5(1)-(2)); home-workplace transport: 600 birr (art. 5(3)-(4)); per
    diem: per day of travel, the higher of a birr amount and a share of the monthly salary, by category
    (art. 6(1)), wholly exempt when paid by a public body (art. 6(4)); hazardous working conditions: 25, 40 or 60%
    of the monthly salary by degree of harm, 25% without evidence (art. 8(3)-(4)). Not modelled: the allowance
    for a hardship place of work, exempt up to the amount set by the Civil Service Commission (art. 7), and the
    travel costs reimbursed at cost (art. 5(5)).
    """
        + AVANT_2019
    )

    def formula_2019_04(person, period, parameters):
        p = parameters(date_bareme(period)).impot_revenu_emploi.indemnites_exonerees
        salaire = person("salaire", period)

        transport_itinerant = person("indemnite_transport_itinerant", period)
        plafond_itinerant = min_(p.transport_itinerant.part_salaire * salaire, p.transport_itinerant.plafond)
        excedent_itinerant = max_(0, transport_itinerant - plafond_itinerant)

        excedent_domicile = max_(
            0, person("indemnite_transport_domicile_travail", period) - p.transport_domicile_travail
        )

        pd = p.per_diem
        repas = person("per_diem_hebergement_rembourse", period)
        dirigeant = person("dirigeant", period)
        plafond_jour = where(
            dirigeant,
            where(
                repas,
                max_(pd.dirigeant_repas_birr, pd.dirigeant_repas_part_salaire * salaire),
                max_(pd.dirigeant_birr, pd.dirigeant_part_salaire * salaire),
            ),
            where(
                repas,
                max_(pd.repas_birr, pd.repas_part_salaire * salaire),
                max_(pd.general_birr, pd.general_part_salaire * salaire),
            ),
        )
        excedent_per_diem = where(
            person("per_diem_administration_publique", period),
            0,
            max_(0, person("per_diem", period) - plafond_jour * person("per_diem_jours", period)),
        )

        degre = person("degre_penibilite_conditions", period)
        taux_penibilite = p.penibilite_conditions[degre]
        excedent_penibilite = max_(0, person("indemnite_penibilite_conditions", period) - taux_penibilite * salaire)

        return excedent_itinerant + excedent_domicile + excedent_per_diem + excedent_penibilite
