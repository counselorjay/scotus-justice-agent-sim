# Retrieval QA v1

This report audits the current best prediction run for weak cases. It focuses on whether the retrieval layer is giving each justice-agent diverse, relevant source material or repetitive/weak evidence.

## Mallory v. Norfolk Southern Railway Co.

- Case ID: `mallory_v_norfolk_southern_2023`
- Accuracy: 4/9 (44.4%)
- Wrong justices: clarence_thomas, ketanji_brown_jackson, neil_gorsuch, samuel_alito, sonia_sotomayor
- Retrieved source slots: 45
- Unique retrieved sources: 23
- Duplicate slot rate: 48.9%
- Source roles: [('other', 40), ('lower_court_opinion', 5)]
- Source domains: [('www.supremecourt.gov', 40), ('media.ca7.uscourts.gov', 5)]

Top repeated titles:
- 5x Bristol-Myers Squibb Co. v. Superior Court of Cal., San Francisco Cty.
- 5x North Carolina Dept. of Revenue v. Kimberley Rice Kaestner 1992 Family Trust
- 5x Ford Motor Co. v. Montana Eighth Judicial Dist.
- 5x National Pork Producers Council v. Ross
- 3x Knick v. Township of Scott

Justice-level retrieval:

| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |
|---|---|---|---:|---:|---|
| amy_coney_barrett | company | company | yes | 5/5 | PMT Machinery Sales, Inc. v. Yama Seiki USA, Inc. (2019-10-28); Reginald Pittman v. Madison County, Illinois (2020-08-14) |
| brett_kavanaugh | company | company | yes | 4/5 | Coinbase, Inc. v. Bielski (2023-06-23); TransUnion LLC v. Ramirez (2021-06-25) |
| clarence_thomas | company | plaintiff | no | 4/5 | Ohio Adjutant General's Dept. v. FLRA (2023-05-18); TC Heartland LLC v. Kraft Foods Group Brands LLC (2017-05-22) |
| elena_kagan | company | company | yes | 1/5 | Ford Motor Co. v. Montana Eighth Judicial Dist. (2021-03-25); Ford Motor Co. v. Montana Eighth Judicial Dist. (2021-03-25) |
| john_roberts | company | company | yes | 3/5 | Knick v. Township of Scott (2019-06-21); Knick v. Township of Scott (2019-06-21) |
| ketanji_brown_jackson | company | plaintiff | no | 2/5 | MOAC Mall Holdings LLC v. Transform Holdco LLC (2023-04-19); Santos-Zacaria v. Garland (2023-05-11) |
| neil_gorsuch | company | plaintiff | no | 2/5 | National Pork Producers Council v. Ross (2023-05-11); National Pork Producers Council v. Ross (2023-05-11) |
| samuel_alito | company | plaintiff | no | 1/5 | Bristol-Myers Squibb Co. v. Superior Court of Cal., San Francisco Cty. (2017-06-19); Bristol-Myers Squibb Co. v. Superior Court of Cal., San Francisco Cty. (2017-06-19) |
| sonia_sotomayor | company | plaintiff | no | 1/5 | North Carolina Dept. of Revenue v. Kimberley Rice Kaestner 1992 Family Trust (2019-06-21); North Carolina Dept. of Revenue v. Kimberley Rice Kaestner 1992 Family Trust (2019-06-21) |

## Consumer Financial Protection Bureau v. Community Financial Services Association of America

- Case ID: `cfpb_v_community_financial_2024`
- Accuracy: 5/9 (55.6%)
- Wrong justices: amy_coney_barrett, brett_kavanaugh, clarence_thomas, samuel_alito
- Retrieved source slots: 45
- Unique retrieved sources: 29
- Duplicate slot rate: 35.6%
- Source roles: [('other', 39), ('lower_court_opinion', 5), ('testimony', 1)]
- Source domains: [('www.supremecourt.gov', 39), ('media.ca7.uscourts.gov', 5), ('www.congress.gov', 1)]

Top repeated titles:
- 5x Seila Law LLC v. Consumer Financial Protection Bureau
- 5x Collins v. Yellen
- 4x Axon Enterprise, Inc. v. FTC
- 4x Barr v. American Assn. of Political Consultants, Inc.
- 3x Rotkiske v. Klemm

Justice-level retrieval:

| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |
|---|---|---|---:|---:|---|
| amy_coney_barrett | challengers | cfpb | no | 5/5 | PMT Machinery Sales, Inc. v. Yama Seiki USA, Inc. (2019-10-28); Ronald Crosby v. City of Chicago (2020-02-05) |
| brett_kavanaugh | challengers | cfpb | no | 2/5 | Barr v. American Assn. of Political Consultants, Inc. (2020-07-06); Barr v. American Assn. of Political Consultants, Inc. (2020-07-06) |
| clarence_thomas | challengers | cfpb | no | 2/5 | Rotkiske v. Klemm (2019-12-10); Rotkiske v. Klemm (2019-12-10) |
| elena_kagan | cfpb | cfpb | yes | 3/5 | Axon Enterprise, Inc. v. FTC (2023-04-14); Axon Enterprise, Inc. v. FTC (2023-04-14) |
| john_roberts | cfpb | cfpb | yes | 4/5 | Seila Law LLC v. Consumer Financial Protection Bureau (2020-06-29); Seila Law LLC v. Consumer Financial Protection Bureau (2020-06-29) |
| ketanji_brown_jackson | cfpb | cfpb | yes | 3/5 | Health and Hospital Corporation of Marion Cty. v. Talevski (2023-06-08); Health and Hospital Corporation of Marion Cty. v. Talevski (2023-06-08) |
| neil_gorsuch | challengers | challengers | yes | 3/5 | Department of Agriculture Rural Development Rural Housing Service v. Kirtz (2024-02-08); Department of Agriculture Rural Development Rural Housing Service v. Kirtz (2024-02-08) |
| samuel_alito | cfpb | challengers | no | 5/5 | Collins v. Yellen (2021-06-23); Collins v. Yellen (2021-06-23) |
| sonia_sotomayor | cfpb | cfpb | yes | 2/5 | Maine Community Health Options v. United States (2020-04-27); Maine Community Health Options v. United States (2020-04-27) |

## Harrington v. Purdue Pharma L.P.

- Case ID: `harrington_v_purdue_pharma_2024`
- Accuracy: 5/9 (55.6%)
- Wrong justices: brett_kavanaugh, elena_kagan, john_roberts, sonia_sotomayor
- Retrieved source slots: 45
- Unique retrieved sources: 32
- Duplicate slot rate: 28.9%
- Source roles: [('other', 40), ('lower_court_opinion', 5)]
- Source domains: [('www.supremecourt.gov', 40), ('media.ca7.uscourts.gov', 5)]

Top repeated titles:
- 5x Truck Insurance Exchange v. Kaiser Gypsum Co.
- 4x Seila Law LLC v. Consumer Financial Protection Bureau
- 4x Department of Education v. Brown
- 4x United States Trustee v. John Q. Hammons Fall 2006, LLC
- 3x Financial Oversight and Management Bd. for P. R. v. Centro De Periodismo Investigativo, Inc.

Justice-level retrieval:

| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |
|---|---|---|---:|---:|---|
| amy_coney_barrett | trustee | trustee | yes | 5/5 | VHC, Inc. v. CIR (2020-08-06); PMT Machinery Sales, Inc. v. Yama Seiki USA, Inc. (2019-10-28) |
| brett_kavanaugh | trustee | debtors | no | 4/5 | Turkiye Halk Bankasi A.S. v. United States (2023-04-19); FDA v. Alliance for Hippocratic Medicine (2024-06-13) |
| clarence_thomas | trustee | trustee | yes | 5/5 | Rotkiske v. Klemm (2019-12-10); Jones v. Hendrix (2023-06-22) |
| elena_kagan | trustee | debtors | no | 3/5 | Financial Oversight and Management Bd. for P. R. v. Centro De Periodismo Investigativo, Inc. (2023-05-11); Financial Oversight and Management Bd. for P. R. v. Centro De Periodismo Investigativo, Inc. (2023-05-11) |
| john_roberts | trustee | debtors | no | 5/5 | Polselli v. IRS (2023-05-18); Seila Law LLC v. Consumer Financial Protection Bureau (2020-06-29) |
| ketanji_brown_jackson | trustee | trustee | yes | 2/5 | United States Trustee v. John Q. Hammons Fall 2006, LLC (2024-06-14); United States Trustee v. John Q. Hammons Fall 2006, LLC (2024-06-14) |
| neil_gorsuch | trustee | trustee | yes | 3/5 | Mallory v. Norfolk Southern R. Co (2023-06-27); Rodriguez v. Fed. Deposit Ins. Corp. (2020-02-25) |
| samuel_alito | trustee | trustee | yes | 3/5 | Department of Education v. Brown (2023-06-30); Department of Education v. Brown (2023-06-30) |
| sonia_sotomayor | trustee | debtors | no | 2/5 | Truck Insurance Exchange v. Kaiser Gypsum Co. (2024-06-06); Truck Insurance Exchange v. Kaiser Gypsum Co. (2024-06-06) |

