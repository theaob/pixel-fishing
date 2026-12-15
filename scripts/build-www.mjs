// Copies the prototype into www/ for Capacitor, swapping the three.js CDN import
// for a local copy so the Android app works offline.
import { mkdirSync, readFileSync, writeFileSync, copyFileSync, cpSync } from 'node:fs';

const CDN = 'https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js';
mkdirSync('www', { recursive: true });
const html = readFileSync('prototype/index.html', 'utf8');
if (!html.includes(CDN)) throw new Error('three.js import not found in prototype/index.html');
writeFileSync('www/index.html', html.replace(CDN, './three.module.js'));
copyFileSync('node_modules/three/build/three.module.js', 'www/three.module.js');
cpSync('prototype/assets', 'www/assets', { recursive: true });
console.log('www/ built');
