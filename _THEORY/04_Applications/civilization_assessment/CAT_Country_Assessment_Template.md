---
realm: applications
generated_at: 2026-07-04T04:14:27+0530
---
# **Build the Country Assessment Template (CAT).** Design a reproducible framework combining quantitative systems metrics (LR quadrant) and qualitative cultural metrics (LL quadrant). Deliver: Complete CAT template with data sources, scoring methodology, and example application to one country.

Here’s a complete, reusable Country Assessment Template (CAT) that fuses LR (systems) and LL (culture) metrics, with concrete data sources, scoring logic, and an example for India.

***

## Purpose and overview

The CAT is a reproducible framework to assess countries through two Integral Theory lenses:

- **LR (Lower-Right):** external, collective systems – institutions, governance, development, risk.
- **LL (Lower-Left):** internal, collective culture – values, norms, trust, worldview.

You end up with:

- An **LR Systems Score** and **LL Culture Score** (0–100 each),
- A **CAT dashboard** (structured markdown or sheet), plus
- A short narrative that interprets both quadrants together.

***

## Integral quadrants background

Integral Theory’s four quadrants distinguish interior vs exterior and individual vs collective perspectives.[^1][^2][^3]
The **LL quadrant** represents interior collective realities such as shared values, worldviews, language, and culture.[^4][^1]
The **LR quadrant** represents exterior collective systems such as economic structures, institutions, laws, and ecological/social infrastructures.[^2][^4][^1]

CAT focuses specifically on these LL and LR quadrants, assuming that a country’s strategic profile emerges from the interaction between its cultural “we” and institutional “its.”

***

## LR metrics: systems layer

Use standardized, cross‑country datasets that already aggregate multiple indicators. The core LR pillars below are globally available and updated regularly.

### LR1 – Governance \& institutions

Use the World Bank **Worldwide Governance Indicators (WGI)**, which provide six governance dimensions for 200+ countries from 1996 onwards:[^5][^6][^7]

- Voice and Accountability
- Political Stability and Absence of Violence/Terrorism
- Government Effectiveness
- Regulatory Quality
- Rule of Law
- Control of Corruption[^8][^9][^6][^5]

**Data source:**

- World Bank WGI main page \& DataBank (Excel/CSV downloads).[^9][^10][^7][^5]

**Standardization (example):**

WGI raw scores are on a $-2.5$ to $+2.5$ scale.[^6][^11][^7]
Convert each dimension $x$ to a 0–100 score:

$$
\text{WGI\_score} = \frac{x + 2.5}{5} \times 100
$$

Then average the six dimension scores for an **LR1 Governance Score (0–100)**.

### LR2 – Human development

Use the **Human Development Index (HDI)**, a composite of life expectancy, education, and GNI per capita, scaled from 0 to 1.[^12][^13][^14]
UNDP publishes annual HDI values and ranks for nearly all countries.[^13][^14][^12]

**Data source:**

- UNDP Human Development Data Center \& HDI tables.[^14][^12][^13]

**Standardization:**

$$
\text{LR2\_HDI\_score} = \text{HDI\_value} \times 100
$$

Optionally note global rank and category (low/medium/high/very high) from UNDP tables.[^12][^13][^14]

### LR3 – Country risk \& macro stability

Use country‑risk and macro‑risk indicators that blend political, economic, and social risks. Several families of indices exist:[^15][^16][^17][^18][^19]

- **Political / sovereign risk services** (e.g., PRS, rating agencies), which rate countries on political, financial, and economic risk using 0–100 scales.[^18]
- **Commercial country risk providers** (e.g., Coface, amfori BSCI) combining political, economic, and social risk into categories or numeric scores.[^16][^11][^20][^21]
- Academic/teaching oriented summaries of country‑risk indices.[^17][^15]

Because providers differ, treat LR3 as a **slot** where you plug in your preferred, consistently‑used risk index (or a blend).

**Standardization (generic):**

If your chosen index already runs 0–100 (high score = low risk), you can use it directly as **LR3 Risk Score**.[^11][^16][^18]
If it’s categorical (e.g., “low, medium, high”), map categories to numeric values (e.g., 80, 50, 20) and document your mapping.

***

## LL metrics: culture layer

LL metrics are trickier because culture is partly qualitative. Use global datasets as anchors, then layer interpretive notes.

