# Template provenance

- Source repository: [adr/madr](https://github.com/adr/madr).
- Pinned tag: `4.0.0`.
- Source filename: [`template/adr-template.md`](https://github.com/adr/madr/blob/4.0.0/template/adr-template.md), the annotated full template.
- Upstream license: [`MIT OR CC0-1.0`](https://github.com/adr/madr/blob/4.0.0/LICENSE).
- Chosen license for this bundled template adaptation: **CC0-1.0**
  ([CC0 1.0 Universal declaration](https://creativecommons.org/publicdomain/zero/1.0/)).
  SPDX-License-Identifier: CC0-1.0. The adaptation is dedicated to the
  public domain under CC0 1.0 Universal.

Kata replaces upstream optional metadata with required quoted numeric `id`,
`status`, and quoted update `date`. It retains optional descriptive
`decision-makers`, replaces consulted/informed metadata with optional
structured ADR/BRR relationship lists, and adds provenance/license comments.
Decision Drivers and Consequences become required alongside the upstream
context, considered options, and outcome/rationale. The full annotations,
optional Confirmation, option pros/cons analysis, and More Information
remain available. Authors remove optional sections when unnecessary.

Metadata describes the latest governed update, not an invented historical
acceptance date. Proposed reasoning can expose gaps. Required headings do
not prove acceptance or complete reasoning. Lifecycle/schema enforcement is
kata behavior beyond upstream MADR. Upstream updates require a reviewed pack
change; runtime tools do not fetch or synchronize templates.
