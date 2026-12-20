# Regulatory Readiness and Responsible Use

**Project:** Plain programming language  
**Owner and copyright holder:** Shamiur Rashid Sunny  
**Official website:** https://shamiur.com  
**Repository:** https://github.com/shamiursunny/plain-lang  
**Licence:** Proprietary, All Rights Reserved  
**Review date:** 20 December 2026  
**Status:** Technical screening and source register; not legal advice, a legal opinion or a compliance certification

## 1. Purpose, coverage and limits

This document identifies selected current and near-term legal frameworks that may affect Plain, its distribution, and organisations that use it. It expands the previous EU, UK and US review to include Bangladesh and other significant markets. It is not an exhaustive inventory of every country's laws, local implementing rules, regulator guidance or sector-specific obligations. A market-entry or deployment decision still requires a jurisdiction-specific legal review.

The status labels used here mean:

- **In force:** enacted law or binding regulation currently applicable, subject to its scope and commencement provisions.
- **Adopted / future application:** enacted law with requirements that begin on a later date or in stages.
- **Bill / proposal:** not law unless and until enacted and commenced.
- **Guidance / policy:** regulator or government guidance that may inform expectations but is not, by itself, an enacted statute.

Applicability depends on where Plain is supplied or used, whether it is supplied commercially, the data and people affected, the intended purpose of a workflow, the role of each organisation, and whether the product is a locally installed interpreter or part of a hosted service. A software licence does not determine whether a regulatory law applies.

## 2. Plain product and role boundaries

Plain 1.11.0 is a Python-powered domain-specific language with a `.plain` syntax and interpreter. It includes data transformation, finance and statistical functions, lightweight machine-learning functions, optional AI integrations, chunked file processing, SQLite ingestion and export, policy controls, audit logging and metrics.

Important distinctions:

- Plain itself is a software product. Product-security, software liability, consumer-protection, intellectual-property and distribution rules may apply depending on the market and supply model.
- A customer using Plain to build a separate workflow may become the provider, deployer, controller, processor or other regulated actor for that workflow, depending on the relevant law and facts.
- Plain's optional AI calls send the request content needed for the selected function to the provider or endpoint configured by the operator. The external provider's own terms and legal role must be assessed.
- Built-in statistical or ML functions may produce scores, classifications, rankings or predictions. A particular use may trigger automated-decision or high-risk AI rules even where the general-purpose language is not itself a regulated AI system in every use.
- The owner of Plain does not automatically become the controller or provider of every customer workflow. Equally, the customer cannot assume that using a third-party language removes its own legal duties.

Plain does not claim to be an AI model, a high-risk AI system that has completed a conformity assessment, a certified privacy or security product, or an approved decision-making system.

## 3. European Union

### 3.1 Artificial Intelligence Act