### LL1 – National culture values (Hofstede)

**Hofstede’s cultural dimensions** provide six numeric scores (0–100) for many countries: Power Distance, Individualism, Masculinity, Uncertainty Avoidance, Long‑Term Orientation, and Indulgence.[^22][^23][^24][^25]
These measure, for example, acceptance of hierarchy, individualism vs collectivism, and preference for achievement or quality of life.[^23][^22]

**Data source options:**

- Hofstede Insights official dimension score matrix.[^24]
- Public datasets (e.g., the `Hofstede` dataset in R packages, Kaggle repostings).[^25][^23]

You don’t need all six for CAT; choose those that best connect to your use‑case (e.g., Power Distance, Individualism, Long‑Term Orientation).

**Standardization example:**

- Use the raw 0–100 scores as is.
- Construct sub‑indices, e.g., **Hierarchy Index = Power Distance**, **Collectivism Index = 100 − Individualism**, etc.[^22][^23]

Define an **LL1 Culture Values Score** as the simple average of the 3–4 dimensions you care most about.

### LL2 – Values axes (Inglehart–Welzel / WVS)

The **World Values Survey (WVS)** maps societies on two main axes:[^26][^27][^28][^29]

- Traditional vs Secular‑rational values
- Survival vs Self‑expression values[^27][^28][^29][^26]

Traditional values emphasize religion, deference to authority, and traditional family norms, while secular‑rational values do the opposite.[^28][^26]
Survival values emphasize economic/physical security and low tolerance, while self‑expression values emphasize tolerance, participation, and individual autonomy.[^26][^28]

**Data source:**

- WVS / Integrated Values Surveys: country coordinates on those two dimensions, published in WVS documentation and maps.[^29][^30][^27][^28][^26]

**Standardization:**

For each axis, WVS provides a numeric coordinate that you can linearly rescale to 0–100 based on global min/max.
Then average the two for an **LL2 Values Axes Score** (or keep them separate if you want a 2D cultural position).

### LL3 – Social capital \& trust

Trust and social capital are key LL features. The WVS trust question “Most people can be trusted” is widely used and reasonably validated against experimental trust games.[^31][^32]
Our World in Data aggregates WVS and European Values Study into a global dataset of the share agreeing that “most people can be trusted.”[^32][^33]

**Data source:**

- WVS database for country‑level trust percentages.[^30][^32]
- Our World in Data trust dataset (self‑reported trust attitudes by country).[^33][^32]

**Standardization:**

Let $p$ be the percentage of respondents saying “most people can be trusted.”[^32][^33]

$$
\text{LL3\_Trust\_score} = p
$$

Optionally transform into a z‑score or percentile vs world distribution if you want relative emphasis.

### LL4 – Civic culture \& tolerance (optional)

From WVS you can extract measures of: tolerance of outgroups, support for democracy, gender equality, and self‑expression.[^34][^28][^29][^26]
These variables are often used in the Inglehart–Welzel framework to build the “self‑expression” dimension.[^35][^28][^26]

You can either:

- Treat them as **qualitative descriptors**, or
- Build a small composite **LL4 Civic Culture Score** by averaging a handful of binary/scale variables (e.g., support for free speech, tolerance of minorities, support for gender equality).[^28][^35][^26]

***

## Scoring and aggregation

Below is a practical scoring scheme you can implement in code or a spreadsheet.

### Step 1 – Normalize all indicators to 0–100

Use formulas described above so that:

- Higher values = more capacity/openness (for both LR and LL).
- WGI: convert $-2.5$–$+2.5$ to 0–100.[^7][^6][^11]
- HDI: multiply by 100.[^13][^14][^12]
- Risk index: map to 0–100 (document exact mapping).[^16][^18][^11]
- Hofstede, WVS trust, WVS coordinates: re‑scale when needed.[^23][^25][^33][^30][^22][^26][^28]


### Step 2 – Compute sub‑scores

Example weighting (you can adjust):

- **LR Systems Score (0–100)**
    - LR1 Governance: 40%
    - LR2 Human Development: 40%
    - LR3 Country Risk: 20%
- **LL Culture Score (0–100)**
    - LL1 Culture Values (Hofstede subset): 30%
    - LL2 Values Axes (Inglehart–Welzel): 30%
    - LL3 Trust: 25%
    - LL4 Civic Culture (if used): 15%

