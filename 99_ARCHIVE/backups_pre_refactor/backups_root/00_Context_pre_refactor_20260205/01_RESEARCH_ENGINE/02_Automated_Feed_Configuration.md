# Automated Feed Configuration

> **Document Version:** 1.0.0
> **Created:** February 4, 2026
> **Purpose:** Configure automated feeds for 158 data sources across 7 domains
> **Status:** Operational

---

## Overview

This document provides the configuration for automated feeds that continuously monitor all 158 data sources identified in the Research Engine. The feed system enables real-time data collection, pattern identification, and intervention opportunity discovery.

---

## Feed Architecture

### Feed Aggregation System

```
┌─────────────────────────────────────────────────────────────┐
│ FEED AGGREGATION LAYER                                        │
├─────────────────────────────────────────────────────────────┤
│ • RSS Feed Aggregator (Feedly, Inoreader, or custom)         │
│ • API Integrations (Government APIs, Academic APIs)          │
│ • Web Scraping (Static sources without RSS/API)              │
│ • Email Alerts (Newsletter subscriptions)                    │
│ • Social Media Monitoring (Twitter/X API, Reddit API)       │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│ CONTENT PROCESSING LAYER                                     │
├─────────────────────────────────────────────────────────────┤
│ • Deduplication (Remove duplicate articles)                 │
│ • Relevance Filtering (AI-based relevance scoring)          │
│ • Quality Scoring (Tier-based filtering)                    │
│ • Topic Tagging (Automatic domain and topic tagging)        │
│ • Priority Scoring (Flag high-impact content)               │
└──────────────────┬──────────────────────────────────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────────────────────┐
│ STORAGE AND DISTRIBUTION LAYER                               │
├─────────────────────────────────────────────────────────────┤
│ • Research Database (Obsidian/Notion integration)           │
│ • Alert System (Notifications to research team)             │
│ • Analytics Dashboard (Feed performance metrics)            │
│ • Archive (Historical content storage)                      │
└─────────────────────────────────────────────────────────────┘
```

---

## Feed Configuration by Domain

### 01_Education_Research_Stream (22 Sources)

#### RSS Feeds (15 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| Education Week | https://www.edweek.org/feed | Daily | High | Yes |
| Chalkbeat | https://www.chalkbeat.org/feed | Daily | High | Yes |
| Inside Higher Ed | https://www.insidehighered.com/rss.xml | Daily | High | Yes |
| The Hechinger Report | https://hechingerreport.org/feed/ | Daily | Medium | Yes |
| EdSurge | https://www.edsurge.com/rss | Daily | Medium | Yes |
| UNESCO Education | https://en.unesco.org/rss/education.xml | Weekly | High | Yes |
| OECD Education | https://www.oecd.org/education/rss.xml | Weekly | High | Yes |
| Brookings Education | https://www.brookings.edu/topic/education/feed/ | Weekly | High | Yes |
| RAND Education | https://www.rand.org/news/education.rss | Weekly | Medium | Yes |
| Thomas B. Fordham Institute | https://fordhaminstitute.org/feed | Weekly | Medium | Yes |
| Education Next | https://www.educationnext.org/feed/ | Monthly | Medium | Yes |
| Journal of Education Policy | RSS via subscription | Monthly | High | Yes |
| American Educational Research Journal | RSS via subscription | Monthly | High | Yes |
| Educational Researcher | RSS via subscription | Monthly | High | Yes |
| Harvard Educational Review | RSS via subscription | Monthly | High | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| U.S. Department of Education | https://api.ed.gov/data | Weekly | High |
| National Center for Education Statistics | https://nces.ed.gov/api | Monthly | High |
| State Education Departments | Multiple APIs | Monthly | Medium |
| Common Core Data | https://nces.ed.gov/ccd/api | Monthly | High |
| College Scorecard | https://api.data.gov/ed/collegescorecard/ | Monthly | High |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| The 74 Million | newsletter@the74million.org | Daily | High |
| AEI Education | education@aei.org | Weekly | Medium |

---

### 02_Governance_Research_Stream (23 Sources)

