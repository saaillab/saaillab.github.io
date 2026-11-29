import type { APIRoute } from 'astro';
import { PUBLICATIONS } from '../data/publications';
import { PROJECTS } from '../data/projects';

export interface SearchEntry {
	title: string;
	subtitle: string;
	category: string;
	url: string;
	keywords: string;
}

function buildSwKeywords(text: string, isPaper: boolean): string {
	const low = text.toLowerCase();
	const tags: string[] = [isPaper ? 'chapisho makala utafiti akili mnemba' : 'mradi ruzuku akili mnemba'];
	if (low.includes('clove') || low.includes('zstc')) tags.push('karafuu ubora daraja zanzibar saateni');
	if (low.includes('cassava') || low.includes('cropguard') || low.includes('leaf') || low.includes('maize')) tags.push('muhogo mahindi magonjwa majani mazao kilimo');
	if (low.includes('cashew')) tags.push('korosho mikorosho kilimo tanzania');
	if (low.includes('seaweed') || low.includes('blue economy')) tags.push('mwani uchumi wa buluu pwani bahari');
	if (low.includes('placenta') || low.includes('polyp') || low.includes('preterm') || low.includes('maternal')) tags.push('afya kliniki kondo la nyuma uzazi pemba');
	if (low.includes('swahili') || low.includes('kiunguja') || low.includes('dira') || low.includes('cara-fm')) tags.push('kiswahili kiunguja dira lugha asili tafsiri');
	if (low.includes('policy') || low.includes('sovereign') || low.includes('fairness') || low.includes('dgs') || low.includes('bias') || low.includes('trustworthy')) {
		tags.push('sera usalama haki ukaguzi upendeleo mamlaka ya kidijitali ufafanuzi');
	}
	return tags.join(' ');
}

