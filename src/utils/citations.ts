import type { Publication } from '../data/publications';

function formatRisAuthor(fullName: string): string {
	const cleaned = fullName.trim().replace(/\s+/g, ' ');
	const parts = cleaned.split(' ');
	if (parts.length <= 1) return cleaned;
	const last = parts[parts.length - 1];
	const first = parts.slice(0, -1).join(' ');
	return `${last}, ${first}`;
}

export function publicationToRis(pub: Publication): string {
	const cleanDoi = pub.doi ? pub.doi.replace(/^https?:\/\/(dx\.)?doi\.org\//i, '').trim() : '';
	const isPreprint = pub.category === 'preprint' || /under peer review|under review/i.test(pub.status);
	let ty = 'GEN';
	if (!isPreprint) {
		if (pub.category === 'journal') ty = 'JOUR';
		else if (pub.category === 'conference' || pub.category === 'workshop') ty = 'CONF';
	} else {
		ty = 'UNPB';
	}

	const lines: string[] = [
		`TY  - ${ty}`,
		`TI  - ${pub.title}`,
		...pub.authors.map((a) => `AU  - ${formatRisAuthor(a.name)}`),
		`PY  - ${pub.year}`
	];

	if (pub.venue) {
		lines.push(ty === 'JOUR' ? `JO  - ${pub.venue}` : `T2  - ${pub.venue}`);
	}
	if (cleanDoi) {
		lines.push(`DO  - ${cleanDoi}`);
	}
	lines.push(`UR  - https://saaillab.github.io/papers/${pub.slug}/`);
	for (const kw of pub.keywords || []) {
		lines.push(`KW  - ${kw}`);
	}
	if (pub.abstract) {
		lines.push(`AB  - ${pub.abstract}`);
	}
	lines.push('ER  - ');
	return lines.join('\r\n');
}

function formatInitialsName(fullName: string): string {
	const cleaned = fullName.trim().replace(/\s+/g, ' ');
	const parts = cleaned.split(' ');
	if (parts.length <= 1) return cleaned;
	const last = parts[parts.length - 1];
	const initials = parts
		.slice(0, -1)
		.map((p) => (p ? `${p[0].toUpperCase()}.` : ''))
		.filter(Boolean)
		.join(' ');
	return `${initials} ${last}`;
}

export function publicationToIeee(pub: Publication): string {
	const authorList = pub.authors.map((a) => formatInitialsName(a.name));
	let authorsStr = '';
	if (authorList.length === 1) authorsStr = authorList[0];
	else if (authorList.length === 2) authorsStr = `${authorList[0]} and ${authorList[1]}`;
	else authorsStr = `${authorList.slice(0, -1).join(', ')}, and ${authorList[authorList.length - 1]}`;

	const isPreprint = pub.category === 'preprint' || /under peer review|under review/i.test(pub.status);
	const cleanDoi = pub.doi ? pub.doi.replace(/^https?:\/\/(dx\.)?doi\.org\//i, '').trim() : '';
	const venueStr = isPreprint ? `Manuscript Under Peer Review (${pub.venueShort})` : pub.venue;
	const doiPart = !isPreprint && cleanDoi ? ` doi: ${cleanDoi}.` : '';
	return `${authorsStr}, "${pub.title}," ${venueStr}, ${pub.year}.${doiPart}`;
}

export function publicationToPlainText(pub: Publication): string {
	const authorsStr = pub.authors.map((a) => a.name).join(', ');
	const isPreprint = pub.category === 'preprint' || /under peer review|under review/i.test(pub.status);
	const cleanDoi = pub.doi ? pub.doi.replace(/^https?:\/\/(dx\.)?doi\.org\//i, '').trim() : '';
	const linkPart = !isPreprint && cleanDoi ? ` https://doi.org/${cleanDoi}` : ` https://saaillab.github.io/papers/${pub.slug}/`;
	const venuePart = isPreprint ? 'Manuscript Under Peer Review.' : `${pub.venue}.`;
	return `${authorsStr} (${pub.year}). ${pub.title}. ${venuePart}${linkPart}`;
}