Because LL is partly normative, treat these weights as **tunable parameters**, not truths. Just document clearly what you’re doing.

### Step 3 – Overall CAT profile

Instead of a single composite number, CAT works best as:

- **Two main scores:** LR Systems, LL Culture.
- **A 2×2 narrative matrix:**
    - High LR / High LL → “High‑capacity, high‑trust”
    - High LR / Low LL → “Strong systems, cultural friction”
    - Low LR / High LL → “Strong culture, weak systems”
    - Low LR / Low LL → “Fragile systems, fragile culture”

You can add a single **CAT Index** if needed, e.g.:

$$
\text{CAT Index} = 0.6 \times \text{LR} + 0.4 \times \text{LL}
$$

…but interpret it cautiously and always alongside quadrant‑specific discussion.

***

## CAT markdown template (reusable)

You can drop this into a repo or a knowledge base and fill it for each country.

```markdown
# Country Assessment Template (CAT) – {{Country}}, {{Year}}

## 1. Summary

- LR Systems Score (0–100): {{value}}
- LL Culture Score (0–100): {{value}}
- Overall CAT Index (if used): {{value}}
- Quadrant narrative: {{e.g., "Strong systems, mixed culture"}}

---

## 2. LR – Systems (Lower-Right)

### 2.1 Governance & Institutions (LR1)

**Data source(s):** World Bank Worldwide Governance Indicators (WGI)[web:16][web:21][web:22][web:28]  

| Dimension                                   | Raw WGI score (-2.5 to +2.5) | Standardized (0–100) | Notes |
|--------------------------------------------|------------------------------|----------------------|-------|
| Voice & Accountability                     | {{x}}                        | {{score}}            | {{…}} |
| Political Stability & Absence of Violence  | {{x}}                        | {{score}}            | {{…}} |
| Government Effectiveness                   | {{x}}                        | {{score}}            | {{…}} |
| Regulatory Quality                         | {{x}}                        | {{score}}            | {{…}} |
| Rule of Law                                | {{x}}                        | {{score}}            | {{…}} |
| Control of Corruption                      | {{x}}                        | {{score}}            | {{…}} |

- **LR1 Governance Score:** {{average of standardized}}

### 2.2 Human Development (LR2)

**Data source(s):** UNDP Human Development Index (HDI)[web:20][web:23][web:26]  

- HDI value (0–1): {{value}}  
- HDI score (0–100): {{value × 100}}  
- HDI rank & category: {{rank, category}}

- **LR2 HDI Score:** {{value × 100}}

### 2.3 Country Risk & Macro Stability (LR3)

**Data source(s):** {{Your chosen risk index, e.g., PRS, Coface, amfori BSCI, etc.}}[web:2][web:5][web:11][web:14][web:24][web:27][web:30]  

- Raw risk rating / category: {{value}}  
- Mapping rule to 0–100: {{document mapping}}  
- **LR3 Risk Score:** {{0–100}}

### 2.4 LR Systems Score

- Formula & weights: {{e.g., 0.4*LR1 + 0.4*LR2 + 0.2*LR3}}  
- **LR Systems Score:** {{value}}

---

## 3. LL – Culture (Lower-Left)

### 3.1 Culture Values (LL1 – Hofstede)

**Data source(s):** Hofstede cultural dimensions dataset.[web:3][web:6][web:12][web:15]  

| Dimension                | Score (0–100) | Interpretation |
|--------------------------|---------------|----------------|
| Power Distance (PDI)     | {{value}}     | {{…}}          |
| Individualism (IDV)      | {{value}}     | {{…}}          |
| Masculinity (MAS)        | {{value}}     | {{…}}          |
| Uncertainty Avoidance    | {{value}}     | {{…}}          |
| Long-Term Orientation    | {{value}}     | {{…}}          |
| Indulgence               | {{value}}     | {{…}}          |

- Sub‑indices (optional): {{e.g., Hierarchy Index = PDI, Collectivism = 100 − IDV}}  
- **LL1 Culture Values Score:** {{average of chosen dimensions}}

### 3.2 Values Axes (LL2 – Inglehart–Welzel / WVS)

**Data source(s):** World Values Survey / Integrated Values Surveys – cultural map coordinates.[web:46][web:48][web:52][web:54][web:55]  

- Traditional vs Secular‑rational coordinate: {{raw, standardized 0–100}}  
- Survival vs Self‑expression coordinate: {{raw, standardized 0–100}}  
- **LL2 Values Axes Score:** {{average of standardized}}

### 3.3 Trust & Social Capital (LL3)

**Data source(s):** WVS trust question; OWID trust dataset.[web:47][web:53][web:55]  

- % agreeing “most people can be trusted”: {{p}}  
- **LL3 Trust Score:** {{p}}  

Short interpretation: {{e.g., "moderate interpersonal trust by global standards"}}

### 3.4 Civic Culture & Tolerance (LL4, optional)

**Data source(s):** WVS items on tolerance, democracy support, gender equality, etc.[web:46][web:52][web:56][web:58]  

- Selected indicators and scores: {{list 3–5 items}}  
- **LL4 Civic Culture Score:** {{average, if used}}  

### 3.5 LL Culture Score

- Formula & weights: {{document}}  
- **LL Culture Score:** {{value}}

---

## 4. Integrated Interpretation

- LR–LL quadrant placement: {{High/low LR vs LL}}  
- Strategic implications (geopolitics, business, policy): {{narrative}}  
- Key tensions or alignments between systems and culture: {{e.g., “high state capacity but low interpersonal trust”}}  
- Watchpoints & trend signals: {{bullets}}

```