#### RSS Feeds (16 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| CQ Roll Call | https://www.rollcall.com/rss | Daily | High | Yes |
| The Hill | https://thehill.com/rss | Daily | High | Yes |
| Politico | https://www.politico.com/rss | Daily | High | Yes |
| GovExec | https://www.govexec.com/rss | Daily | High | Yes |
| Federal Times | https://www.federaltimes.com/rss | Daily | Medium | Yes |
| Congressional Research Service | https://crsreports.congress.gov/rss | Weekly | High | Yes |
| Government Accountability Office | https://www.gao.gov/rss.xml | Weekly | High | Yes |
| OECD Governance | https://www.oecd.org/governance/rss.xml | Weekly | High | Yes |
| World Bank Governance | https://www.worldbank.org/governance/rss.xml | Weekly | High | Yes |
| Transparency International | https://www.transparency.org/rss | Weekly | High | Yes |
| Vote Smart | https://votesmart.org/rss | Daily | High | Yes |
| Ballotpedia | https://ballotpedia.org/rss | Daily | High | Yes |
| OpenSecrets | https://www.opensecrets.org/rss | Weekly | High | Yes |
| Sunlight Foundation | https://sunlightfoundation.com/rss | Weekly | Medium | Yes |
| GovTech | https://www.govtech.com/rss | Daily | Medium | Yes |
| Route Fifty | https://routefifty.com/rss | Daily | Medium | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| Congress.gov | https://api.congress.gov | Daily | High |
| GovTrack | https://www.govtrack.us/api | Daily | High |
| ProPublica Congress API | https://api.propublica.org/congress/v1 | Daily | High |
| OpenStates | https://openstates.org/api | Weekly | High |
| FiveThirtyEight | https://projects.fivethirtyeight.com/api | Weekly | High |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| Cook Political Report | info@cookpolitical.com | Weekly | High |
| Sabato's Crystal Ball | sabato@virginia.edu | Weekly | High |

---

### 03_Justice_Research_Stream (22 Sources)

#### RSS Feeds (15 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| SCOTUSblog | https://www.scotusblog.com/feed/ | Daily | High | Yes |
| Lawfare | https://www.lawfareblog.com/rss | Daily | High | Yes |
| Above the Law | https://abovethelaw.com/feed/ | Daily | Medium | Yes |
| National Law Journal | https://www.law.com/nationallawjournal/rss | Daily | High | Yes |
| American Constitution Society | https://www.acslaw.org/feed/ | Weekly | High | Yes |
| Federalist Society | https://fedsoc.org/feed | Weekly | High | Yes |
| Brennan Center for Justice | https://www.brennancenter.org/feed | Weekly | High | Yes |
| Vera Institute of Justice | https://www.vera.org/feed | Weekly | High | Yes |
| Prison Policy Initiative | https://www.prisonpolicy.org/feed | Weekly | High | Yes |
| The Marshall Project | https://www.themarshallproject.org/rss | Daily | High | Yes |
| Sentencing Law and Policy | https://sentencing.typepad.com/rss.xml | Daily | High | Yes |
| Criminal Justice Policy Foundation | https://www.cjpf.org/feed | Weekly | Medium | Yes |
| Equal Justice Initiative | https://eji.org/feed | Monthly | High | Yes |
| NAACP Legal Defense Fund | https://www.naacpldf.org/feed | Weekly | High | Yes |
| American Bar Association | https://www.americanbar.org/rss | Daily | High | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| Supreme Court | https://www.supremecourt.gov/api | Daily | High |
| CourtListener | https://www.courtlistener.com/api/rest | Daily | High |
| Bureau of Justice Statistics | https://bjs.ojp.gov/api | Monthly | High |
| FBI Uniform Crime Reporting | https://ucr.fbi.gov/api | Monthly | High |
| National Archives | https://www.archives.gov/api | Monthly | Medium |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| Justice Collaborative | info@justicecollaborative.org | Weekly | High |
| Criminal Justice Reform | reform@justice.org | Weekly | High |

---

### 04_Economic_Research_Stream (22 Sources)

