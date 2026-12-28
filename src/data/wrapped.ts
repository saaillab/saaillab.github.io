// Add each new annual edition (for example 2027, 2028) at the top of WRAPPED_YEARS
// and place its slide PNGs under public/images/wrapped/<year>/ and PDF under public/downloads/.

export const WRAPPED_2026_START_EAT = '2026-12-31';
export const WRAPPED_2026_END_EAT = '2027-01-14';

export function getEatDateISO(now: Date = new Date()): string {
  const eat = new Date(now.getTime() + 3 * 3600 * 1000);
  return eat.toISOString().slice(0, 10);
}

export function getWrapped2026State(now: Date = new Date()): 'before' | 'live' | 'expired' {
  const today = getEatDateISO(now);
  if (today < WRAPPED_2026_START_EAT) return 'before';
  if (today > WRAPPED_2026_END_EAT) return 'expired';
  return 'live';
}

export function isWrapped2026Live(now: Date = new Date()): boolean {
  return getWrapped2026State(now) === 'live';
}

export interface WrappedSlide {
  number: number;
  title: string;
  image: string;
  alt: string;
  caption: string;
}

export interface WrappedKpi {
  value: string;
  label: string;
  detail: string;
}

export interface WrappedGrant {
  funder: string;
  amount: string;
  title: string;
  summary: string;
  href?: string;
}

export interface WrappedYear {
  year: number;
  title: string;
  subtitle: string;
  publishedDate: string;
  pdfUrl: string;
  coverImage: string;
  previewGridImage: string;
  summary: string;
  kpis: WrappedKpi[];
  grants: WrappedGrant[];
  slides: WrappedSlide[];
}