Everything in `{{…}}` is to be filled per country; the citations after headings show where to pull the data.

***

## Example application: India

Below is a minimal filled‑in CAT snapshot for India to demonstrate usage, not a full deep‑dive.

### India – LR snapshot

**Governance (WGI).**
Analyses using WGI data report India’s scores (0–100 percentile‑style) around the low‑to‑mid range for most governance dimensions, with especially weak political stability.[^36][^37][^38]
A recent summary notes, for 2023, approximate values of about 51.5 for Voice and Accountability, 21.3 for Political Stability, 67.9 for Government Effectiveness, mid‑range scores for Regulatory Quality and Rule of Law, and 41.5 for Control of Corruption.[^36]

You would plug the official WGI values for the latest year into the LR1 table and compute India’s **LR1 Governance Score** via the normalization formula above.[^9][^6][^7]

**Human development (HDI).**
UNDP’s 2025 Human Development Report places India at rank 130 out of 193 countries, with an HDI value rising from 0.676 in 2022 to 0.685 in 2023, still in the “medium human development” category.[^39][^40][^41][^42][^12][^13]
In CAT terms, this gives an **LR2 HDI Score ≈ 68.5**.

**Country risk.**
Sovereign rating analyses point out that India’s relatively weak governance scores in metrics like political stability and corruption weigh on its sovereign risk assessment, even as government effectiveness is comparatively stronger.[^19][^18][^36]
You would select a specific country‑risk index (e.g., PRS or a commercial provider) and map its rating for India to a 0–100 **LR3 Risk Score**.[^15][^18][^19][^16]

Applying your weights (e.g., 40% governance, 40% HDI, 20% risk) would yield an **LR Systems Score** that is “moderate capacity with notable governance and risk weaknesses,” especially on political stability and corruption, but improving on effectiveness and development over time.[^40][^41][^39][^36]

### India – LL snapshot

**Hofstede values (LL1).**
Hofstede analyses consistently show India with high Power Distance (around 77), mid‑range Individualism (around 48), and moderately high Masculinity (around 56).[^43][^44][^45][^46]
These scores indicate a culture that accepts hierarchical power differences, mixes collectivistic and individualistic tendencies, and places visible importance on achievement and success.[^47][^44][^43]

In CAT terms you might, for example:

- Use PDI (77) as a high Hierarchy Index,
- Compute Collectivism ≈ 52 (100 − IDV), and
- Note Masculinity 56 as moderate‑high achievement orientation.[^44][^43]

A simple **LL1 Culture Values Score** could be the average of these chosen dimensions.

**Values axes (LL2).**
On the WVS cultural map, many lower‑ and middle‑income societies in Africa and South Asia cluster toward Traditional and Survival values, emphasizing religiosity, authority, and security over secular‑rational and self‑expression values.[^27][^26][^28]
For India, you would retrieve its exact coordinates from the WVS/Integrated Values Survey data and standardize them into a 0–100 **LL2 Values Axes Score**, then interpret positioning along traditional vs secular and survival vs self‑expression axes.[^29][^30][^26][^27][^28]

