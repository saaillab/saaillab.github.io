import fs from 'node:fs';
import path from 'node:path';

export interface ImageDims {
	width?: number;
	height?: number;
}

const cache = new Map<string, ImageDims>();

function readPng(buf: Buffer): ImageDims {
	if (buf.length < 24 || buf.toString('ascii', 1, 4) !== 'PNG') return {};
	return { width: buf.readUInt32BE(16), height: buf.readUInt32BE(20) };
}

function readJpeg(buf: Buffer): ImageDims {
	if (buf.length < 4 || buf[0] !== 0xff || buf[1] !== 0xd8) return {};
	let offset = 2;
	while (offset + 9 < buf.length) {
		if (buf[offset] !== 0xff) {
			offset += 1;
			continue;
		}
		const marker = buf[offset + 1];
		if (marker === 0xd8 || marker === 0x01 || (marker >= 0xd0 && marker <= 0xd7)) {
			offset += 2;
			continue;
		}
		const length = buf.readUInt16BE(offset + 2);
		const isSof = marker >= 0xc0 && marker <= 0xcf && marker !== 0xc4 && marker !== 0xc8 && marker !== 0xcc;
		if (isSof) {
			return { height: buf.readUInt16BE(offset + 5), width: buf.readUInt16BE(offset + 7) };
		}
		offset += 2 + length;
	}
	return {};
}

function readWebp(buf: Buffer): ImageDims {
	if (buf.length < 30 || buf.toString('ascii', 0, 4) !== 'RIFF' || buf.toString('ascii', 8, 12) !== 'WEBP') return {};
	const chunk = buf.toString('ascii', 12, 16);
	if (chunk === 'VP8X') {
		return { width: 1 + buf.readUIntLE(24, 3), height: 1 + buf.readUIntLE(27, 3) };
	}
	if (chunk === 'VP8 ') {
		return { width: buf.readUInt16LE(26) & 0x3fff, height: buf.readUInt16LE(28) & 0x3fff };
	}
	if (chunk === 'VP8L') {
		const bits = buf.readUInt32LE(21);
		return { width: (bits & 0x3fff) + 1, height: ((bits >> 14) & 0x3fff) + 1 };
	}
	return {};
}

function readSvg(text: string): ImageDims {
	const viewBox = text.match(/viewBox\s*=\s*["']\s*[-\d.]+[\s,]+[-\d.]+[\s,]+([\d.]+)[\s,]+([\d.]+)\s*["']/i);
	if (viewBox) {
		return { width: Math.round(parseFloat(viewBox[1])), height: Math.round(parseFloat(viewBox[2])) };
	}
	return {};
}

/**
 * Reads intrinsic pixel dimensions of a local image under /public at build time.
 * Returns an empty object for external URLs or unreadable files so callers can spread it into <img>.
 */
export function imageDims(src?: string | null): ImageDims {
	if (!src || /^(?:[a-z]+:)?\/\//i.test(src) || src.startsWith('data:')) return {};
	const clean = src.split('?')[0].split('#')[0];
	const cached = cache.get(clean);
	if (cached) return cached;

	let dims: ImageDims = {};
	try {
		const file = path.resolve(process.cwd(), 'public', clean.replace(/^\/+/, ''));
		const ext = path.extname(file).toLowerCase();
		const data = fs.readFileSync(file);
		if (ext === '.png') dims = readPng(data);
		else if (ext === '.jpg' || ext === '.jpeg') dims = readJpeg(data);
		else if (ext === '.webp') dims = readWebp(data);
		else if (ext === '.svg') dims = readSvg(data.toString('utf8'));
	} catch {
		dims = {};
	}
	cache.set(clean, dims);
	return dims;
}
