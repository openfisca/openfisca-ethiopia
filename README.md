# OpenFisca Ethiopia

OpenFisca model of the Ethiopian tax and benefit system (MOD-18).

Version 0.2 covers the federal **tax on employment income** (Schedule A): the monthly schedule of the
Income Tax Proclamation No. 286/2002 (from 8 July 2002), of the Federal Income Tax Proclamation No. 979/2016
(from 8 July 2016) and of the Income Tax (Amendment) Proclamation No. 1395/2025 (from 8 July 2025); the aggregation
of Nehassie and Pagumen into one tax month (286/2002, art. 10(2); 979/2016, art. 10(4)); the cap of 15% of the
monthly employment income on the exempt employer's pension contribution (286/2002, art. 13(b); 979/2016,
art. 65(1)(c)). A period is a Gregorian month standing for the Ethiopian pay month that begins in it; Pagumen
income is entered on the period of Nehassie (August). Not yet coded: the exempt allowances and benefits in kind,
pension contributions, value added tax and the other schemes of the guide.

Every parameter value cites the Proclamation that sets it, with its reference in the *Federal Negarit Gazette*,
as established in the [Ethiopia policy guide](https://public-policy-guides.github.io/ethiopia/en/).

## Install and test

```sh
uv sync --extra dev
uv run openfisca test --country-package openfisca_ethiopia tests
```

## License

AGPL-3.0.