**Trust \& social capital (LL3).**
Studies comparing WVS trust data with experimental trust games report that WVS’s “most people can be trusted” item correlates meaningfully with behavioral trust.[^31][^32]
In one analysis using WVS data, about 35% of Indian respondents agreed that “most people can be trusted,” similar to the figure observed in a student sample used for validation.[^48][^49][^50]

You would take the latest trust percentage for India from WVS or the Integrated Values Survey dataset and set **LL3 Trust Score ≈ 35** (updated with the most recent survey wave).[^33][^30][^32]

**Civic culture \& tolerance (LL4).**
WVS includes indicators on support for democracy, tolerance of diversity, gender roles, and participation, which collectively shape the self‑expression dimension.[^35][^34][^26][^28]
For India, you might pick 3–5 items (e.g., support for free speech, tolerance of neighbours of different religion/ethnicity, support for gender equality) and average their standardized values into an **LL4 Civic Culture Score**, then discuss where India sits relative to peers.

Combining LL1–LL4 with your chosen weights yields an **LL Culture Score** for India that likely shows strong traditional and hierarchical elements, moderate interpersonal trust, and a mixed but evolving pattern on self‑expression and civic participation, depending on the specific WVS indicators chosen.[^43][^47][^44][^26][^28][^35]

### Interpreting India’s CAT profile

Putting LR and LL together, India’s CAT summary might read something like:

- **Systems (LR):** Medium human development, improving government effectiveness, but persistent issues in political stability and corruption that weigh on overall risk perceptions and institutional reliability.[^41][^39][^40][^36]
- **Culture (LL):** High acceptance of hierarchy, mixed collectivist–individualist orientation, moderate trust levels, and a predominantly traditional value structure with gradual movement toward self‑expression in some domains.[^49][^47][^44][^48][^43][^31][^32]

From an Integral perspective, CAT would frame strategic questions such as: how do hierarchical, traditional cultural patterns interact with attempts to build more rule‑bound, transparent, and innovation‑driven systems; and where are the leverage points where LL cultural change could unlock better LR institutional performance (or vice versa).[^3][^4][^1][^2][^5][^6]

***

You can now duplicate this CAT template for any country: plug in WGI and HDI for LR, Hofstede and WVS/IVS for LL, apply the normalization and weights, and then write a short quadrant‑aware narrative on how systems and culture reinforce or constrain each other.
<span style="display:none">[^51][^52][^53][^54][^55][^56][^57][^58][^59]</span>

<div align="center">⁂</div>

[^1]: http://integralacademy.eu/about/about-integral-theory/all-quadrants-the-basic-dimension-perspectives

[^2]: https://www.integralleadership.com/the-four-quadrants.php

[^3]: https://en.wikipedia.org/wiki/Integral_theory

[^4]: https://integralrelationship.com/11397-2/

[^5]: https://www.worldbank.org/en/publication/worldwide-governance-indicators

[^6]: https://en.wikipedia.org/wiki/Worldwide_Governance_Indicators

[^7]: https://cdi.mecon.gob.ar/bases/doc/bm/wps/4654.pdf

[^8]: https://www.worldbank.org/en/publication/worldwide-governance-indicators/documentation

[^9]: https://databank.worldbank.org/databases/rule-of-law

[^10]: https://globaledge.msu.edu/global-resources/resource/470

[^11]: https://assets.ctfassets.net/8122zj5k3sy9/7GaFIoMhQ5ovv1tYeLS7YV/a6854bc1990ae6baeeb53f038295cd4b/Country_Risk_Classification_amfori_BSCI_2019.pdf

[^12]: https://gateway.euro.who.int/en/indicators/hfa_42-0500-undp-human-development-index-hdi/

[^13]: https://hdr.undp.org/data-center/human-development-index

[^14]: https://web.archive.org/web/20240317203037/https:/hdr.undp.org/data-center

[^15]: https://gsdrc.org/publications/country-risk-indices/

[^16]: https://www.coface.co.in/news-economy-and-insights/7-types-of-country-risk-assessment

[^17]: https://ebooks.inflibnet.ac.in/mgmtp08/chapter/country-risk-analysis/

[^18]: https://analystprep.com/study-notes/frm/part-1/valuation-and-risk-management/country-risk-determinants-measures-and-implications/

