# Pilot methodology and limitations

## Scope

The starter application is an exploratory search-based award viewer. For the proposal, use it to demonstrate feasibility, not to make population-level claims. The actual research must establish a documented health-research inclusion rule, a bounded time interval, a crosswalk to an existing topic or disease classification, and sensitivity analyses.

## Unit of analysis

One unique OpenAlex award identifier is one dashboard observation. This is not automatically a unique funding transaction or a grant-year. Different records may represent related parent awards, sub-awards or project components. Related records or duplicate identifiers can require additional adjudication.

## Monetary fields

Use the documented `amount_usd` value as recorded, nominal USD and retain `amount_usd_basis`. Do not treat missing amounts as zero. The prototype sums values only for rows without an explicit component or sub-award relationship. Incomplete hierarchy metadata means the sum is potentially biased and should not be presented as global funding or spending. Annual cash disbursements, inflation adjustment and actual expenditures require different data and validation.

Report amount availability as (known amounts)/(all selected records) beside monetary summaries.

## Geography

Prefer available `recipient_countries` codes; otherwise use the country codes of matched `institution_awarded` records as a proxy. Assign a record to one country only when there is one distinct country code in the selected basis; multiple codes are assigned to a "Multiple" bucket and missing codes remain missing. This avoids multiplying award counts. The approach is not a method for allocating funding amounts across countries and is not proof of where a research activity is conducted.

For a thesis, validate the geographic proxy, add a versioned World Bank income classification and examine sensitivity to the source evidence. Keep country coverage and unknown assignments visible.

## Research scope and topics

The starter extractor records OpenAlex's primary topic and research-scope flag when available. It does not automatically infer that every result from a text search is health research. Pilot filters and visualizations are descriptive. A mature methodology should use audited health topic mappings and a broader inclusion strategy, retain unclassified records, and test how categories affect conclusions.

## Metadata quality audit (next iteration)

Define an audit protocol before inspecting results. For example, randomly select 30–50 awards from two named funding-source strata and compare them to original funder data. Record matching criteria and unresolved matches. Track:

- Is the award identifier verifiable?
- Does the project title agree?
- Are award dates and award amounts available and comparable?
- Are recipient institution and country accurately represented?
- Are possible parent/child relationships identifiable?
- Is the assigned primary topic a reasonable description of the project?

Do not infer errors from unmatched records alone. Distinguish missing source metadata, differences in reporting units, timing mismatches, harmonization gaps and confirmed errors. Record clear evidence and reproduce queries before submitting any issue to OpenAlex.

Proposed audit columns:
`openalex_id, funder_award_id, comparison_source_url, field, openalex_value, source_value, comparison_date, resolution_status, note`

## Suggested pilot figures

1. Award count by primary topic and by funder.
2. Award country assignment and clearly identified unresolved/multiple-country records.
3. Completeness rates by field and by data provenance.
4. Award count by start year (not annual spending).

A useful application report presents the sample size, extraction query and date, coverage denominator, actual audit evidence and limitations. No empirical findings have been computed in the distributed synthetic demo.