#### RSS Feeds (15 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| Bloomberg Economics | https://www.bloomberg.com/economics/feed | Daily | High | Yes |
| Reuters Economics | https://www.reuters.com/finance/economics | Daily | High | Yes |
| Financial Times Economics | https://www.ft.com/economics/feed | Daily | High | Yes |
| Wall Street Journal Economics | https://www.wsj.com/economics/rss | Daily | High | Yes |
| Economist | https://www.economist.com/finance-and-economics/rss | Daily | High | Yes |
| NBER | https://www.nber.org/rss | Weekly | High | Yes |
| Brookings Economics | https://www.brookings.edu/topic/economy/feed/ | Weekly | High | Yes |
| Peterson Institute | https://www.piie.com/rss | Weekly | High | Yes |
| IMF Blog | https://blogs.imf.org/feed/ | Weekly | High | Yes |
| World Bank Blog | https://blogs.worldbank.org/feed | Weekly | High | Yes |
| Federal Reserve | https://www.federalreserve.gov/feeds.htm | Daily | High | Yes |
| Bureau of Economic Analysis | https://www.bea.gov/rss | Monthly | High | Yes |
| Bureau of Labor Statistics | https://www.bls.gov/rss | Monthly | High | Yes |
| Council on Foreign Relations | https://www.cfr.org/economics/feed | Weekly | High | Yes |
| Tax Policy Center | https://www.taxpolicycenter.org/rss | Weekly | Medium | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| Federal Reserve Economic Data (FRED) | https://api.stlouisfed.org/fred | Daily | High |
| World Bank Open Data | https://api.worldbank.org/v2 | Monthly | High |
| IMF Data | https://dataservices.imf.org/api | Monthly | High |
| OECD Data | https://stats.oecd.org/sdmx-json | Monthly | High |
| BEA API | https://apps.bea.gov/api | Monthly | High |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| Morning Brew | money@morningbrew.com | Daily | High |
| Axios Markets | markets@axios.com | Daily | High |

---

### 05_Social_Research_Stream (22 Sources)

#### RSS Feeds (15 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| Pew Research Center | https://www.pewresearch.org/feed/ | Weekly | High | Yes |
| Gallup | https://news.gallup.com/rss | Daily | High | Yes |
| FiveThirtyEight | https://fivethirtyeight.com/features/feed/ | Daily | High | Yes |
| The Atlantic | https://www.theatlantic.com/feed/all/ | Daily | High | Yes |
| New York Times Culture | https://www.nytimes.com/svc/collections/v1/publish/http://www.nytimes.com/topic/subject/culture/rss.xml | Daily | High | Yes |
| Vox Culture | https://www.vox.com/culture/rss | Daily | Medium | Yes |
| Social Science Research Network | https://ssrn.com/rss | Weekly | High | Yes |
| American Sociological Review | RSS via subscription | Monthly | High | Yes |
| Journal of Personality and Social Psychology | RSS via subscription | Monthly | High | Yes |
| Cultural Anthropology | https://culanth.org/feed | Weekly | High | Yes |
| Public Books | https://www.publicbooks.org/feed | Weekly | Medium | Yes |
| Aeon | https://aeon.co/feed | Weekly | High | Yes |
| Nautilus | https://nautil.us/feed | Weekly | Medium | Yes |
| Society for Personality and Social Psychology | https://spsp.org/feed | Weekly | Medium | Yes |
| Institute for Social Research | https://isr.umich.edu/feed | Weekly | Medium | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| Twitter/X API | https://api.twitter.com/v2 | Real-time | High |
| Reddit API | https://www.reddit.com/dev/api | Real-time | High |
| Facebook Graph API | https://graph.facebook.com | Daily | High |
| Instagram Graph API | https://graph.instagram.com | Daily | Medium |
| YouTube Data API | https://www.googleapis.com/youtube/v3 | Daily | Medium |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| Culture Study | anand@anandgiridharadas.com | Weekly | High |
| Social Trends | trends@socialtrends.io | Weekly | High |

---

### 06_Technology_Research_Stream (24 Sources)