[^19]: https://mitkatadvisory.com/the-invisible-factor-that-can-derail-your-strategy/

[^20]: https://www.aldi-nord.de/content/dam/aldi/germany/corporate/verantwortung/menschenrechte/Country_Risk_Classification_2023.pdf.res/1683637101145/Country_Risk_Classification_2023.pdf

[^21]: https://www.aldi.be/content/dam/aldi/belgium/campagnes/cr/overzicht-paginas/mensenrechten/downloads/1-Country_Risk_Classification_2023.pdf.res/1689587605819/1-Country_Risk_Classification_2023.pdf

[^22]: https://en.wikipedia.org/wiki/Hofstede's_cultural_dimensions_theory

[^23]: https://rdrr.io/github/emlaet/wwmetrics/man/Hofstede.html

[^24]: https://geerthofstede.com/research-and-vsm/dimension-data-matrix/

[^25]: https://www.kaggle.com/datasets/seydakaba/hofstede-cultural-dimensions-by-country

[^26]: https://www.worldvaluessurvey.org/WVSContents.jsp?CMSID=Findings

[^27]: http://piketty.pse.ens.fr/files/InglehartWelzel2011.pdf

[^28]: https://www.iffs.se/media/1931/wvs-brochure-web.pdf

[^29]: https://wikipedia.nucleos.com/viewer/wikipedia_en_all_maxi_2025-08/World_Values_Survey

[^30]: https://www.worldvaluessurvey.org

[^31]: https://www.sciencedirect.com/science/article/abs/pii/S016517651200050X

[^32]: https://ourworldindata.org/trust

[^33]: https://ourworldindata.org/grapher/self-reported-trust-attitudes

[^34]: https://www.unesco.org/en/world-media-trends/world-values-survey

[^35]: https://www.ifs.du.edu/assets/help/world_value_survey_data.htm

[^36]: https://businessstandard.substack.com/p/governance-gaps-weigh-on-indias-sovereign

[^37]: https://www.themirrority.com/data/world-governance-indicators

[^38]: https://ncgg.org.in/sites/default/files/lectures-document/2_2.pdf

[^39]: https://www.undp.org/india/press-releases/indias-human-development-continues-make-progress-ranks-130-out-193-countries

[^40]: https://www.fortuneindia.com/business-news/undp-report-indias-health-education-gains-propel-hdi-rank-to-130-surpassing-pakistan/122775

[^41]: https://vajiramandravi.com/current-affairs/human-development-index-hdi/

[^42]: https://timesofindia.indiatimes.com/india/india-ranked-at-130-out-of-193-on-human-development-index-marking-improvement-of-3-points/articleshow/120925295.cms

[^43]: https://incredible-india-cayla.weebly.com/hofstedes-cultural-dimensions.html

[^44]: https://www.artofmarketing.org/rural-marketing-2/india/hofstedes-cultural-dimensions-its-marketing-applications-india/13453

[^45]: https://www.slideshare.net/slideshow/canada-vs-india-hofstede/57063270

[^46]: https://www.slideshare.net/slideshow/hofstede-studies-india/12018756

[^47]: https://www.scribd.com/document/689152236/Cross-culture

[^48]: https://www.econstor.eu/bitstream/10419/141631/1/dp9872.pdf

[^49]: https://docs.iza.org/dp9872.pdf

[^50]: https://repec.econ.au.dk/repec/afn/wp/15/wp15_19.pdf

[^51]: https://realitypathing.com/understanding-the-quadrants-of-integral-theory-a-deep-dive/

[^52]: https://www.scribd.com/document/307202936/Hg-Indices

[^53]: https://hdr.undp.org/data-center/composite-indices

[^54]: https://beta.countryrisk.io/blog/wgi-update-impact

[^55]: https://openwashdata.github.io/undpcomposite/

[^56]: https://houseofupsc.com/india-hdi-2023-undp-report-ranking-inequality/

[^57]: https://www.shankariasparliament.com/blogs/pdf/india-and-governance-indicators

[^58]: https://ddd.uab.cat/pub/pagweb/2016/seangolden/sites/pagines.uab.cat.seangolden/files/World Values Surveys maps 20110606.pdf

[^59]: https://www.worldvaluessurvey.org/AJPublications.jsp?CndPUTYPE=1\&PUID=87\&CndPUTYPE=1\&PUID=87