## Murthy v. Missouri

- Case ID: `murthy_v_missouri_2024`
- Accuracy: 5/9 (55.6%)
- Wrong justices: clarence_thomas, neil_gorsuch, samuel_alito, sonia_sotomayor
- Retrieved source slots: 45
- Unique retrieved sources: 26
- Duplicate slot rate: 42.2%
- Source roles: [('other', 40), ('lower_court_opinion', 5)]
- Source domains: [('www.supremecourt.gov', 40), ('media.ca7.uscourts.gov', 5)]

Top repeated titles:
- 5x Collins v. Yellen
- 5x National Rifle Association of America v. Vullo
- 5x Counterman v. Colorado
- 3x Federal Election Comm'n v. Ted Cruz
- 3x National Institute of Family and Life Advocates v. Becerra

Justice-level retrieval:

| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |
|---|---|---|---:|---:|---|
| amy_coney_barrett | government | government | yes | 5/5 | Lisa Purtue v. Wisconsin Department of Correc (2020-06-26); PMT Machinery Sales, Inc. v. Yama Seiki USA, Inc. (2019-10-28) |
| brett_kavanaugh | government | government | yes | 3/5 | Barr v. American Assn. of Political Consultants, Inc. (2020-07-06); Barr v. American Assn. of Political Consultants, Inc. (2020-07-06) |
| clarence_thomas | government | plaintiffs | no | 2/5 | National Institute of Family and Life Advocates v. Becerra (2018-06-26); Vidal v. Elster (2024-06-13) |
| elena_kagan | government | government | yes | 2/5 | Counterman v. Colorado (2023-06-27); Counterman v. Colorado (2023-06-27) |
| john_roberts | government | government | yes | 4/5 | United States v. Rahimi (2024-06-21); Federal Election Comm'n v. Ted Cruz (2022-05-16) |
| ketanji_brown_jackson | government | government | yes | 3/5 | Lac du Flambeau Band of Lake Superior Chippewa Indians v. Coughlin (2023-06-15); Health and Hospital Corporation of Marion Cty. v. Talevski (2023-06-08) |
| neil_gorsuch | government | plaintiffs | no | 2/5 | Houston Community College System v. Wilson (2022-03-24); Houston Community College System v. Wilson (2022-03-24) |
| samuel_alito | government | plaintiffs | no | 4/5 | Collins v. Yellen (2021-06-23); Collins v. Yellen (2021-06-23) |
| sonia_sotomayor | plaintiffs | government | no | 1/5 | National Rifle Association of America v. Vullo (2024-05-30); National Rifle Association of America v. Vullo (2024-05-30) |

## Campos-Chaves v. Garland

- Case ID: `campos_chaves_v_garland_2024`
- Accuracy: 6/9 (66.7%)
- Wrong justices: amy_coney_barrett, brett_kavanaugh, john_roberts
- Retrieved source slots: 45
- Unique retrieved sources: 22
- Duplicate slot rate: 51.1%
- Source roles: [('other', 41), ('lower_court_opinion', 4)]
- Source domains: [('www.supremecourt.gov', 41), ('media.ca7.uscourts.gov', 4)]

Top repeated titles:
- 5x Manrique v. United States
- 5x Pereira v. Sessions
- 5x Sessions v. Dimaya
- 5x Niz-Chavez v. Garland
- 5x Santos-Zacaria v. Garland

Justice-level retrieval:

| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |
|---|---|---|---:|---:|---|
| amy_coney_barrett | noncitizens | government | no | 5/5 | Amy Coney Barrett Supreme Court Biography (n.d.); Ronald Crosby v. City of Chicago (2020-03-06) |
| brett_kavanaugh | noncitizens | government | no | 4/5 | United States v. Texas (2023-06-23); United States v. Texas (2023-06-23) |
| clarence_thomas | government | government | yes | 1/5 | Manrique v. United States (2017-04-19); Manrique v. United States (2017-04-19) |
| elena_kagan | noncitizens | noncitizens | yes | 1/5 | Sessions v. Dimaya (2018-04-17); Sessions v. Dimaya (2018-04-17) |
| john_roberts | noncitizens | government | no | 2/5 | Polselli v. IRS (2023-05-18); Department of Homeland Security v. Regents of Univ. of Cal. (2020-06-18) |
| ketanji_brown_jackson | noncitizens | noncitizens | yes | 2/5 | Santos-Zacaria v. Garland (2023-05-11); Santos-Zacaria v. Garland (2023-05-11) |
| neil_gorsuch | noncitizens | noncitizens | yes | 3/5 | Niz-Chavez v. Garland (2021-04-29); Niz-Chavez v. Garland (2021-04-29) |
| samuel_alito | government | government | yes | 3/5 | Johnson v. Guzman Chavez (2021-06-29); Johnson v. Guzman Chavez (2021-06-29) |
| sonia_sotomayor | noncitizens | noncitizens | yes | 1/5 | Pereira v. Sessions (2018-06-21); Pereira v. Sessions (2018-06-21) |

## Andy Warhol Foundation for the Visual Arts, Inc. v. Goldsmith

- Case ID: `andy_warhol_foundation_v_goldsmith_2023`
- Accuracy: 6/9 (66.7%)
- Wrong justices: brett_kavanaugh, elena_kagan, john_roberts
- Retrieved source slots: 45
- Unique retrieved sources: 29
- Duplicate slot rate: 35.6%
- Source roles: [('other', 39), ('lower_court_opinion', 5), ('article', 1)]
- Source domains: [('www.supremecourt.gov', 39), ('media.ca7.uscourts.gov', 5), ('chicagounbound.uchicago.edu', 1)]

Top repeated titles:
- 5x Star Athletica, L. L. C. v. Varsity Brands, Inc.
- 5x MOAC Mall Holdings LLC v. Transform Holdco LLC
- 4x Georgia v. Public Resource.Org, Inc.
- 3x Romag Fasteners, Inc. v. Fossil, Inc.
- 3x Apple, Inc. v. Pepper

Justice-level retrieval:

| Justice | Vote | Actual | Correct | Unique/Slots | Top sources |
|---|---|---|---:|---:|---|
| amy_coney_barrett | goldsmith | goldsmith | yes | 5/5 | Lisa Purtue v. Wisconsin Department of Correc (2020-06-26); Ronald Crosby v. City of Chicago (2020-02-05) |
| brett_kavanaugh | foundation | goldsmith | no | 3/5 | TransUnion LLC v. Ramirez (2021-06-25); Apple, Inc. v. Pepper (2019-05-13) |
| clarence_thomas | goldsmith | goldsmith | yes | 1/5 | Star Athletica, L. L. C. v. Varsity Brands, Inc. (2017-03-22); Star Athletica, L. L. C. v. Varsity Brands, Inc. (2017-03-22) |
| elena_kagan | goldsmith | foundation | no | 4/5 | Allen v. Cooper (2020-03-23); Iancu v. Brunetti (2019-06-24) |
| john_roberts | goldsmith | foundation | no | 3/5 | Georgia v. Public Resource.Org, Inc. (2020-04-27); Georgia v. Public Resource.Org, Inc. (2020-04-27) |
| ketanji_brown_jackson | goldsmith | goldsmith | yes | 2/5 | MOAC Mall Holdings LLC v. Transform Holdco LLC (2023-04-19); MOAC Mall Holdings LLC v. Transform Holdco LLC (2023-04-19) |
| neil_gorsuch | goldsmith | goldsmith | yes | 3/5 | Romag Fasteners, Inc. v. Fossil, Inc. (2020-04-23); Romag Fasteners, Inc. v. Fossil, Inc. (2020-04-23) |
| samuel_alito | goldsmith | goldsmith | yes | 4/5 | Matal v. Tam (2017-06-19); Percoco v. United States (2023-05-11) |
| sonia_sotomayor | goldsmith | goldsmith | yes | 4/5 | Kokesh v. SEC (2017-06-05); Samsung Electronics Co. v. Apple Inc. (2016-12-06) |

