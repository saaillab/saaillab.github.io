# SAAIL Lab: Sustainable AI for Agriculture and Intelligent Livelihoods

Official web platform of **SAAIL Lab** at the **School of Engineering and Science, Indian Institute of Technology Madras Zanzibar, Tanzania**, founded and directed by **Innocent Nyalala** ([inyalala.github.io](https://inyalala.github.io/)).

[![Live Site](https://img.shields.io/badge/Live%20Site-saaillab.github.io-14532d)](https://saaillab.github.io/)
[![Code License: MIT](https://img.shields.io/badge/Code%20License-MIT-0f172a)](LICENSE)
[![Content License: CC BY-NC 4.0](https://img.shields.io/badge/Content%20License-CC%20BY--NC%204.0-1d4ed8)](DATA_LICENSE.md)

## Research Highlights (2025-2026)

- **15 Peer-Reviewed and Accepted Publications:** Three SCI journals (`COMPAG`, `ESWA`, `ETRI Journal`) and 12 conference and workshop papers alongside archived earlier PI publications (`2015-2024`).
- **Google Scholar Profile (`2026-12-13`):** `1,300` citations (`1,231` since 2021), `h-index 15`, `i10-index 17`.
- **Two Deep Learning Indaba Best Poster Awards:**
  - **DLI 2026 (Lagos, Nigeria):** *DGS-Bench: Measuring the Deployment Gap in African Agricultural AI Requires Balanced Metrics* ([Summary](https://saaillab.github.io/papers/dgs-bench/) | [Repository](https://github.com/saaillab/dgs-bench))
  - **DLI 2025 (Kigali, Rwanda):** *Culturally Attuned and Resource-Aware Foundation Models for East African Agriculture: A Theoretical Framework and Research Agenda (CARA-FM)*, PMLR Vol. 302 ([Summary](https://saaillab.github.io/papers/cara-fm/) | [Repository](https://github.com/saaillab/cara-fm))
- **ETRI Journal (2026, Q2 SCI):** *Explainable AI for clove quality grading: Benchmarking post hoc XAI and compositional interpretability under domain shift* ([Summary](https://saaillab.github.io/papers/clove-xai-etri2026/) | [DOI](https://doi.org/10.4218/etrij.2026-0225))
- **CVPR 2026 Workshop (V4A):** *CLOVES-4603: Benchmarking Classical Texture Features and Fine-Tuned Deep Models for Clove Quality Grading* ([Summary](https://saaillab.github.io/papers/cloves-4603/) | [Repository](https://github.com/saaillab/CLOVES-4603))
- **AI4EAC / 4th EAC STI Conference (2026):** *Deep Learning Feasibility Study for Automated Clove Quality Classification Using CNN Architectures on a Novel Zanzibar Dataset* ([Summary](https://saaillab.github.io/papers/zstc-clove-v1/) | [Repository](https://github.com/saaillab/zstc-clove-v1))
- **ICLR 2026 Trustworthy AI Workshop:** *Unifying Perspectives on Learning Biases: A Data-Centric Intervention for Holistic Fairness, Robustness, and Generalization* ([Summary](https://saaillab.github.io/papers/trustworthy-ai-iclr2026/) | [Repository](https://github.com/saaillab/trustworthy-ai-iclr2026))
- **Data Science Africa (DSA) 2026 & International Policy Workshops:** Three empirical cassava studies presented at Makerere University alongside East African AI governance studies at Oxford TAIS 2026 and AAAI 2026.

## Platform Architecture and Bilingual Support

Built with **Astro 5** (`output: "static"`) and indexed across 41 static pages:

- **Research Program Sites (`/projects/<slug>/`)** and **Academic Paper Summaries (`/papers/<slug>/`)** with Highwire Press Scholar tags, Schema.org `ScholarlyArticle` JSON-LD, and BibTeX, RIS, IEEE, and plain-text citation exporters.
- **Full English and Standard Kiswahili (`Akili Mnemba`) Edition:** Deterministic full-page DOM translation and search indexing (`public/i18n/sw-full.json` and `src/utils/i18n.ts`).
- **Client-Side WebAssembly Tools (`/tools/#live-demo`):** Dual browser ONNX inference demos with CAM saliency (`ZSTC Cloves` and `Ugandan Cassava`), interactive `DGS-Bench` mirage threshold and `CARA-FM` edge readiness calculators, and `AgriAI Bias Card` export.
- **Print Briefings and PWA Offline Support:** Print-ready Annual Impact Report (`/annual-report/`), single-page Lab Fact Sheet (`/fact-sheet/`), and offline caching (`public/sw.js`).

## Local Development and Pre-Deploy Verification

```bash
npm install
npm run dev                  # Local Astro development server
npx tsc --noEmit --skipLibCheck
npm run build                # Builds static output into ./dist/
python -u scripts/verify_site.py
```

Running `scripts/verify_site.py` validates sitemap URLs, RSS feed parity (`15` items), PWA precache paths, WCAG HTML headings and controls, clean Kiswahili terminology (`Akili Mnemba`), and zero leaked under-review manuscript data in `dist/`.

## Citation

If you reference this web platform, cite using [`CITATION.cff`](CITATION.cff):

```bibtex
@software{nyalala2026saaillab_web,
  title  = {SAAIL Lab Web Platform and Open Research Catalog},
  author = {Nyalala, Innocent},
  year   = {2026},
  url    = {https://saaillab.github.io/}
}
```

## Licensing

- **Website Source Code (`src/`, `scripts/`, configuration):** Licensed under the **MIT License** ([`LICENSE`](LICENSE)).
- **Research Documentation, Images, and Curated Dataset Manifests:** Licensed under **Creative Commons Attribution-NonCommercial 4.0 International (CC BY-NC 4.0)** ([`DATA_LICENSE.md`](DATA_LICENSE.md)).

Contact: `saail_lab@iitmz.ac.in` or `innocent@iitmz.ac.in`.