export const WRAPPED_YEARS: WrappedYear[] = [
  {
    year: 2026,
    title: 'SAAIL Lab 2026 Wrapped',
    subtitle: 'Annual Year in Review · IIT Madras Zanzibar',
    publishedDate: 'December 2026',
    pdfUrl: '/downloads/SAAIL_LAB_2026_Wrapped.pdf',
    coverImage: '/images/wrapped/2026/slide-01.png',
    previewGridImage: '/images/wrapped/2026/preview-grid.png',
    summary:
      '11 peer-reviewed papers, 4 competitive research grants, 15 researchers and alumni, and over 39,000 real-world images curated and audited from Zanzibar.',
    kpis: [
      { value: '11', label: 'Peer-Reviewed Papers', detail: 'Up 175% from 4 in 2025' },
      { value: '4', label: 'Competitive Grants', detail: 'Safety, blue economy, crops, culture' },
      { value: '15', label: 'Researchers & Alumni', detail: '5 PhD · 3 MTech · 3 BS · 4 Alumni' },
      { value: '39K+', label: 'Audited Field Images', detail: 'Cloves, cassava, clinical cohorts' },
      { value: '7', label: 'International Conferences', detail: 'Lagos, Kampala, Kigali, Denver, Rio, Oxford, Singapore' },
      { value: '4', label: 'Offline & Browser Tools', detail: 'Flutter INT8, Android, WebAssembly ONNX' },
      { value: '2x', label: 'DLI Best Poster Awards', detail: 'Kigali 2025 and Lagos 2026' },
      { value: '9', label: 'Global Partner Consortia', detail: '6 countries plus CultureSEEDS' }
    ],
    grants: [
      {
        funder: 'Google.org CultureSEEDS',
        amount: '$1M Global Cohort',
        title: 'East Africa Culturally Grounded AI Safety',
        summary:
          'Selected as 1 of 10 research institutions worldwide leading AI safety evaluations across Kiswahili, Amharic, agriculture, and regional safety.',
        href: '/projects/cultureseeds/'
      },
      {
        funder: 'WSAI ERP · IIT Madras',
        amount: 'Rs. 15 Lakhs',
        title: 'FedSeaweed Blue Economy Sensing',
        summary:
          'Privacy-preserving federated few-shot learning for early-stage Ice-Ice disease detection in distributed Zanzibar seaweed farms.',
        href: '/projects/seaweed-blue-economy/'
      },
      {
        funder: 'IC&SR ERP · IIT Madras',
        amount: 'Rs. 9.35 Lakhs',
        title: 'CashewAI Orchard Monitoring',
        summary:
          'Phenology-aware dual-stream deep learning for disease detection, pest scouting, and yield forecasting in smallholder Tanzanian cashew orchards.',
        href: '/projects/cashew-ai/'
      },
      {
        funder: 'CISoC · IIT Madras',
        amount: '1 of 3 Faculty Awards',
        title: 'Storytelling & Machine Learning',
        summary:
          'Research on cultural dissemination, preservation, and machine learning in the East African context.',
        href: '/projects/swahili-dira/'
      }
    ],
    slides: [
      {
        number: 1,
        title: 'Cover · SAAIL Lab 2026 Wrapped',
        image: '/images/wrapped/2026/slide-01.png',
        alt: 'SAAIL Lab 2026 Wrapped cover slide with SAAIL Lab and IIT Madras Zanzibar branding',
        caption: '365 days of field-tested AI built from Zanzibar for the world.'
      },
      {
        number: 2,
        title: '11 Peer-Reviewed Papers in 2026',
        image: '/images/wrapped/2026/slide-02.png',
        alt: 'Slide summarizing 11 peer-reviewed papers published in 2026, up 175 percent from 2025',
        caption: 'Published across ETRI Journal, PMLR Vol. 302, CVPR, ICLR, AAAI, Oxford TAIS, DLI, and DSA.'
      },
      {
        number: 3,
        title: '7 International Conferences',
        image: '/images/wrapped/2026/slide-03.png',
        alt: 'Slide highlighting seven international conferences attended across Africa, Europe, Asia, and the Americas',
        caption: 'Presentations across Lagos, Kampala, Kigali, Denver, Rio, Oxford, and Singapore.'
      },
      {
        number: 4,
        title: 'Back-to-Back DLI Best Poster Awards',
        image: '/images/wrapped/2026/slide-04.png',
        alt: 'Slide showing two consecutive Deep Learning Indaba Best Poster awards and AI4EAC travel grant',
        caption: 'DGS-Bench won Best Poster at DLI 2026 Lagos following CARA-FM in Kigali, alongside the AI4EAC Kigali travel grant.'
      },
      {
        number: 5,
        title: '4 Competitive Research Grants',
        image: '/images/wrapped/2026/slide-05.png',
        alt: 'Slide listing four competitive grants awarded in 2026: CultureSEEDS, WSAI FedSeaweed, IC&SR CashewAI, and CISoC',
        caption: 'Competitive funding spanning AI safety, federated seaweed monitoring, orchard vision, and cultural storytelling.'
      },
      {
        number: 6,
        title: '15 Researchers & Alumni',
        image: '/images/wrapped/2026/slide-06.png',
        alt: 'Slide detailing 5 co-guided PhD candidates, 3 MTech researchers, 3 BS fellows, and 4 MTech alumni',
        caption: '11 active researchers plus 4 inaugural MTech graduates across IIT Madras Zanzibar and IIT Madras Chennai.'
      },
      {
        number: 7,
        title: '39K+ Real-World Images Curated & Audited',
        image: '/images/wrapped/2026/slide-07.png',
        alt: 'Slide breaking down CLOVES-4603, ZSTC-Clove-V1, DGS-Bench Field Suite, and PlacentaVision cohorts',
        caption: 'Open datasets and audited field benchmarks plus the Zanzibar Swahili Corpus and 6 GitHub repositories.'
      },
      {
        number: 8,
        title: '4 Offline & Browser AI Tools Shipped',
        image: '/images/wrapped/2026/slide-08.png',
        alt: 'Slide summarizing Ubora-AI, Maize Foliar Inspector, and dual browser WebAssembly ONNX demos',
        caption: 'Engineered for 1 to 4 GB smartphones and zero-cloud field reliability.'
      },
      {
        number: 9,
        title: '9 Global Partner Consortia',
        image: '/images/wrapped/2026/slide-09.png',
        alt: 'Slide mapping SAAIL Lab nine partner consortia across six countries plus Google.org CultureSEEDS',
        caption: 'Deeply rooted in Zanzibar and collaborating across East Africa, India, Europe, North America, Asia, and Oceania.'
      },
      {
        number: 10,
        title: "That's a Wrap on 2026",
        image: '/images/wrapped/2026/slide-10.png',
        alt: 'Closing slide summarizing 2026 milestones and looking ahead to 2027',
        caption: 'Four competitive grants, eleven peer-reviewed papers, fifteen researchers and alumni, and onward to 2027.'
      }
    ]
  }
];
