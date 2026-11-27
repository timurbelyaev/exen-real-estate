---
target: index.html
p3_count: 0
url: 
pr: 
title: "EXEN Real Estate"
total_score: 22
max_score: 36
na_heuristics: 7
p0_count: 0
p1_count: 4
p2_count: 1
heuristics: [{"n":1,"score":2},{"n":2,"score":3},{"n":3,"score":2},{"n":4,"score":3},{"n":5,"score":2},{"n":6,"score":3},{"n":8,"score":2},{"n":9,"score":2},{"n":10,"score":3}]
target_identity: "file:C:\\Users\\Asmodeus\\Clodoeb\\Личное\\exen\\skills-run\\exen-real-estate\\index.html"
target_fingerprint: "sha256:f1171f7534ddc876619fc7efac1b78bda50812d5be2fba91b97d94d78905813f"
target_path: "C:\\Users\\Asmodeus\\Clodoeb\\Личное\\exen\\skills-run\\exen-real-estate\\index.html"
timestamp: 2026-11-27T22-19-29Z
slug: index-html
---
# Critique: index.html (EXEN, GitHub v1 59dfaa6)

Method: dual-agent (A: design review sub-agent, B: detector sub-agent)

## Heuristics (Persuade, #7 n/a): 22/36, Acceptable
1 Visibility 2 | 2 Real world 3 | 3 Control 2 | 4 Consistency 3 | 5 Error prevention 2 | 6 Recognition 3 | 7 n/a | 8 Minimalism 2 | 9 Error recovery 2 | 10 Help 3

## Design specificity
Content is product-specific (districts, installments, quiz, calculator, process via messengers); visuals are a category-interchangeable AI-builder template. Brand chevron X and blue/green gradients appear only in the logo.
Detector: CLI 100 findings (low-contrast 39, undersized-ui-text 15, cramped-padding 14, kicker-above-heading 10, side-tab 7, gradient-text 3, dark-glow 3, hero-eyebrow-chip, pulsing-dot, icon-tile-stack, skipped-heading); URL 1440: 34, URL 390: 37, object 390: 10. Likely false positive: side-tab on the phone-code select divider.

## Priority issues
- [P1] Primary sand CTA buttons fail contrast (btn-sand 3.4-3.6:1 on hero, tour, lead, object mobile CTA).
- [P1] Hero overloaded: H1 + 4-field search + 2 CTAs + stats + district row; 5+ entry points.
- [P1] Template visual system: eyebrow above every heading (x10), gradient text in H1, radial spotlight glows (#kviz, #o-nas, #podbor), pulsing dot, nested cards, icon tiles; brand not used.
- [P1] Team section shows placeholder monograms at the main trust moment.
- [P2] Length and repetition: ~13 sections, ~10 WhatsApp CTAs, 9 900 px desktop / 12 300 px mobile.

## Persona red flags
Jordan: no clear first action, ВНЖ/рассрочка undefined. Casey (mobile): cookie bar + search + H1 above the fold, long scroll. Telegram buyer: lands on hero, not shortlist; placeholders and repeated CTAs lower trust.

## Minor
7px and 10.5px text (RU/TR badges), h1 to h3 skip on catalog, em-dash overuse on catalog/object, FAQ line ~87 chars, mobile carousel weak affordance, pill colors without legend.

## Questions
One job for the homepage: start the quiz? Process-only trust block instead of fake team? Chevron X as organizing motif?