#### RSS Feeds (17 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| MIT Technology Review | https://www.technologyreview.com/feed/ | Daily | High | Yes |
| Wired | https://www.wired.com/feed/ | Daily | High | Yes |
| TechCrunch | https://techcrunch.com/feed/ | Daily | High | Yes |
| Ars Technica | https://arstechnica.com/feed/ | Daily | High | Yes |
| The Verge | https://www.theverge.com/rss | Daily | High | Yes |
| VentureBeat | https://venturebeat.com/feed/ | Daily | Medium | Yes |
| IEEE Spectrum | https://spectrum.ieee.org/rss | Weekly | High | Yes |
| ACM TechNews | https://technews.acm.org/rss.xml | Daily | High | Yes |
| Nature Technology | https://www.nature.com/subjects/technology/rss | Weekly | High | Yes |
| Science Technology | https://www.science.org/topic/technology/rss | Weekly | High | Yes |
| arXiv Computer Science | https://arxiv.org/rss/cs | Daily | High | Yes |
| arXiv Artificial Intelligence | https://arxiv.org/rss/ai | Daily | High | Yes |
| Brookings Tech | https://www.brookings.edu/topic/technology/feed/ | Weekly | High | Yes |
| Center for Democracy & Technology | https://cdt.org/feed/ | Weekly | High | Yes |
| Electronic Frontier Foundation | https://www.eff.org/rss | Weekly | High | Yes |
| OpenAI Blog | https://openai.com/blog/rss | Weekly | High | Yes |
| Google AI Blog | https://ai.googleblog.com/feeds/posts/default | Weekly | High | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| USPTO Patent Database | https://developer.uspto.gov/api | Weekly | High |
| Google Patents | https://patents.google.com/api | Weekly | High |
| GitHub API | https://api.github.com | Daily | High |
| Stack Overflow API | https://api.stackexchange.com | Weekly | Medium |
| Crunchbase API | https://api.crunchbase.com | Weekly | Medium |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| TLDR AI | dan@tldrnewsletter.com | Daily | High |
| Stratechery | ben@stratechery.com | Weekly | High |

---

### 07_Environmental_Research_Stream (23 Sources)

#### RSS Feeds (16 sources)

| Source | RSS URL | Update Frequency | Priority | Auto-Save |
|--------|---------|-----------------|----------|-----------|
| IPCC Reports | https://www.ipcc.ch/rss | Monthly | High | Yes |
| IEA News | https://www.iea.org/rss | Weekly | High | Yes |
| NOAA Climate | https://www.noaa.gov/climate-news/rss | Daily | High | Yes |
| NASA Climate | https://climate.nasa.gov/rss | Weekly | High | Yes |
| Environmental Health News | https://www.ehn.org/rss | Daily | Medium | Yes |
| Inside Climate News | https://insideclimatenews.org/feed | Daily | High | Yes |
| Grist | https://grist.org/feed | Daily | Medium | Yes |
| Yale Environment 360 | https://e360.yale.edu/feed | Weekly | High | Yes |
| Carbon Brief | https://www.carbonbrief.org/rss | Weekly | High | Yes |
| Clean Technica | https://cleantechnica.com/feed | Daily | Medium | Yes |
| Energy Storage News | https://www.energy-storage.news/feed | Weekly | Medium | Yes |
| PV Magazine | https://www.pv-magazine.com/feed | Daily | Medium | Yes |
| World Resources Institute | https://www.wri.org/feed | Weekly | High | Yes |
| Environmental Defense Fund | https://www.edf.org/feed | Weekly | High | Yes |
| Sierra Club | https://www.sierraclub.org/feed | Weekly | Medium | Yes |
| Union of Concerned Scientists | https://www.ucsusa.org/feed | Weekly | High | Yes |

#### API Integrations (5 sources)

| Source | API Endpoint | Update Frequency | Priority |
|--------|--------------|-----------------|----------|
| EPA Envirofacts | https://www.epa.gov/enviro/facts-services | Monthly | High |
| EIA Energy Data | https://api.eia.gov | Weekly | High |
| NASA Climate Data | https://climate.nasa.gov/api | Monthly | High |
| NOAA Climate Data API | https://www.ncdc.noaa.gov/cdo-web/api | Monthly | High |
| Global Forest Watch | https://data.globalforestwatch.org/api | Monthly | High |

