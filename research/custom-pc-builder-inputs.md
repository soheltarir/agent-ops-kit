# Custom PC builder skill: research notes

Research date: 2026-09-14

## Scope and source policy

This note identifies the inputs a PC-building assistant needs in addition to
country, CPU vendor, GPU vendor, budget/currency, and case size. It also records
the structure and safeguards needed for local price research and social review
research.

Manufacturer specifications and software-publisher requirements are the source
of truth for capabilities and compatibility. Retailer pages are evidence only
for a specific offer observed at a specific time. Social posts and videos are
experience evidence only: useful for recurring noise, thermal, reliability,
firmware, fit, and service reports, but never authoritative for specifications.

## Findings that affect the proposed questions

- “Chipset company” is not the clearest user-facing term. Ask for **CPU/platform
  preference: AMD, Intel, or compare both**. A CPU still has to be matched to an
  exact socket, motherboard chipset, and sometimes a supported BIOS. Intel, for
  example, documents that 12th–14th generation desktop processors use LGA1700
  with 600/700-series chipsets and notes that BIOS updates may be required;
  AMD’s Ryzen 9 9950X page separately lists AM5 and its supporting chipsets.
  Sources: [Intel processor compatibility](https://www.intel.com/content/www/us/en/support/articles/000092149/processors.html),
  [AMD Ryzen 9 9950X specifications](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9950x.html).
- **NVIDIA / AMD / compare both** is a product-scope decision, not a complete
  desktop-GPU-vendor list. Intel currently publishes Arc B-series desktop GPUs;
  its B580 specification includes dimensions, power, display outputs, codecs,
  and other selection-relevant fields. The skill should either offer Intel or
  state explicitly that Intel GPUs are out of scope. Sources:
  [Intel Arc desktop B-series](https://www.intel.com/content/www/us/en/products/details/discrete-gpus/arc/desktop/b-series.html),
  [Intel Arc B580 specifications](https://www.intel.com/content/www/us/en/products/sku/241598/intel-arc-b580-graphics/specifications.html).
- “Extended / Normal / Mini / Micro” is ambiguous. Use common case labels
  (**full tower, mid tower, small-form-factor**) and collect a hard external
  dimension limit when space matters. Keep motherboard form factor separate
  (**E-ATX/ATX/micro-ATX/mini-ITX**). A case’s advertised size does not prove
  fit: official case specifications separately list supported motherboard
  sizes, GPU length, CPU-cooler height, PSU length, radiator sizes, drive bays,
  and expansion slots. Source:
  [Corsair 780T specifications](https://www.corsair.com/us/en/p/pc-cases/cc-9011063-ww/graphite-series-780t-full-tower-pc-case-cc-9011063-ww).

## Recommended intake

Ask only questions whose answers are absent or genuinely ambiguous in the
user’s prompt. Do not re-confirm a clear answer. Ask the minimum blocking set
first; ask conditional questions only when the intended workload or constraints
make them relevant.

### Blocking questions before any build

1. **Primary use and named workloads:** What will the PC do, and which exact
   games, applications, models, compilers, or workflows matter most? Ask the
   user to rank mixed workloads. This is the main allocation signal: software
   requirements can differ materially by workload. Adobe Premiere, for example,
   publishes distinct CPU, RAM, GPU-memory, storage, display, and network
   recommendations, with higher RAM needs for 4K+ media and separate fast-drive
   guidance. Source:
   [Adobe Premiere technical requirements](https://helpx.adobe.com/premiere/desktop/get-started/technical-requirements/adobe-premiere-pro-technical-requirements.html).
2. **Performance target:** For gaming, ask for monitor resolution, refresh rate,
   target frame rate, important games, quality preset, ray tracing, and whether
   upscaling/frame generation is acceptable. For creation or compute, ask for
   project resolution/size, dataset/model size, codecs, render/export target,
   and software features that constrain hardware. GPU memory, media engines,
   display outputs, and multi-monitor limits are separate published properties,
   not interchangeable proxies for “GPU speed.” Sources:
   [NVIDIA RTX 5080 specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5080/),
   [AMD graphics specification fields](https://www.amd.com/en/products/specifications/graphics.html),
   [Intel Arc B580 specifications](https://www.intel.com/content/www/us/en/products/sku/241598/intel-arc-b580-graphics/specifications.html).
3. **Budget scope and firmness:** Is the amount a target or hard cap? Does it
   include tax, delivery, assembly, operating-system licence, monitor,
   keyboard/mouse, audio, UPS, and other peripherals? Preserve the entered
   currency; do not silently convert currencies or compare pre-tax and
   tax-inclusive totals.
4. **Reuse and ownership:** List every component and peripheral already owned or
   intended for reuse, with exact model numbers. Include the current monitor,
   storage devices, case, PSU, cooler/mounting kit, and operating-system licence.
   Exact models are necessary because nominal categories do not establish
   compatibility.
5. **Physical constraint:** Besides the preferred case class, what maximum
   height/width/depth, desk location, portability, or weight constraint exists?
   Case and component fit must later be checked using exact millimetre and slot
   measurements. NVIDIA’s own installation guidance, for example, requires
   checking card dimensions, expansion-slot clearance, cable clearance, PSU
   wattage, and power connectors, and warns that add-in-board variants differ.
   Source:
   [NVIDIA RTX 5080 system preparation](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5080/).

The user’s five requested facts remain part of this blocking set when absent:
country/market, CPU-platform preference, GPU-vendor preference, budget with
currency, and case size. For local purchasing, optionally ask city or postal
code only when delivery, pickup, tax, or stock varies within the country.

### Conditional questions

Ask these only when they can change the parts list:

- **Purchase timing and sourcing:** Buy now or by what date? New only, or are
  used/open-box/refurbished parts acceptable? Must everything come from one
  retailer? Is importing acceptable, and how much warranty/return convenience
  may be traded for price?
- **Memory:** Typical and peak workload size; desired initial capacity; whether
  error-correcting memory is required; and whether spare slots matter. CPU and
  motherboard limits both apply, while supported speed can vary with module
  count and configuration. Sources:
  [Intel supported desktop memory](https://www.intel.com/content/www/us/en/support/articles/000094585/processors.html),
  [ASUS TUF Gaming B650-Plus WiFi specifications](https://www.asus.com/motherboards-components/motherboards/tuf-gaming/tuf-gaming-b650-plus-wifi/techspec/).
- **Storage:** Required usable capacity now, expected growth, existing drives,
  scratch/cache/media needs, redundancy or backup expectations, and number of
  future drives. Motherboards can have different M.2 lengths/generations and
  lane-sharing rules; the cited ASUS board, for example, documents three M.2
  slots, four SATA ports, and a shared-bandwidth condition. Source:
  [ASUS motherboard storage specifications](https://www.asus.com/motherboards-components/motherboards/tuf-gaming/tuf-gaming-b650-plus-wifi/techspec/).
- **Connectivity and ports:** Ethernet speed, Wi-Fi, Bluetooth, number/type of
  rear and front USB ports, USB-C/USB4/Thunderbolt need, audio connections,
  capture cards, add-in cards, and display count/connectors. These are distinct
  motherboard and GPU specification fields. Sources:
  [ASUS motherboard I/O specifications](https://www.asus.com/motherboards-components/motherboards/tuf-gaming/tuf-gaming-b650-plus-wifi/techspec/),
  [NVIDIA RTX 5080 display specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5080/).
- **Operating system and required software features:** Windows/Linux/dual boot;
  required professional certifications; CUDA, ROCm, oneAPI, AV1, Quick Sync, or
  other named feature only when the workload requires it. If Windows 11 is
  selected, verify the exact CPU and platform against current requirements,
  including UEFI/Secure Boot and TPM 2.0. Source:
  [Microsoft Windows 11 requirements](https://support.microsoft.com/en-us/windows/experience/compatibility/windows-11-system-requirements).
- **Cooling, noise, and environment:** Quietness priority, acceptable liquid
  cooling, air-conditioned versus hot/dusty room, and sustained workload.
  High-power CPUs may omit a cooler and specify a recommended cooling class;
  cooler compatibility can depend simultaneously on CPU, motherboard, case,
  and RAM. Sources:
  [AMD Ryzen 9 9950X cooling specification](https://www.amd.com/en/products/processors/desktops/ryzen/9000-series/amd-ryzen-9-9950x.html),
  [Noctua compatibility database](https://www.noctua.at/en/compatibility).
- **Power constraints:** Existing PSU/UPS exact model, local outlet or circuit
  constraint if relevant, energy-efficiency priority, and whether future GPU
  headroom is wanted. Validate wattage and every required connector against the
  completed build; GPU requirements can change by system configuration and
  add-in-card model. Source:
  [NVIDIA RTX 5080 power and connector guidance](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5080/).
- **Upgrade horizon:** Expected life, likely CPU/GPU/RAM/storage upgrades, spare
  expansion-slot needs, and willingness to pay now for a longer-lived platform.
- **Tuning:** Stock operation, memory profile only, undervolting, or manual
  overclocking. Ask only if it affects motherboard, PSU, cooling, or warranty
  priorities.
- **Appearance:** Colour, RGB/no RGB, opaque/glass panel, cable visibility, and
  any theme. Ask last; omit when the user says appearance does not matter.
- **Build and support preference:** DIY versus assembly service, experience
  level, and priority among lowest price, easiest assembly, warranty/RMA, quiet
  operation, efficiency, compactness, and future expansion.

## Interview behavior

Recommended synthesis:

1. Parse the initial request into a requirements ledger with `known`,
   `ambiguous`, and `missing` values.
2. Ask one compact round containing only missing blocking questions. Treat an
   explicitly stated “no preference” as answered.
3. Ask conditional questions selected from the workload and constraints, not a
   fixed questionnaire. Offer a recommended default where the user lacks a
   preference.
4. Summarize the understood requirements and disclose any assumptions before
   price research. A build must not be proposed while country, spendable budget
   scope, primary workload, or hard physical constraints remain unknown.
5. If answers conflict, surface the trade-off rather than silently relaxing the
   budget, size, performance target, or vendor preference.

## Country-reference structure

The Agent Skills best-practices page recommends keeping `SKILL.md` to core
instructions (under 500 lines and 5,000 tokens) and moving detailed material to
`references/` or similar directories. Crucially, the skill must say **when to
load each file**; “read this file when condition X occurs” is preferable to a
generic pointer to the directory. Source:
[Agent Skills progressive-disclosure guidance](https://agentskills.io/skill-creation/best-practices#structure-large-skills-with-progressive-disclosure).

Recommended minimal layout:

```text
custom-pc-builder/
├── SKILL.md
└── references/
    └── countries/
        ├── india.md
        ├── united-kingdom.md
        └── united-states.md
```

`SKILL.md` should instruct: after the country is known, normalize it to the
country filename and read only that country file; if none exists, say local
coverage is unavailable and perform clearly labelled general web research.

Each country file should contain stable research instructions, not copied live
prices:

- country, currency, normal tax-display convention, and whether postal code is
  needed for delivery or tax estimates;
- approved retailers, manufacturer stores, distributors, and price-comparison
  sites, each with its direct URL and what it is trusted for;
- whether marketplace listings are allowed and how seller identity, warranty,
  and return terms must be checked;
- access notes such as login, location selector, client-side rendering, robots
  restrictions, or pages that must not be scraped;
- local warranty/RMA and import caveats that materially change vendor choice;
- a `last reviewed` date and maintainer notes.

## Social-review sub-agent brief

Run this only after candidate **exact part SKUs** exist; otherwise reviews of a
family name will be mixed across board partners, revisions, capacities, and
cooling designs. Give the sub-agent the user’s workload, country, candidate
SKUs, and already verified manufacturer specifications.

Ask it to investigate:

- repeated reports of thermals/hotspots, fan or pump noise, coil whine, crashes,
  driver/firmware/BIOS instability, memory-training problems, connector issues,
  and premature failures;
- fit and build experience: radiator/GPU/cable interference, RAM clearance,
  cable-management space, difficult connectors, and included accessories;
- workload-specific experience at the user’s resolution, software, codec, or
  model size, while keeping benchmark results tied to the stated test setup;
- local retailer delivery, return, warranty, and RMA experience;
- credible counter-evidence and positive reports, not only complaints.

Require a compact evidence table containing exact SKU/revision, source URL,
post/video date, claimed experience, test/build context, sponsorship or
affiliate disclosure, and whether the report is isolated or independently
corroborated. Search recent material first, but retain older reports when they
match the same unchanged revision and describe a persistent failure mode.

The sub-agent must not turn anecdotes into failure rates, infer compatibility
from one successful build, or copy claimed specifications from social content.
Material connections matter when weighting reviews: FTC guidance says reviewers
should clearly disclose brand relationships, free products, and affiliate
commissions so readers can decide how much weight to give an endorsement.
Source:
[FTC endorsement and affiliate guidance](https://www.ftc.gov/business-guidance/resources/ftcs-endorsement-guides-what-people-are-asking).

## Recommendation safeguards

### Stale stock and prices

- Fetch each exact SKU from the configured country sources during the current
  run. Record seller, stock state, item price, required membership/coupon,
  shipping, tax treatment, and observation time.
- Prefer in-stock offers that can be added to cart. Label preorder, backorder,
  marketplace, open-box, and imported items; never treat a search-result snippet
  or stale cached price as current stock.
- Recheck the selected cart immediately before presenting the total. State that
  price and stock are a timestamped snapshot and instruct the buyer to verify at
  checkout.
- Do not mix currencies or silently use a foreign MSRP when local stock is
  unavailable. Never embed live prices in country reference files.

### Affiliate and review bias

- Prefer primary manufacturer data for specifications and multiple independent
  technical/owner sources for experience.
- Record sponsorship, supplied review samples, affiliate links, retailer
  ownership, and missing disclosures. Down-weight rather than automatically
  discard disclosed commercial reviews; exclude unexplained marketing claims
  from evidence.
- Report meaningful disagreement and sample limitations. Star averages,
  upvotes, views, and repeated reposts are not independent corroboration.

### Compatibility errors

- Validate the **exact purchasable variant**, not a GPU/CPU family or reference
  design. NVIDIA explicitly notes add-in-card dimensions and specifications vary
  by manufacturer. Source:
  [NVIDIA RTX 5080 specifications](https://www.nvidia.com/en-us/geforce/graphics-cards/50-series/rtx-5080/).
- Check CPU socket/chipset/BIOS support; RAM generation/capacity and, where
  relevant, vendor support list; motherboard/case form factor; GPU length,
  height, thickness, slot and cable clearance after fans/radiators; cooler
  socket/RAM/board/case clearance; PSU wattage and every connector; drive
  interface/length and lane sharing; front-panel ports versus motherboard
  headers; add-in-slot conflicts; display connectors; and OS/software support.
- Cite the manufacturer page for every compatibility-critical dimension or
  limit. If a required measurement or BIOS support entry is unavailable, mark
  the build unverified rather than infer fit.

### Unverified claims

- Attach a direct URL to each price, specification, compatibility decision, and
  material review claim. Separate `verified specification`, `retailer snapshot`,
  `review evidence`, and `inference` in the final build.
- Never report a benchmark result without its source, exact component variant,
  workload/settings, and relevant test context. Never generalize an anecdote
  into prevalence.
- End with an explicit compatibility and budget checklist, unresolved risks,
  timestamp, and at least one alternative when the preferred exact part is out
  of stock.

## Decisions for the grilling session

The research leaves these product decisions for the user rather than silently
settling them:

1. Include Intel Arc in the GPU-vendor question, or deliberately scope the
   skill to NVIDIA and AMD?
2. Replace “Extended / Normal / Mini / Micro” with standard case classes and a
   separate motherboard-form-factor question?
3. Does the budget default to the tower only and tax/shipping included, or must
   the skill always ask what the budget covers?
4. Should the skill refuse to recommend a build without a workload and
   performance target, or provide a clearly labelled general-purpose default?
5. Which country reference ships first, and which local sites are approved for
   live offers?
6. Are marketplace, used, open-box, imported, and preorder parts excluded by
   default?
7. Must the social-review sub-agent run for every build, or only for shortlisted
   exact SKUs above a risk/value threshold?