export const GET: APIRoute = () => {
	const searchEntries: SearchEntry[] = [
		...PUBLICATIONS.map((p) => {
			const baseText = `${p.title} ${p.venue} ${p.keywords.join(' ')} ${p.topics.join(' ')} ${p.tldr}`;
			return {
				title: p.shortTitle || p.title,
				subtitle: `${p.year} · ${p.venueShort}`,
				category: 'Paper',
				url: `/papers/${p.slug}/`,
				keywords: `${baseText} ${p.authors.map((a) => a.name).join(' ')} ${buildSwKeywords(baseText, true)}`
			};
		}),
		...PROJECTS.map((pr) => {
			const baseText = `${pr.title} ${pr.shortTitle} ${pr.pillar} ${pr.summary}`;
			return {
				title: pr.title,
				subtitle: `${pr.pillar} · ${pr.badge}`,
				category: 'Project',
				url: `/projects/${pr.slug}/`,
				keywords: `${pr.shortTitle} ${pr.pillar} ${pr.lead} ${pr.team.join(' ')} ${pr.summary} ${buildSwKeywords(baseText, false)}`
			};
		}),
		{
			title: 'CLOVES-4603 Dataset',
			subtitle: '4,603 ZSTC clove images · CC BY-NC 4.0',
			category: 'Dataset',
			url: '/datasets/#agriculture',
			keywords: 'cloves 4603 dataset benchmark zstc grade karafuu ubora seti ya data'
		},
		{
			title: 'ZSTC-Clove-V1 Dataset',
			subtitle: '5,298 expert-annotated clove buds · CC BY-NC 4.0',
			category: 'Dataset',
			url: '/datasets/#agriculture',
			keywords: 'zstc clove v1 saateni dataset mpeta kappa karafuu pemba unguja'
		},
		{
			title: 'CropGuard Deduplicated Multi-Crop Benchmark',
			subtitle: '35,420 unique images · 8 crops · 38 classes',
			category: 'Dataset',
			url: '/datasets/#agriculture',
			keywords: 'cropguard cassava leaf disease deduplicated phash benchmark muhogo magonjwa majani mazao'
		},
		{
			title: 'DGS-Bench Field Deployment Protocol',
			subtitle: '19,397 field cassava images · Tomato & Rice',
			category: 'Dataset',
			url: '/datasets/#agriculture',
			keywords: 'dgs bench deployment gap score balanced macro f1 cassava muhogo nyanya mpunga shambani'
		},
		{
			title: 'Interactive DGS-Bench & CARA-FM Calculators',
			subtitle: 'Compute closed-form p* mirage threshold & CARA-FM CEI/DFS',
			category: 'Tool',
			url: '/tools/#calculators',
			keywords: 'calculator interactive mirage threshold p* cara-fm cei dfs edge readiness vikokotoo vifaa'
		},
		{
			title: 'Dual ONNX Live Demo: Cloves, Cassava & CropGuardNet',
			subtitle: 'Client-side MobileNetV3-Small WebAssembly inference, CropGuardNet (481.6K · 5.00 ms ONNX), camera snap & CAM',
			category: 'Tool',
			url: '/tools/#live-demo',
			keywords: 'onnx wasm demo clove grading cassava disease cropguardnet 481.6k cam saliency heatmap camera browser offline akili mnemba karafuu muhogo jaribio'
		},
		{
			title: 'AgriAI Bias Card & Dataset Audit Generator',
			subtitle: 'Interactive 5-dimension DSA 2026 dataset representativeness & leakage scorer',
			category: 'Tool',
			url: '/tools/#bias-card',
			keywords: 'agriai bias card dataset audit leakage representativeness markdown json ukaguzi upendeleo data'
		},
		{
			title: 'Collaboration Network Map & Consortia',
			subtitle: 'IIT Madras, ZSTC, CPHK Pemba, Penn State, Columbia, Deakin, Oxford, NAU',
			category: 'Page',
			url: '/collaborations/#network-map',
			keywords: 'collaborations map network partners zstc deakin penn state pemba oxford cambridge ushirikiano ramani washirika'
		},
		{
			title: 'Conference Presentations & Invited Talks',
			subtitle: 'DLI 2026, DSA 2026, CVPR 2026 V4A, Oxford TAIS & ICLR 2026 workshops',
			category: 'Page',
			url: '/resources/#speaking',
			keywords: 'speaking talks presentations conferences dli dsa cvpr oxford iclr mihadhara mikutano mawasilisho'
		},
		{
			title: 'Annual Impact Report (2025-2026)',
			subtitle: 'Print-ready synthesis of 20 papers, grants, MTech alumni & open tools',
			category: 'Page',
			url: '/annual-report/',
			keywords: 'annual impact report pdf print summary publications alumni datasets ripoti ya mwaka athari machapisho ruzuku'
		},
		{
			title: 'Dataset Explorer & Sample Browser',
			subtitle: 'Interactive split bars and sample imagery for ZSTC, CLOVES, Cassava & CropGuard',
			category: 'Dataset',
			url: '/datasets/#explorer',
			keywords: 'dataset explorer sample browser zstc cloves cassava cropguard phash splits kichunguzi seti za data karafuu muhogo'
		},
		{
			title: 'Zanzibar Swahili Corpus & Dira Provenance Protocol',
			subtitle: 'Kiunguja translationese audit, source-grouped splits & spoken QA',
			category: 'Project',
			url: '/projects/swahili-dira/#swahili-protocol',
			keywords: 'swahili kiunguja dira translationese corpus spoken qa zanzibar kiswahili hazina sauti asili mradi akili mnemba'
		},
		{
			title: 'Official Media & Press Kit',
			subtitle: 'Approved lab/PI bios, bilingual EN/SW share cards, and high-res SAAIL Lab logos',
			category: 'Page',
			url: '/resources/#media-kit',
			keywords: 'media kit press logos crest portrait approved bio share card download habari nembo wasifu picha'
		},
		{
			title: 'SAAIL Lab 1-Page Print Fact Sheet',
			subtitle: 'A4/Letter institutional summary: 4 pillars, ZSTC/CropGuard datasets & verified KPIs',
			category: 'Page',
			url: '/fact-sheet/',
			keywords: 'fact sheet pdf print one page summary pillars grants partners zanzibar akili mnemba muhtasari maabara chapisha'
		},
		{
			title: 'Prospective Student Eligibility & Track Matcher',
			subtitle: 'Match MTech, BS, or Visiting Researcher track and generate a tailored draft email',
			category: 'Page',
			url: '/hiring/#track-matcher',
			keywords: 'track matcher quiz mtech bs visiting researcher draft application apply fomu ya kujiunga masomo ushauri'
		},
		{
			title: 'News, Awards & Lab Milestones',
			subtitle: 'DLI Best Posters, DSA 2026, CVPR 2026, AI4EAC grant & alumni milestones',
			category: 'Page',
			url: '/news/',
			keywords: 'news awards grants talks milestones dli dsa cvpr iclr oxford graduation habari tuzo ruzuku matukio'
		},
		{
			title: 'Mobile Applications & Open-Source Toolkits',
			subtitle: 'Ubora-AI, Maize App, CropGuardNet, DGS-Bench, CARA-FM',
			category: 'Tool',
			url: '/tools/',
			keywords: 'mobile app flutter tflite onnx pytorch python pip install programu za simu vifaa mahindi korosho mwani'
		},
		{
			title: 'Research Group, PhD/MTech/BS Team & Alumni',
			subtitle: 'Innocent Nyalala and 15+ SAAIL Lab researchers',
			category: 'Page',
			url: '/people/',
			keywords: 'people team faculty pi phd mtech bs alumni zanzibar watafiti timu wahitimu maabara'
		},
		{
			title: 'Join SAAIL Lab (MTech, BS & Visiting Researchers)',
			subtitle: 'Open positions & structured application checklist',
			category: 'Page',
			url: '/hiring/',
			keywords: 'hiring jobs thesis fellowship mtech bs phd visiting apply jiunge nafasi fursa masomo'
		},
		{
			title: 'Global Collaborations & Partners',
			subtitle: 'IIT Madras, Deakin, Penn State, ZSTC, CPHK Pemba',
			category: 'Page',
			url: '/collaborations/',
			keywords: 'collaborations partners zstc deakin penn state pemba ushirikiano kimataifa washirika'
		},
		{
			title: 'Conference Gallery & Posters',
			subtitle: 'DSA 2026, CVPR 2026, ICLR 2026, Oxford TAIS, AfriCHI 2025',
			category: 'Page',
			url: '/gallery/',
			keywords: 'gallery posters conferences photos awards picha mabango mikutano'
		},
		{
			title: 'Contact SAAIL Lab (IIT Madras Zanzibar)',
			subtitle: 'saail_lab@iitmz.ac.in · Room 105, Bweleo',
			category: 'Page',
			url: '/contact/',
			keywords: 'contact email office address zanzibar bweleo mawasiliano barua pepe anwani maabara'
		}
	];

	return new Response(JSON.stringify(searchEntries), {
		headers: {
			'Content-Type': 'application/json; charset=utf-8'
		}
	});
};