**Primary sources:** [Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng); [Regulation (EU) 2026/1744 (AI simplification / Omnibus)](https://eur-lex.europa.eu/eli/reg/2026/1744/oj); [European Commission AI Act overview](https://digital-strategy.ec.europa.eu/en/policies/regulatory-framework-ai).

The AI Act is in force and applies in stages. The Commission reports that the AI simplification Regulation (EU) 2026/1744 entered into force on 27 July 2026. As at this review date, key dates include:

- AI literacy duties and the initial prohibited-practice rules applied from 2 February 2025, subject to the current consolidated text and later amendments.
- Governance and general-purpose AI model obligations applied from 2 August 2025, subject to transitional provisions.
- The Act's general application date was 2 August 2026, with exceptions and transitional rules.
- The Commission's current timeline identifies 2 December 2027 for high-risk use cases in Annex III and 2 August 2028 for AI systems embedded in products covered by Annex I.
- The consolidated legislation includes further amended provisions and additional prohibited practices with their own application dates. Do not rely on an older timeline or summary without checking the consolidated text.

**Relevance to Plain:** optional use of a third-party model does not automatically make Plain the provider of that model. However, a Plain-based workflow may qualify as an AI system or be used in a high-risk context depending on its purpose and functionality. Classification is use-case specific. Employment, education, access to essential services, credit, insurance, healthcare, biometrics and public-sector decisions require particular scrutiny.

**Actions:** keep an inventory of AI-related features; distinguish deterministic calculations from AI systems; document intended purpose, foreseeable misuse, limitations, data assumptions and human-review instructions; assess provider/deployer roles; and do not market a workflow for a high-risk use without the required legal and conformity assessment.

**Assessment:** no legal classification or AI Act conformity assessment has been completed for Plain 1.11.0.

### 3.2 GDPR

**Primary source:** [Regulation (EU) 2016/679 (GDPR)](https://eur-lex.europa.eu/eli/reg/2016/679/oj).

The GDPR may apply to processing in the context of an EU establishment and, in specified circumstances, to organisations outside the EU offering goods or services to people in the EU or monitoring their behaviour. Controller, processor and joint-controller roles depend on the actual processing arrangements.

Plain can read, transform, save and transmit personal data. Data may also appear in source files, outputs, logs, state files, model files and the local AI cache. Optional AI functions may send text from a dataset to an external provider. Organisations must assess lawful basis, transparency, minimisation, accuracy, retention, security, data-subject rights, processor terms, international transfers and DPIA requirements where applicable.

Pattern-based redaction is not anonymisation. It does not reliably identify all names, addresses, identifiers or sensitive facts.

### 3.3 Cyber Resilience Act

**Primary source:** [Regulation (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj).

The CRA covers products with digital elements made available on the EU market, subject to its definitions, exclusions and economic-operator rules. Article 14 reporting obligations for actively exploited vulnerabilities and severe incidents apply from 11 September 2026. The main application date is 11 December 2027.

Plain is software, but the responsible manufacturer/economic operator, product scope and exact obligations must be assessed against the actual distribution and commercial model. The proprietary licence does not itself create an exemption. The CRA's specific open-source provisions are not a general exemption for proprietary software.

**Readiness actions:** determine the market and distribution model; document cybersecurity risk assessment and secure development practices; maintain a complete component/dependency inventory; define vulnerability handling and security-update processes; state a support period; retain release/test records; and prepare technical documentation if the CRA applies.

**Assessment:** the repository now contains a CycloneDX application SBOM, but it is not a complete system inventory of Python, operating-system or deployment components. The product does not yet evidence a complete CRA technical file, formal support-period commitment or independent security audit. The SBOM's licence field has been corrected for this manual package to the proprietary designation.

### 3.4 Product Liability Directive

**Primary source:** [Directive (EU) 2024/2853](https://eur-lex.europa.eu/eli/dir/2024/2853/oj) and its [7 May 2026 corrigendum](https://eur-lex.europa.eu/eli/dir/2024/2853/corrigendum/2026-05-07/oj/eng).

The revised Directive expressly addresses software within the product-liability framework. It applies to products placed on the market or put into service after 8 December 2026, subject to national transposition and the Directive's terms. This makes accurate product descriptions, release traceability, defect handling, security updates and evidence retention especially important. It is not a certification scheme.

### 3.5 Data Act

**Primary source:** [Regulation (EU) 2023/2854](https://eur-lex.europa.eu/eli/reg/2023/2854/oj).

The Data Act applies in stages. Certain data-processing service switching provisions apply from 12 January 2027. Its relevance to a locally installed interpreter is limited unless Plain is bundled into a hosted data-processing service, connected-product service or cloud offering. Reassess before introducing such a service.

## 4. United Kingdom

### 4.1 UK GDPR, Data Protection Act 2018 and Data (Use and Access) Act 2025

**Primary sources:** [UK GDPR](https://www.legislation.gov.uk/eur/2016/679/contents); [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/contents); [Data (Use and Access) Act 2025](https://www.legislation.gov.uk/ukpga/2025/18/contents); [ICO automated decision-making guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/rights-related-to-automated-decision-making-including-profiling/).

UK data-protection rules may apply to Plain workflows that process personal data in the UK or fall within the territorial scope of the UK GDPR. The Data (Use and Access) Act 2025 changes parts of the framework, including certain solely automated decision-making rules. Commencement is staged; check the commencement instruments and current ICO guidance for the relevant provision.

A workflow that merely organises information for later human review differs from a workflow that makes or materially determines a significant decision about a person. Operators should document the role of automation, human review, override, reconsideration, transparency and rights handling.

### 4.2 UK AI approach

The UK has not adopted a single comprehensive AI statute equivalent to the EU AI Act in the materials reviewed for this update. Existing data-protection, equality, consumer-protection, product-safety, intellectual-property and sector-specific rules remain relevant. Regulator principles and guidance are not a universal AI certification.

## 5. United States

### 5.1 Federal and sector-specific rules

The United States does not have one generally applicable federal AI statute that replaces state and sector-specific requirements. Depending on the workflow, relevant rules may include the FTC Act, privacy and data-security laws, civil-rights and anti-discrimination laws, employment rules, the Fair Credit Reporting Act, equal-credit rules, children's privacy rules, and healthcare confidentiality requirements such as HIPAA. The responsible organisation must assess its sector, role, data and use case.

**Primary source:** [Federal Trade Commission Act](https://www.ftc.gov/legal-library/browse/statutes/federal-trade-commission-act).

Do not make unsupported claims about Plain's accuracy, security, privacy or regulatory status. Such claims can create consumer-protection and contractual risk.

### 5.2 Colorado — SB 26-189

**Official source:** [Colorado SB 26-189](https://leg.colorado.gov/bills/SB26-189).

The repository's prior legal review records SB 26-189 as signed on 14 May 2026 with a scheduled effective date of 1 January 2027. It addresses automated decision-making technology used to materially influence specified consequential decisions. Applicability depends on statutory definitions, covered decisions, actor roles and exemptions. Plain's general-purpose data functions are not automatically covered in every use, but customer workflows involving employment, education, housing, finance, insurance, healthcare or essential government services should be reviewed.

### 5.3 California — CCPA automated decision-making rules

**Official sources:** [California Privacy Protection Agency regulations](https://cppa.ca.gov/regulations/); [final CCPA regulation text](https://cppa.ca.gov/regulations/pdf/ccpa_statute_eff_20260101.pdf); [CPPA implementation announcement](https://cppa.ca.gov/announcements/2025/20250923.html).

The CCPA update package generally took effect on 1 January 2026. The ADMT-specific requirements for businesses using ADMT to make significant decisions must be met by 1 January 2027. Coverage depends on whether the business is subject to the CCPA, whether the relevant ADMT is used and whether the decision falls within the rules. Recheck the final regulations and effective provisions before deployment.

### 5.4 Other states

State laws may address privacy, automated decisions, employment, children, health, insurance, discrimination, biometrics and synthetic media. Colorado and California are not a complete nationwide assessment. Identify states where the product is offered and where affected people reside, then check enacted laws, effective dates, regulations and exemptions.

## 6. Bangladesh

### 6.1 Personal Data Protection Act 2026

**Primary source:** [Personal Data Protection Act 2026, Act No. 63 of 2026](https://bdlaws.minlaw.gov.bd/act-details-1692.html?lang=en).

Bangladesh enacted the Personal Data Protection Act 2026 on 10 April 2026. The official text states that, except sections 23 and 31–35, the Act is deemed to have come into force on 6 November 2025; the excepted provisions are to commence on a date appointed by government gazette after the stated 18-month period. The Act's definitions and territorial scope should be checked against the authoritative Bangla text and any later rules or notifications.

Plain may be used to process personal and financial data. A Bangladesh-based operator, data fiduciary/controller, processor or other relevant actor should assess lawful processing, consent or other legal basis, notices, data-subject rights, security, retention, cross-border transfers and any registration or governance duties that apply. This document does not determine Plain's or a customer's statutory role.

### 6.2 Cyber Security Act 2026 and amendment

**Primary sources:** [Cyber Security Act 2026, Act No. 81 of 2026](https://bdlaws.minlaw.gov.bd/act-print-1710.html); [Cyber Security (Amendment) Act 2026, Act No. 99 of 2026](https://bdlaws.minlaw.gov.bd/act-print-1728.html).

The Cyber Security Act 2026 states that it is deemed effective from 21 May 2025. The Cyber Security (Amendment) Act 2026 was enacted on 1 July 2026 and took immediate effect. The Act addresses cybersecurity, critical information infrastructure and specified cyber offences; the amendment changes a provision of the principal Act. Operators should assess the current consolidated law and any rules, notices or designations relevant to their systems.

For Plain, the key practical point is to prevent unauthorised access to systems and critical infrastructure, keep credentials protected, and ensure that users do not employ the language or AI tools to perform prohibited access or interference.

### 6.3 National AI Policy status

**Official source:** [Bangladesh National AI Policy portal](https://aipolicy.gov.bd/en).

The official portal describes a committee formed on 2 November 2026 to formulate a draft National AI Policy, with a draft submission target of 15 December 2026. The portal still describes the draft as being prepared and says it will be made available when ready. On the source reviewed for this update, this is a policy-development process, not an enacted AI statute. Recheck the portal before relying on this status.

## 7. Other selected markets

### 7.1 China

**Primary sources:** [Personal Information Protection Law (PIPL)](https://www.gov.cn/xinwen/2021-08/20/content_5632486.htm); [Interim Measures for Generative AI Services](https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm); [Deep Synthesis Provisions](https://www.cac.gov.cn/2022-12/11/c_1672221949354811.htm); [AI-generated synthetic content labelling measures](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm).

China regulates personal information, data security, cybersecurity and certain public-facing algorithmic and generative-AI services through multiple laws and administrative measures rather than a single EU-style AI Act. The generative-AI interim measures focus on services provided to the public within China; internal research and use not offering services to the public may be treated differently under the text. The AI-generated synthetic content labelling measures took effect on 1 September 2025. A local Plain installation is not automatically a regulated public-facing generative-AI service, but a service built with it may be in scope.

### 7.2 Japan

**Primary sources:** [Act on Promotion of Research and Development, and Utilization of AI-related Technologies (Act No. 53 of 2025)](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/pdf/20260331_12.pdf); [Personal Information Protection Commission](https://www.ppc.go.jp/en/).

Japan's AI Promotion Act was promulgated in 2025 and came fully into effect in September 2025. It establishes a national framework to promote AI research, development and use and to support trustworthy AI; it is not identical to the EU AI Act's risk-classification and conformity framework. The Act on the Protection of Personal Information (APPI), copyright law, consumer rules and sector-specific obligations remain relevant. The PDF source is government material discussing the Act; consult the enacted Japanese statute for legal interpretation.

### 7.3 South Korea

**Primary sources:** [AI Basic Act — official English law text](https://www.law.go.kr/lsInfoP.do?chrClsCd=010203&lsiSeq=282791&urlMode=engLsInfoR&viewCls=engLsInfoR); [Ministry of Science and ICT implementation information](https://www.msit.go.kr/eng/bbs/view.do?bbsSeqNo=42&mId=4&mPid=2&nttSeqNo=1191&sCode=eng).

The AI Basic Act (Act No. 20676) took effect on 22 January 2026. It creates a national AI governance framework and includes provisions concerning safety, transparency and high-impact AI. The Ministry has stated that a grace period of at least one year will apply before administrative fines are imposed. The grace period is not a blanket exemption from all legal duties; check the Act, Enforcement Decree and current guidance.

### 7.4 India

**Primary sources:** [Digital Personal Data Protection Act 2023](https://www.meity.gov.in/data-protection-framework); [Digital Personal Data Protection Rules 2025 — Gazette](https://egazette.gov.in/WriteReadData/2025/267650.pdf); [India AI Governance Guidelines, Government of India](https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=2186639&lang=2&reg=3).

India's DPDP Act 2023 and DPDP Rules 2025 use staged commencement. The Rules specify different start dates for different provisions; do not treat every rule as immediately operative. India's AI Governance Guidelines were released on 5 November 2025 as a principle-based governance framework. Government statements describe them as guidance relying on existing laws rather than a new horizontal AI statute. Existing information-technology, privacy, consumer, intellectual-property and sector-specific laws may still apply.

### 7.5 Singapore

**Primary sources:** [Personal Data Protection Act 2012](https://sso.agc.gov.sg/Act/PDPA2012); [PDPC Advisory Guidelines on use of personal data in AI recommendation and decision systems](https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/advisory-guidelines/advisory-guidelines-on-the-use-of-personal-data-in-ai-recommendation-and-decision-systems.pdf).

Singapore's PDPA governs organisations' collection, use and disclosure of personal data. The PDPC AI advisory guidelines explain how the PDPA applies when personal data is used to develop or deploy AI recommendation and decision systems. The guidelines are regulatory guidance, not a standalone AI Act. Sector-specific rules and contracts may add obligations.

### 7.6 Australia

**Primary sources:** [Privacy Act 1988](https://www.legislation.gov.au/C2004A03712/latest/text); [OAIC automated decision-making transparency update, 10 December 2026](https://www.oaic.gov.au/news/media-centre/new-ai-transparency-rule-gives-australians-greater-control-over-their-data); [Australian Government AI safety announcement, 10 November 2026](https://www.pm.gov.au/media/new-australian-ai-safety-and-security-protections).

From 10 December 2026, the Privacy Act's APP 1.7–1.8 transparency obligation requires regulated APP entities to include information in their privacy policies when personal information is used by a computer program to make, or substantially and directly assist with, a decision that may significantly affect an individual's rights or interests. It is not a blanket requirement for every program or every business. Australia announced a future AI safety and security legislative approach in November 2026; an announcement is not itself an enacted law. Existing privacy, consumer, discrimination, copyright and sector-specific rules remain relevant.

### 7.7 Canada

**Primary sources:** [Bill C-36 — LEGISinfo](https://www.parl.ca/legisinfo/en/bill/45-1/c-36); [Bill C-36 text](https://www.parl.ca/documentviewer/en/45-1/bill/C-36/first-reading); [Government of Canada announcement](https://www.canada.ca/en/innovation-science-economic-development/news/2026/06/government-of-canada-tables-new-legislation-to-protect-childrens-data-strengthen-privacy-and-build-trust-in-the-digital-economy.html).

The proposed Artificial Intelligence and Data Act in former Bill C-27 did not become law. Bill C-36, introduced on 15 June 2026, proposes a new private-sector privacy framework and related amendments. The parliamentary record reviewed for this update lists it at second reading in the House of Commons; it is a bill, not enacted law. Existing federal and provincial privacy, human-rights, consumer and sector-specific laws continue to apply.

### 7.8 Brazil

**Primary sources:** [LGPD — Law No. 13,709/2018](https://www.gov.br/governodigital/pt-br/lgpd-pagina-do-cidadao/o-que-e-a-lgpd); [PL 2338/2023 — Chamber of Deputies status](https://www.camara.leg.br/proposicoesWeb/fichadetramitacao/?idProposicao=2487262).

Brazil's LGPD is in force and applies to personal-data processing within its scope. PL 2338/2023, a proposed AI framework, was approved by the Senate and is proceeding through the Chamber of Deputies. The Chamber record reviewed on 20 December 2026 lists it as awaiting plenary deliberation and shows a plenary report presented on 16 December 2026. It is not yet an enacted AI law on the evidence reviewed here.

## 8. Product evidence and open gaps in Plain 1.11.0

This section distinguishes code and documentation evidence from legal conclusions.

| Area | Evidence in this repository | Assessment / remaining limitation |
|---|---|---|
| Optional AI | AI functions require provider configuration; there is no central Plain-hosted AI service | Operator must assess the provider and data flow |
| AI call limits | `--ai-limit`; zero disables AI calls | Implemented control, not a provider contract or data-governance process |
| Offline and test modes | `--offline` and `--test` disable supported external calls | Not a substitute for OS/network isolation |
| Pattern redaction | `redact()` and `--ai-redact` | Partial pattern matching, not anonymisation; custom `ask_model` system messages are not covered by the current redaction path |
| AI cache | Local `.ai-cache.json`, limited by entry count | No time-based expiry; cached content needs access and retention controls |
| Policy files | Can tighten safe modes, approved hosts, denied functions and resource limits; can require audit | Does not provide user accounts, identity management or role-based access control |
| Audit log | Hash-chained JSON Lines events with a verification command | Tamper-evident, not tamper-proof; an actor able to rewrite the whole log can recompute hashes |
| Metrics | JSON or Prometheus text metrics | Metrics are operational telemetry generated locally; operators must protect and retain them appropriately |
| Big-data processing | Chunked CSV/JSONL, transactional SQLite ingestion and streamed query export | Not distributed processing or a cloud data warehouse |
| SBOM | CycloneDX 1.5 application SBOM generated by `tools/make_sbom.py` | Application-level inventory; Python and OS components are outside its declared scope |
| Vulnerability reporting | Private GitHub vulnerability reporting route or private maintainer contact in `SECURITY.md` | No guaranteed response SLA or formal support period is promised |
| Secure development | CI, CodeQL, dependency review and Scorecard workflow definitions are present | Workflow definitions are not evidence that every workflow has run successfully |
| Legal technical files | Regulatory readiness record and product threat model | No AI Act conformity assessment, CRA technical file or external legal opinion is claimed |
| Independent security audit | None evidenced | Gap; do not claim independently audited or certified |

## 9. Required actions before higher-risk or regulated use

1. Identify the applicable jurisdiction and statutory roles for the organisation and workflow.
2. Map all personal and confidential data through input files, intermediate tables, logs, state, caches, model artefacts, exports and AI providers.
3. Set retention and deletion rules for source data, audit logs, metrics, state, model files and AI cache.
4. Review AI provider privacy terms, training use, retention, subprocessors, processing locations, international transfers and contractual safeguards.
5. Do not rely on `--ai-redact` as anonymisation or as a complete prevention of disclosure.
6. Validate statistical and ML outputs on representative data and document model purpose, limits, error rates and human review.
7. Keep human review and escalation for decisions that materially affect people where required by law or risk.
8. Protect policy files, secrets, audit logs, deployment accounts and operating-system permissions.
9. Preserve version, configuration, test, SBOM, release and incident records.
10. Obtain qualified legal, privacy and security advice before high-impact or regulated deployment or market entry.

## 10. Review schedule

| Trigger | Review |
|---|---|
| Monthly | Check official legislative and regulator updates in the markets where Plain is distributed or used |
| Quarterly | Reassess this document, source links, product features and open actions |
| Every release | Recheck licence metadata, SBOM, security-sensitive changes, tests, known limitations and release claims |
| New AI provider or endpoint | Reassess data flow, retention, training use, subprocessors, hosting location and transfers |
| New feature or market | Reassess intended purpose, legal roles, product classification and local rules |
| Incident or material law change | Perform an out-of-cycle review and preserve a dated record |

Each review should record date, reviewer, sources checked, affected feature, conclusion and unresolved actions. A link to a bill or government announcement must not be treated as proof that a proposal has become law.

## 11. Official source register

### European Union
- [AI Act, Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [AI simplification Regulation (EU) 2026/1744](https://eur-lex.europa.eu/eli/reg/2026/1744/oj)
- [Cyber Resilience Act, Regulation (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj)
- [GDPR, Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- [Product Liability Directive, Directive (EU) 2024/2853](https://eur-lex.europa.eu/eli/dir/2024/2853/oj)
- [Data Act, Regulation (EU) 2023/2854](https://eur-lex.europa.eu/eli/reg/2023/2854/oj)

### United Kingdom
- [UK GDPR](https://www.legislation.gov.uk/eur/2016/679/contents)
- [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/contents)
- [Data (Use and Access) Act 2025](https://www.legislation.gov.uk/ukpga/2025/18/contents)
- [ICO automated decision-making guidance](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/rights-related-to-automated-decision-making-including-profiling/)

### United States
- [FTC Act](https://www.ftc.gov/legal-library/browse/statutes/federal-trade-commission-act)
- [Colorado SB 26-189](https://leg.colorado.gov/bills/SB26-189)
- [California Privacy Protection Agency regulations](https://cppa.ca.gov/regulations/)

### Bangladesh
- [Personal Data Protection Act 2026](https://bdlaws.minlaw.gov.bd/act-details-1692.html?lang=en)
- [Cyber Security Act 2026](https://bdlaws.minlaw.gov.bd/act-print-1710.html)
- [Cyber Security (Amendment) Act 2026](https://bdlaws.minlaw.gov.bd/act-print-1728.html)
- [National AI Policy portal](https://aipolicy.gov.bd/en)

### Other selected markets
- [China — Generative AI Interim Measures](https://www.cac.gov.cn/2023-07/13/c_1690898327029107.htm)
- [China — AI-generated content labelling measures](https://www.cac.gov.cn/2025-03/14/c_1743654684782215.htm)
- [Japan — AI Promotion Act government material](https://www.meti.go.jp/shingikai/mono_info_service/ai_shakai_jisso/pdf/20260331_12.pdf)
- [South Korea — AI Basic Act](https://www.law.go.kr/lsInfoP.do?chrClsCd=010203&lsiSeq=282791&urlMode=engLsInfoR&viewCls=engLsInfoR)
- [India — DPDP Rules 2025 Gazette](https://egazette.gov.in/WriteReadData/2025/267650.pdf)
- [India — AI Governance Guidelines](https://www.pib.gov.in/Pressreleaseshare.aspx?PRID=2186639&lang=2&reg=3)
- [Singapore — PDPA](https://sso.agc.gov.sg/Act/PDPA2012)
- [Singapore — PDPC AI personal-data guidelines](https://www.pdpc.gov.sg/-/media/files/pdpc/pdf-files/advisory-guidelines/advisory-guidelines-on-the-use-of-personal-data-in-ai-recommendation-and-decision-systems.pdf)
- [Australia — Privacy Act 1988](https://www.legislation.gov.au/C2004A03712/latest/text)
- [Australia — OAIC ADMT transparency update](https://www.oaic.gov.au/news/media-centre/new-ai-transparency-rule-gives-australians-greater-control-over-their-data)
- [Canada — Bill C-36 status](https://www.parl.ca/legisinfo/en/bill/45-1/c-36)
- [Brazil — LGPD](https://www.gov.br/governodigital/pt-br/lgpd-pagina-do-cidadao/o-que-e-a-lgpd)
- [Brazil — PL 2338/2023 status](https://www.camara.leg.br/proposicoesWeb/fichadetramitacao/?idProposicao=2487262)

## 12. Ownership and legal notice

Plain is owned by **Shamiur Rashid Sunny**. Copyright and proprietary rights remain with Shamiur Rashid Sunny. This document grants no licence, assignment, transfer or additional permission to use, modify, distribute, commercially exploit, rebrand or create derivative licensed works from Plain.

The existing `LICENSE` remains authoritative and unchanged. Plain remains **Proprietary, All Rights Reserved**. This document does not override or modify the licence.

This document is technical and informational. It is not legal advice, a legal opinion, a conformity assessment, a certification or a guarantee that Plain or any workflow built with it complies with any law. Applicability and compliance must be assessed for the actual product, distribution, organisation, data and use case.

---

**Maintained by:** Shamiur Rashid Sunny  
**Official website:** https://shamiur.com  
**Repository:** https://github.com/shamiursunny/plain-lang  
**Last reviewed:** 20 December 2026
