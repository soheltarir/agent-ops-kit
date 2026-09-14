---
name: custom-pc-builder
description: Build a new custom PC tower from current local parts when a user asks for a PC build, parts list, or component recommendations based on budget and workload.
---

# Outcome

Produce two compatible, currently purchasable PC tower builds with exact-part
prices, provenance, trade-offs, and independent Reddit and YouTube evidence.

## 1. Collect requirements

Extract requirements already present in the user's prompt. Mark each field as
known, ambiguous, or missing; never ask again for a clear value.

When the prompt already names a country, apply the country routing in step 2
immediately. Stop before the interview if that country is unsupported.

Ask all applicable missing fields in one compact round:

- country;
- CPU/platform preference: AMD, Intel, or compare both;
- GPU preference: NVIDIA, AMD, Intel Arc, or compare all;
- tower budget, currency, and whether it is a hard cap or target;
- case class: full tower, mid tower, mini tower, small-form-factor, or no
  preference;
- motherboard form factor: E-ATX, ATX, micro-ATX, mini-ITX, or no preference;
- primary workload and named games or applications;
- performance target, such as resolution, frame rate, quality settings, project
  size, model size, or render target;
- purchase timing;
- maximum physical dimensions, when space is constrained;
- operating system;
- required storage capacity; and
- cooling and noise preference.

Treat vendor selections as preferences unless the user says `must`. Treat an
unspecified budget as a hard cap. The budget covers the tower only, including
GST and mandatory delivery; it excludes peripherals and an operating-system
licence.

Country, CPU preference, GPU preference, budget, case class, motherboard form
factor, workload, and performance target are blockers. Accept `no preference`
where offered. If a blocker remains unanswered, ask only for the missing
blocker and stop. Disclose conservative assumptions for omitted non-blockers.

Completion: every blocker has an explicit value and every assumption is
visible.

## 2. Route by country

Normalize the country to a lowercase, hyphenated slug and look for
`references/countries/<country-slug>.md`. Read only the matching reference
before researching offers. For example, India uses
[references/countries/india.md](references/countries/india.md). If the matching
reference does not exist, reply `Unsupported region` and stop without
suggesting parts.

Preserve the user's currency. Indian offers are priced in INR; when conversion
is required, cite a current exchange-rate source and timestamp and show both
the original budget and the INR working limit.

Completion: the India reference is loaded, or the unsupported-region response
has ended the task.

## 3. Research two builds

Research new, domestic, currently in-stock parts. Exclude marketplaces,
imports, open-box, refurbished, used, backordered, and preorder offers. Use
exact purchasable SKUs rather than product families or reference designs.

Create a primary build and a complete alternative. Both must respect explicit
vendor preferences. When a CPU or GPU preference is open, use the alternative
to compare a meaningful platform or vendor choice. Otherwise use a material
trade-off such as performance, noise, size, efficiency, or upgradeability.

For every offer record the exact SKU, seller, stock state, item price, GST
treatment, mandatory delivery, direct product URL, and observation timestamp.
Recheck the selected offers before totaling the builds. A hard-cap build must
remain within budget after GST, mandatory delivery, and currency conversion.

Completion: two complete, priced shortlists fit the stated requirements and
budget rule.

## 4. Verify compatibility

Use exact manufacturer documentation to check:

- CPU socket, motherboard chipset, BIOS support, and cooling requirement;
- RAM generation, capacity, supported configuration, and physical clearance;
- motherboard and case form factors;
- GPU length, height, thickness, slots, power connectors, and cable clearance
  after fans or radiators;
- cooler socket, case, motherboard, and RAM clearance;
- PSU capacity, form factor, connectors, and headroom;
- storage interfaces, M.2 lengths, ports, and lane-sharing rules;
- front-panel ports and motherboard headers;
- expansion-slot conflicts and display outputs; and
- operating-system and workload-specific hardware support.

Replace a part when any compatibility-critical fact is unavailable. If no
verified replacement exists, state the exact evidence gap and withhold that
build rather than infer compatibility. Return the other verified build, if one
exists, plus an explicit withheld-build section; never disguise one build as
two.

Completion: every compatibility decision has a direct manufacturer source.

## 5. Delegate review research

After both exact-SKU shortlists exist, delegate one independent sub-agent named
`pc-review-researcher`. Give it both shortlists, the user's workload and
performance target, India as the market, and the verified manufacturer facts.
Require it to follow its installed agent definition and return direct evidence.

If delegation or execution fails, continue but mark both builds prominently as
`Provisional: social review research failed` and name the missing review gate.
Sparse completed research is valid when its limitations are explicit; absence
of reports is not evidence of reliability.

Completion: review evidence is returned, or the provisional status and failure
reason are recorded.

## 6. Present the recommendation

Return, in order:

1. requirements and disclosed assumptions;
2. primary and alternative bill-of-materials tables;
3. GST-and-delivery-inclusive totals and the material trade-off;
4. compatibility checklist with manufacturer provenance;
5. price and stock provenance with observation timestamps;
6. Reddit and YouTube findings, commercial disclosures, disagreement, and
   evidence limits; and
7. unresolved risks plus a warning to verify price and stock at checkout.

Separate verified specifications, retailer snapshots, review evidence, and
inference. Attach a direct URL to every material price, compatibility, and
review claim. Never turn anecdotes into failure rates or use social content as
a specification source.

Completion: both builds are traceable to current offers and exact-part evidence,
or any withheld/provisional result is unmistakably labelled with its reason.
