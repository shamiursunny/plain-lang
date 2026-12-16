# Regulatory Readiness and Responsible Use

**Project:** Plain programming language  
**Owner and copyright holder:** Shamiur Rashid Sunny  
**Official website:** https://shamiur.com  
**Repository:** https://github.com/shamiursunny/plain-lang  
**Licence:** Proprietary, All Rights Reserved  
**Review date:** 17 December 2026  
**Status:** Technical readiness assessment; not a legal opinion or compliance certification

## 1. Purpose and scope

This document records the regulatory areas that may be relevant to Plain and its users in the European Union (EU), United Kingdom (UK) and United States (US). It connects those areas to the capabilities and safeguards evidenced in the current repository, identifies known gaps, and sets a review process.

It is written for developers, customers, procurement reviewers, security reviewers and organisations assessing whether Plain is suitable for a particular deployment.

This is a product-level screening assessment, not a determination that a law applies to every distribution or use of Plain. Applicability depends on factors including where the product is offered, whether it is supplied commercially, the organisation's legal role, the data processed, the system's intended purpose and the decisions influenced by its outputs. Obtain qualified legal advice for a real deployment or market-entry decision.

## 2. Product description and role boundaries

Plain is a Python-powered domain-specific programming language (DSL) with a `.plain` syntax and interpreter. The current repository describes data handling, financial analysis, automation, statistics, lightweight machine-learning functions and optional AI integrations.

The following distinctions are important:

- **Plain as software:** the language and interpreter are distributed as a software product. Product-security, product-liability, consumer-protection and software-contract rules may be relevant depending on distribution and market.
- **Plain as a development tool:** a person or organisation using Plain to build a workflow may be the provider or deployer of a separate AI system, depending on the law and the system's purpose.
- **Plain's optional AI integrations:** Plain sends request content to the provider or endpoint configured by the operator. The third-party model provider has its own legal and contractual responsibilities.
- **Plain's built-in statistical and machine-learning functions:** these can produce predictions, classifications, rankings or scores. Whether a particular use is regulated automated decision-making depends on the actual purpose, data, affected people, decision and applicable statutory definitions.
- **Customer and operator responsibilities:** the organisation choosing the data, configuring the workflow, selecting the provider and deciding how outputs are used may have obligations that do not transfer to the software author.

Plain does not currently claim to be a general-purpose AI model, an AI Act conformity-assessed high-risk system, a certified privacy product, or a legally approved decision-making system.

## 3. European Union

### 3.1 Artificial Intelligence Act

**Primary law:** [Regulation (EU) 2024/1689 — consolidated text](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng).

The AI Act applies in stages. As at this review date:

- General provisions, AI literacy duties and prohibited-practice rules began applying on 2 February 2025, subject to the amended provisions and exceptions in the consolidated text.
- Governance and general-purpose AI model obligations began applying on 2 August 2025, subject to the Act's transitional provisions.
- The main application date is 2 August 2026, including relevant transparency requirements.
- The amended timetable provides for high-risk systems under Annex III from 2 December 2027 and high-risk AI systems covered by Annex I from 2 August 2028.
- Certain additional prohibitions introduced by amendment apply from 2 December 2026. The exact provision and transition must be checked against the current consolidated text.

**Relevance to Plain**

Plain's optional model calls do not automatically make the project the provider of the underlying general-purpose AI model. However, Plain's own functionality and a workflow built with it may fall within the Act's definitions depending on its technical operation and intended purpose. A customer may become a provider or deployer of a resulting AI system.

Plain's lightweight prediction and classification functions should receive a use-case review where they are used to influence decisions about people. Examples requiring particular care include employment, education, access to essential services, credit, insurance, healthcare and other regulated contexts.

**Readiness actions**