#### Newsletter Subscriptions (2 sources)

| Source | Email Address | Frequency | Priority |
|--------|---------------|-----------|----------|
| Climate Nexus | info@climatenexus.org | Daily | High |
| Heatmap Daily | news@heatmap.news | Daily | High |

---

## Feed Management Protocol

### Daily Feed Maintenance (9:00 AM)

**Tasks:**
1. Check all RSS feeds for new articles
2. Review newsletter subscriptions for new content
3. Check API integrations for data updates
4. Run deduplication process
5. Apply relevance filtering
6. Flag high-priority content for research team

**Tools:**
- Feedly/Inoreader (RSS aggregation)
- Zapier/Make (API integrations)
- Custom scripts (Deduplication, filtering)
- Slack/Teams (Alerts to research team)

### Weekly Feed Maintenance (Friday 2:00 PM)

**Tasks:**
1. Review feed performance metrics
2. Identify broken feeds
3. Test API connections
4. Update source reliability ratings
5. Add new sources if identified
6. Remove low-quality sources if needed

**Metrics Tracked:**
- Feed uptime
- Article frequency
- Relevance score
- Quality score
- Engagement rate

### Monthly Feed Maintenance (Last Friday of Month)

**Tasks:**
1. Comprehensive source review
2. Update tier ratings
3. Evaluate new source candidates
4. Remove inactive sources
5. Update access protocols
6. Document feed system changes

---

## Feed Quality Standards

### Tier 1 Sources (90-100% Quality Score)

**Processing:**
- Auto-save all articles
- Immediate notification to research team
- High priority in research briefs
- Primary source for journalism content

### Tier 2 Sources (70-89% Quality Score)

**Processing:**
- Auto-save relevant articles
- Daily digest notification
- Regular priority in research briefs
- Secondary source for journalism content

### Tier 3 Sources (50-69% Quality Score)

**Processing:**
- Manual review before saving
- Weekly digest notification
- Low priority in research briefs
- Tertiary source for journalism content

### Tier 4 Sources (<50% Quality Score)

**Processing:**
- Manual approval required
- Monthly digest notification
- Use only with justification
- Avoid for journalism content

---

## Feed Integration with Research Workflow

### Step 1: Feed Collection

- Automated feed checking every 2 hours
- Newsletter processing at 9:00 AM and 2:00 PM
- API data pulls at 6:00 AM and 6:00 PM
- Social media monitoring continuous

### Step 2: Content Processing

- Deduplication removes duplicates
- AI relevance scoring (0-100)
- Quality scoring based on source tier
- Topic tagging (domain, sub-topic)

### Step 3: Distribution

- High-priority content: Immediate Slack notification
- Medium-priority content: Daily digest email
- Low-priority content: Weekly digest email
- All content saved to research database

### Step 4: Research Integration

- Research team reviews flagged content
- Pattern identification in daily briefs
- Intervention opportunity flagging
- Cross-domain integration review

---

## Troubleshooting

### Common Issues

**Issue: RSS Feed Not Updating**
- Check feed URL is correct
- Verify feed is still active
- Check feed aggregator status
- Test feed in browser

**Issue: API Rate Limiting**
- Check API rate limits
- Implement request throttling
- Cache responses when possible
- Upgrade API plan if needed

**Issue: Duplicate Content**
- Check deduplication rules
- Update deduplication algorithm
- Review source overlap
- Manual cleanup if needed

**Issue: Low Relevance Scores**
- Review relevance scoring algorithm
- Update keyword lists
- Train AI model with new examples
- Manual review of flagged content

---

## Next Steps

1. Set up feed aggregator account (Feedly/Inoreader)
2. Configure all RSS feeds
3. Set up API integrations
4. Subscribe to newsletters
5. Configure social media monitoring
6. Test all feeds
7. Set up automation scripts
8. Train research team on feed system

---

**Document Owner:** Research Lead
**Last Updated:** February 4, 2026
**Next Review:** March 4, 2026