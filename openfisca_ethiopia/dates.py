"""Ethiopian pay months in Gregorian periods."""

NEHASSIE = 8  # Gregorian month in which Nehassie begins (1 Nehassie = 7 August)


def date_bareme(period):
    """Day on which the parameters of a monthly period are read.

    A period is a Gregorian month standing for the Ethiopian month that begins in it. Ethiopian months begin between
    the 6th (Pagumen) and the 12th (Meskerem, after an Ethiopian leap year) day of a Gregorian month and last
    30 days: the 12th always falls within the Ethiopian month that begins in the Gregorian month, so that "2016-07"
    is Hamle 2008 E.C. (from 8 July 2016) and "2019-04" is Miyazia 2011 E.C. (from 9 April 2019).
    """
    return period.start.offset(11, "day")
