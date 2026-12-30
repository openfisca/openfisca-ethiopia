# OpenFisca Ethiopia

OpenFisca model of the Ethiopian tax and benefit system (MOD-18).

Version 0.6 covers the federal **tax on employment income** (Schedule A): the monthly schedule of the
Income Tax Proclamation No. 286/2002 (from 8 July 2002), of the Federal Income Tax Proclamation No. 979/2016
(from 8 July 2016) and of the Income Tax (Amendment) Proclamation No. 1395/2025 (from 8 July 2025); the aggregation
of Nehassie and Pagumen into one tax month (286/2002, art. 10(2); 979/2016, art. 10(4)); the cap of 15% of the
monthly employment income on the exempt employer's pension contribution (286/2002, art. 13(b); 979/2016,
art. 65(1)(c)); the caps on exempt allowances of the Minister of Finance's Directive No. 200/2013 (transport,
per diem, hazardous working conditions; from 9 April 2019); the valuation of fringe benefits of the Federal Income
Tax Regulation No. 410/2017 (vehicle, property or services, discounted loan, other benefits valued by the user) and
the cap of the tax on fringe benefits at 10% of the salary (art. 19; from 8 July 2016); the **contributions to
the federal pension schemes**, employee and employer, for the civil service, the military and police and private
organisations (Proclamations 345/2003, 714/2011, 715/2011, 1267/2022 and 1268/2022, from 8 June 2003); the
**value added tax** borne by households on their purchases, entered tax included and classified by the user
(standard rate of Proclamations 285/2002 and 1341/2024 from 15 January 2003; electricity and water exempt without
limit, then up to 200 kWh and 15 cubic metres a month under Directive No. 1021/2024), with the registration
threshold as a parameter; the **tax on business income** (Schedule C) of bodies (30%) and other persons (annual
schedule), with the categories A/B/C of taxpayers and, from 8 July 2025, the alternative minimum tax and the tax on
gross sales of category B (Proclamations 286/2002, 979/2016, 1395/2025; tax year beginning on 8 July). A period is a Gregorian
month standing for the Ethiopian pay month that begins in it, its parameters read on the 12th; Pagumen income is
entered on the period of Nehassie (August). Not yet coded: the allowance for a hardship place of work, the rules
on allowances and fringe benefits before the dates above, the pension schemes before 2003, the presumptive tax of category C, the turnover tax, excise taxes, the list of exempt
supplies (left to the user's classification) and the other schemes of the guide.

Every parameter value cites the Proclamation that sets it, with its reference in the *Federal Negarit Gazette*,
as established in the [Ethiopia policy guide](https://public-policy-guides.github.io/ethiopia/en/).

## Install and test

```sh
uv sync --extra dev
uv run openfisca test --country-package openfisca_ethiopia tests
```

## License

AGPL-3.0.
