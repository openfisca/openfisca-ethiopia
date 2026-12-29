# OpenFisca Ethiopia

OpenFisca model of the Ethiopian tax and benefit system (MOD-18).

Version 0.1 (lot 1) covers the federal **tax on employment income** (Schedule A): the monthly schedule of the
Income Tax Proclamation No. 286/2002 (from 8 July 2002), of the Federal Income Tax Proclamation No. 979/2016
(from 8 July 2016) and of the Income Tax (Amendment) Proclamation No. 1395/2025 (from 8 July 2025). A period is a
Gregorian month standing for the Ethiopian pay month that begins in it. Not yet coded: the aggregation of Nehassie
and Pagumen into one month, the exempt allowances and benefits in kind, the cap on the employer's pension
contribution, pension contributions, value added tax and the other schemes of the guide.

Every parameter value cites the Proclamation that sets it, with its reference in the *Federal Negarit Gazette*,
as established in the [Ethiopia policy guide](https://public-policy-guides.github.io/ethiopia/en/).

## Install and test

```sh
uv sync --extra dev
uv run openfisca test --country-package openfisca_ethiopia tests
```

## License

AGPL-3.0.