- Keep an accurate inventory of AI-related functions and distinguish deterministic statistics from AI systems.
- Record intended purpose, reasonably foreseeable misuse, limitations, input-data assumptions and output handling for any AI-enabled feature.
- Do not market Plain or a workflow as suitable for a high-risk use without a separate classification and conformity assessment.
- Where transparency duties apply, the deployer or provider must ensure that the relevant user-facing notice and machine-readable disclosures are supplied.
- Reassess the classification when functionality, intended use, integrations or marketing claims change.

**Current assessment:** Applicability to Plain as a product has not been legally determined. The repository's current documentation is not an AI Act conformity assessment or technical file.

### 3.2 General Data Protection Regulation

**Primary law:** [Regulation (EU) 2016/679 (GDPR)](https://eur-lex.europa.eu/eli/reg/2016/679/oj).

The GDPR may apply whenever personal data is processed in the context of an EU establishment or, in relevant circumstances, when an organisation outside the EU offers goods or services to people in the EU or monitors their behaviour.

Depending on the actual processing, an organisation may be a controller, processor or joint controller. These roles are determined by the facts and cannot be assigned solely by the product documentation.

Relevant principles and duties can include lawfulness, fairness and transparency; purpose limitation; data minimisation; accuracy; storage limitation; integrity and confidentiality; accountability; data-subject rights; processor contracts; international-transfer safeguards; and a data protection impact assessment (DPIA) where processing is likely to result in high risk.

**Relevance to Plain**

- Plain can load, transform, save and transmit user data.
- Optional AI functions may send text derived from files or tables to an external provider.
- AI answers may be stored in the local `.ai-cache.json` file.
- Logs, state files, exported reports and model files may also contain or reveal personal data.

**Readiness actions**

- Document the data flow and the endpoint receiving data for each AI integration.
- Review provider terms, retention, training use, subprocessors, processing locations and transfer mechanisms before sending personal data.
- Set retention periods for source data, logs, state files, model files and AI caches.
- Use access controls and encryption appropriate to the deployment environment.
- Complete a DPIA where required and support the controller's data-subject-rights processes.

Pattern-based redaction is not anonymisation. The current `redact()` implementation masks selected patterns and does not reliably identify names, addresses, all identifiers or every sensitive fact.

### 3.3 Cyber Resilience Act

**Primary law:** [Regulation (EU) 2024/2847 — Cyber Resilience Act](https://eur-lex.europa.eu/eli/reg/2024/2847/oj).

The CRA establishes cybersecurity requirements for products with digital elements made available on the EU market. Its main application date is 11 December 2027. Article 14 reporting obligations for actively exploited vulnerabilities and severe incidents apply from 11 September 2026. Other provisions have their own dates.

**Relevance to Plain**

Plain is software. Whether a particular distribution is a product with digital elements within the CRA's scope, who is the manufacturer or other economic operator, and which duties apply must be assessed against the actual distribution and commercial arrangements. The proprietary licence does not itself establish an exemption. The CRA's specific open-source provisions should not be treated as a general exemption for proprietary software.

**Readiness actions**

- Determine the product's market-distribution model and the responsible economic operator.
- Establish a documented cybersecurity risk assessment and secure development process.
- Maintain a component and dependency inventory; an SBOM is a useful readiness artefact.
- Define a vulnerability-handling process, security update process and support period.
- Maintain technical documentation, release records and a route for security advisories.
- Assess incident and vulnerability reporting duties and deadlines before placing an in-scope product on the EU market.

**Current assessment:** The repository has a vulnerability-reporting section and several runtime safeguards, but it does not yet evidence a complete CRA technical file, SBOM, formal support-period policy or end-to-end product-security lifecycle. No CRA conformity claim is made.

### 3.4 Product Liability Directive

**Primary law:** [Directive (EU) 2024/2853](https://eur-lex.europa.eu/eli/dir/2024/2853/oj).

The revised Product Liability Directive expressly includes software within the product framework. Following the 7 May 2026 corrigendum, it applies to products placed on the market or put into service after 8 December 2026. Its application and national implementation should be checked for the relevant country and distribution.

**Relevance to Plain**

The Directive increases the importance of accurate product information, traceable versions, quality controls, security updates and evidence of how defects are identified and addressed. It is not a software certification scheme and does not mean every software publisher automatically has the same liability position.

**Readiness actions**

- Keep release artefacts, test results, known limitations and change records.
- Avoid unsupported claims about safety, accuracy, reliability or regulatory approval.
- Document defect-reporting and update processes.
- Review contractual terms and the distribution chain with qualified counsel.

### 3.5 Data Act

**Primary law:** [Regulation (EU) 2023/2854 — Data Act](https://eur-lex.europa.eu/eli/reg/2023/2854/oj).

The Data Act applies in stages. Certain cloud and data-processing service switching provisions apply from 12 January 2027.

**Relevance to Plain**

The Data Act is not currently the central regulatory issue for a locally installed interpreter. Its relevance would increase if Plain were offered as a hosted data-processing service, bundled with a cloud platform, or used in a connected-product data service. Reassess before introducing hosted services or a cloud subscription.

## 4. United Kingdom

### 4.1 UK GDPR and Data Protection Act 2018

**Primary sources:** [UK GDPR](https://www.legislation.gov.uk/eur/2016/679/contents) and [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/contents).

These laws may apply where personal data is processed in the UK. Controller and processor roles depend on the real processing arrangements. Organisations should assess lawful basis, transparency, minimisation, retention, security, data-subject rights, processor contracts, international transfers and DPIA requirements.

The same practical data-flow issues identified for the EU GDPR apply to Plain's files, logs, state, model artefacts, AI requests and local AI cache.

### 4.2 Data (Use and Access) Act 2025

**Primary law:** [Data (Use and Access) Act 2025](https://www.legislation.gov.uk/ukpga/2025/18/contents).

The Act changes aspects of the UK's data-protection framework, including the rules for certain solely automated decision-making. Commencement is staged; the commencement instruments and current ICO guidance should be checked for the relevant provision. The amended framework does not remove the need for safeguards where significant decisions are made solely by automated processing. Depending on the processing, safeguards can include information, the ability to make representations, human intervention and the ability to contest a decision.

**Relevance to Plain**

A Plain workflow that merely organises information for later human review is different from one that makes or materially determines a significant decision about a person. Customers must assess the actual workflow, not just the name of the function used.

**Readiness actions**

- State whether an output is advisory, decision-supporting or used to make a decision.
- Document human review, override, reconsideration and escalation arrangements.
- Ensure people receive the information and rights required by the applicable law.
- Assess whether a DPIA and additional safeguards are required.

### 4.3 UK AI regulatory approach

The UK has generally used a cross-sector, regulator-led approach rather than a single comprehensive AI Act equivalent to the EU AI Act. Existing legal duties remain relevant, including data protection, equality, consumer protection, product safety and sector-specific rules. Regulator principles and guidance should not be described as a universal AI certification or as a substitute for binding law.

**Readiness action:** Monitor the relevant UK regulators and assess sector-specific rules when Plain is used in employment, finance, healthcare, education, insurance or public services.

## 5. United States

### 5.1 Federal law and enforcement

The United States does not have one generally applicable federal AI statute that replaces state and sector-specific laws. Existing requirements may arise under consumer-protection, civil-rights, privacy, employment, financial-services, healthcare and other laws.

The [Federal Trade Commission Act](https://www.ftc.gov/legal-library/browse/statutes/federal-trade-commission-act) may be relevant to unfair or deceptive practices, including unsupported claims about product performance, privacy or AI capabilities. Sector-specific requirements may apply to the organisation deploying a Plain workflow.

Executive orders and proposed agency policies are not equivalent to enacted statutes or final regulations. Their status and legal effect must be checked at the time of a deployment or market decision.

### 5.2 Colorado — SB 26-189

**Official source:** [Colorado SB 26-189 — Automated Decision-Making Technology](https://leg.colorado.gov/bills/SB26-189).

SB 26-189 was signed on 14 May 2026 and is scheduled to take effect on 1 January 2027. It replaces and reenacts Colorado's earlier automated-decision framework with revised requirements.

The law addresses automated decision-making technology used to materially influence consequential decisions in specified areas, including employment, education, housing, financial and lending services, insurance, healthcare and essential government services. The enacted law defines the technology and the relevant actors; coverage and exemptions require legal analysis.

The Colorado General Assembly's bill summary describes developer technical documentation that includes intended uses, categories of training data, known limitations, and instructions for appropriate use and human review. It also describes material-update notices and record-retention requirements.

**Relevance to Plain**

Plain's prediction and classification capabilities could be used in ways that require analysis under this law. A general-purpose data tool is not automatically a covered ADMT in every use. The actual function, personal data, covered decision and role of the developer or deployer matter.

**Readiness actions**

- Maintain feature-level intended-use and limitation statements.
- Record relevant training-data categories where a covered model is trained or supplied.
- Document known risks, inappropriate uses and human-review instructions.
- Maintain version and material-change records.
- Support the deployer's record-keeping and consumer-facing processes where contractually and legally required.

### 5.3 California — CCPA automated decision-making technology regulations

**Official source:** [California Privacy Protection Agency regulations](https://cppa.ca.gov/regulations/).

California's CCPA regulations include requirements for certain businesses using automated decision-making technology for significant decisions. The regulations specify application from 1 January 2027 for covered uses. They do not apply to every software publisher or every algorithmic feature. Applicability depends on the business being covered by the CCPA, the use of ADMT and the relevant decision.

**Readiness action:** Assess the customer's CCPA status and whether a Plain workflow is used for a covered significant decision. Where applicable, support the organisation's assessment, notices, consumer rights and documentation.

### 5.4 Other US states

US state requirements continue to develop and may address privacy, automated decisions, employment, children's data, chatbots, health, insurance, discrimination and deepfakes. A review of Colorado and California alone is not a nationwide assessment.

Before a US deployment, identify the states where the product is offered and where affected individuals reside. Check enacted laws, effective dates, regulations, exemptions and enforcement developments using official state sources.

## 6. Current implementation evidence

The following table records what the current repository documents or implements. It is not a certification or a complete security audit.

| Area | Evidence in the current repository | Assessment |
|---|---|---|
| Optional AI use | AI is disabled unless a provider is configured and an AI function is called | Implemented control; user configuration remains important |
| AI call limits | `--ai-limit`, with zero disabling AI calls | Implemented control |
| Offline mode | `--offline` blocks AI calls and web access through the interpreter's supported network path | Implemented control; not a substitute for OS-level network isolation |
| Test mode | `--test` simulates AI calls and sending actions | Implemented control |
| Pattern redaction | `redact()` and `--ai-redact` mask selected patterns | Partial control; not anonymisation and not comprehensive |
| Prompt handling | Structured AI functions validate labels, extracted values or citations; free-text answers remain untrusted | Partial control; validation does not guarantee correctness |
| AI provider choice | Environment variables select a provider, URL and model | Implemented configuration; provider governance is the operator's responsibility |
| AI cache | Local JSON cache, capped at 5,000 entries | Implemented; no time-based expiry currently |
| Logs | AI logs report host and approximate character counts rather than request text | Implemented behaviour described by the project; logs still require protection |
| File sandbox | `--sandbox` restricts supported file access to the job folder using resolved paths | Risk-reduction control; not a complete OS sandbox |
| Read-only mode | `--read-only` disables supported save operations | Risk-reduction control |
| SQL | Supported SQL interface restricts queries to read-only SELECT/WITH forms | Risk-reduction control |
| Vulnerability reporting | `SECURITY.md` directs reporters to private GitHub vulnerability reporting or private maintainer contact | Process exists; no published guaranteed response SLA |
| Software bill of materials | No SBOM is currently evidenced in the reviewed repository files | Gap |
| Formal product support period | Security policy says fixes go to the latest 1.x release, but no defined support duration or end-of-life policy is published | Gap |
| Regulatory technical file | No formal AI Act or CRA technical file is evidenced | Gap; applicability first needs assessment |

## 7. Known gaps and recommended priorities

### Priority 1 — privacy and AI data handling

1. **Redaction of system messages:** `--ai-redact` currently redacts the user prompt in `ai_call`, but does not redact a custom system message passed to `ask_model(prompt, system)`. This is a code-level gap. Add regression tests and decide how to preserve the original prompt semantics before changing it.
2. **AI cache retention:** the cache is limited by entry count but has no time-based expiry. Define a retention policy, a safe configuration mechanism and deletion behaviour. Test old cache compatibility and read-only/test modes.
3. **Provider data-flow record:** maintain a clear provider/endpoint data-flow description and require operators to review provider retention, training use, subprocessors, data residency and transfer terms.
4. **Redaction claims:** consistently state that pattern redaction is partial and is not anonymisation.

### Priority 2 — product security lifecycle

1. Define the supported release line and support period, including a clear end-of-life process.
2. Publish a vulnerability handling and coordinated-disclosure policy. Do not promise response times until the maintainer can consistently meet them.
3. Generate and publish an SBOM or component inventory for release artefacts.
4. Record dependency review, security-sensitive test results, release provenance and update history.
5. Assess whether the CRA applies to each EU distribution model and prepare the required technical documentation if it does.

### Priority 3 — AI accountability and customer documentation

1. Publish intended-use, limitations and prohibited-use guidance for prediction, classification and AI functions.
2. Provide customers with a way to record the model/provider, dataset categories, configuration, validation results and material changes.
3. Explain human-review expectations and escalation paths for consequential decisions.
4. Avoid claims of legal compliance, certification, bias-free operation or guaranteed accuracy unless supported by a specific assessment and evidence.

## 8. Responsibilities when deploying Plain

Before using Plain with personal or confidential data, the deploying organisation should:

- Identify its role under the applicable law and document the purpose and lawful basis for processing.
- Identify the categories of people and data involved, including sensitive or special-category data.
- Review each external endpoint and the terms governing the data sent to it.
- Define retention and deletion periods for source files, logs, state, model files and AI caches.
- Restrict operating-system and repository access to authorised users.
- Validate model performance on representative, appropriately labelled data.
- Keep human review for decisions where law, risk or the impact on people requires it.
- Provide notices and rights mechanisms required by the relevant jurisdiction.
- Keep records of versions, configuration, validation, incidents and material changes.
- Obtain legal, privacy and security review for high-impact or regulated use cases.

## 9. Regulatory review schedule

| Frequency or trigger | Required review |
|---|---|
| Monthly | Check official legislative, regulator and enforcement updates in the EU, UK and US; record relevant changes |
| Quarterly | Reassess this document, product scope, open gaps, ownership of actions and source links |
| Every release | Review security-sensitive code changes, dependencies, test evidence, release notes and known limitations |
| Before a new AI provider or endpoint | Review data flows, provider terms, retention, training use, subprocessors, hosting location and transfers |
| Before a major AI or ML feature | Review intended purpose, data categories, limitations, validation, human oversight and possible AI/ADMT classification |
| Before a hosted-service launch | Reassess GDPR/UK GDPR roles, Data Act relevance, security obligations, contracts and incident handling |
| Before entering a new market | Conduct a jurisdiction-specific legal and product-scope assessment |
| After a security incident or material legal amendment | Perform an out-of-cycle review and update affected documentation |

Each review should record the review date, reviewer, sources checked, affected features, decision, open actions and target date. Keep a dated history rather than silently overwriting material conclusions.

## 10. Evidence and claims policy

Plain's public documentation should distinguish:

- **Implemented:** verified in the current source code and supported by relevant tests.
- **Documented:** described in project documentation, but not necessarily independently verified.
- **Partially implemented:** a control exists but has material limits.
- **Planned:** not yet implemented and must not be presented as available.
- **Not assessed:** no sufficient technical or legal assessment has been completed.

A passing unit test supports only the behaviour covered by that test. It does not establish legal compliance, security against all threats, suitability for every workload or correctness of every model output.

Do not use phrases such as "fully compliant", "certified", "GDPR compliant", "AI Act compliant", "CRA compliant", "bias-free" or "guaranteed secure" without a specific, current and independently supportable basis.

## 11. Official source register

The links below are primary legislation or official regulator/government sources. They should be checked again during each scheduled review.

### European Union

- [AI Act — consolidated Regulation (EU) 2024/1689](https://eur-lex.europa.eu/eli/reg/2024/1689/2026-07-27/eng)
- [Cyber Resilience Act — Regulation (EU) 2024/2847](https://eur-lex.europa.eu/eli/reg/2024/2847/oj)
- [GDPR — Regulation (EU) 2016/679](https://eur-lex.europa.eu/eli/reg/2016/679/oj)
- [Product Liability Directive — Directive (EU) 2024/2853](https://eur-lex.europa.eu/eli/dir/2024/2853/oj)
- [Official corrigendum dated 7 May 2026](https://eur-lex.europa.eu/eli/dir/2024/2853/corrigendum/2026-05-07/oj/eng)
- [Official corrigendum dated 7 May 2026](https://eur-lex.europa.eu/eli/dir/2024/2853/corrigendum/2026-05-07/oj/eng)
- [Data Act — Regulation (EU) 2023/2854](https://eur-lex.europa.eu/eli/reg/2023/2854/oj)

### United Kingdom

- [UK GDPR](https://www.legislation.gov.uk/eur/2016/679/contents)
- [Data Protection Act 2018](https://www.legislation.gov.uk/ukpga/2018/12/contents)
- [Data (Use and Access) Act 2025](https://www.legislation.gov.uk/ukpga/2025/18/contents)
- [ICO guidance on automated decision-making and profiling](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/individual-rights/individual-rights/rights-related-to-automated-decision-making-including-profiling/)
- [ICO guidance on data protection impact assessments](https://ico.org.uk/for-organisations/uk-gdpr-guidance-and-resources/accountability-and-governance/data-protection-impact-assessments-dpias/)

### United States

- [Colorado SB 26-189 — official bill and enacted status](https://leg.colorado.gov/bills/SB26-189)
- [Colorado Attorney General — AI and automated decision-making rulemaking](https://coag.gov/ai/)
- [California Privacy Protection Agency — regulations](https://cppa.ca.gov/regulations/)
- [Federal Trade Commission Act](https://www.ftc.gov/legal-library/browse/statutes/federal-trade-commission-act)

## 12. Ownership, licence and legal notice

Plain is owned by **Shamiur Rashid Sunny**. Copyright and proprietary rights remain with Shamiur Rashid Sunny. This document does not grant any licence, assignment, transfer, permission or additional right to use, modify, distribute, commercially exploit, rebrand or create derivative licensed works from Plain.

The existing [LICENSE](LICENSE) remains authoritative and unchanged. Plain remains **Proprietary, All Rights Reserved**. All existing copyright notices, ownership statements and restrictions continue to apply. Nothing in this regulatory-readiness document overrides or modifies the licence.

This document is technical and informational. It is not legal advice, a legal opinion, a conformity assessment, a certification, or a guarantee that Plain or any workflow built with it complies with any law. Legal applicability and compliance must be assessed for the actual product, distribution, organisation, data and use case.

---

**Maintained by:** Shamiur Rashid Sunny  
**Official website:** https://shamiur.com  
**Repository:** https://github.com/shamiursunny/plain-lang  
**Last reviewed:** 17 December 2026
