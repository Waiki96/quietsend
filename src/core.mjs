// RahasiaKirim core — private family remittance on AnomaPay (BNB Chain)
// Real today: amount-fingerprint guard, split schedule, SHA-256 commitments,
// selective-disclosure receipts, duplicate blocking. Settlement is a labelled
// mock handoff: shielded mint/transfer/burn needs Heliax backend credentials.
import { createHash, randomBytes } from 'node:crypto';

export const toCents = (amt) => {
  const n = Number(amt);
  if (!Number.isFinite(n) || n <= 0) throw new Error('amount must be positive');
  return Math.round(n * 100);
};
export const fromCents = (c) => (c / 100).toFixed(2);

// --- Amount-fingerprint guard ---------------------------------------------
// A unique amount (e.g. 317.42) is a fingerprint: anyone watching the public
// shield/unshield edges can link sender and receiver by that exact number,
// even inside a shielded pool. Score it and suggest safer shapes.
const COMMON = [10, 20, 25, 50, 100, 150, 200, 250, 300, 400, 500, 750, 1000];
export function fingerprintScore(amount) {
  const cents = toCents(amount);
  const whole = cents / 100;
  let score = 0; const reasons = [];
  if (cents % 100 !== 0) { score += 45; reasons.push('Non-round cents make this amount unique and linkable at the pool edges.'); }
  if (COMMON.includes(whole)) { score -= 30; reasons.push('Common denomination: blends into many other transfers.'); }
  else if (whole % 50 === 0) { score -= 15; reasons.push('Round fifty: reasonably common shape.'); }
  else if (whole % 10 !== 0) { score += 25; reasons.push('Odd whole number: few transfers share this exact value.'); }
  if (String(Math.floor(whole)).length >= 4 && whole % 100 !== 0) { score += 15; reasons.push('Large specific amount stands out in a small pool.'); }
  score = Math.max(0, Math.min(100, score));
  const level = score >= 60 ? 'HIGH' : score >= 30 ? 'MEDIUM' : 'LOW';
  const nearestCommon = COMMON.reduce((a, b) => Math.abs(b - whole) < Math.abs(a - whole) ? b : a);
  return { score, level, reasons, suggestion: level === 'LOW' ? 'Shape looks safe.' :
    `Round toward ${nearestCommon} USDT, or split into common-shaped parts on different days.` };
}

// Split into common-shaped parts that still sum exactly (BigInt-safe cents).
export function splitSchedule(amount, parts = 3) {
  const total = toCents(amount);
  if (parts < 2 || parts > 12) throw new Error('parts 2..12');
  const base = Math.floor(total / parts / 500) * 500; // round $5 shapes
  const out = Array(parts).fill(base);
  let rest = total - base * parts;
  for (let i = 0; rest > 0; i = (i + 1) % parts) { const add = Math.min(rest, 500); out[i] += add; rest -= add; }
  return out.map((c, i) => ({ dayOffset: i * 2, amount: fromCents(c) }));
}

// --- Commitments + selective disclosure ------------------------------------
const sha = (s) => createHash('sha256').update(s).digest('hex');
export function commitField(value, salt = randomBytes(16).toString('hex')) {
  return { commitment: sha(`${salt}:${value}`), salt };
}
export function verifyField(value, salt, commitment) { return sha(`${salt}:${value}`) === commitment; }

export function createRemittance({ senderAlias, recipientPayAddress, amount, asset = 'USDT', note = '' }) {
  if (!recipientPayAddress || recipientPayAddress.length < 20) throw new Error('recipient Pay Address required');
  const cents = toCents(amount);
  const fields = { sender: senderAlias || 'anonymous', recipient: recipientPayAddress,
    amount: fromCents(cents), asset, note };
  const committed = {}; const salts = {};
  for (const [k, v] of Object.entries(fields)) { const c = commitField(v); committed[k] = c.commitment; salts[k] = c.salt; }
  const root = sha(Object.values(committed).sort().join(':'));
  return { id: 'rk_' + root.slice(0, 12), root, committed, salts, fields,
    fingerprint: fingerprintScore(amount), createdAt: new Date().toISOString(),
    settlement: 'MOCK_HANDOFF — shielded transfer via AnomaPay mint→transfer→burn once Heliax backend access is granted; no funds move in this demo.' };
}
// Public view: only what the chain/neighbours may see. No names, no amount.
export function publicView(r) {
  return { id: r.id, root: r.root, asset: r.fields.asset, chain: 'BNB Smart Chain (56)',
    status: 'committed', amount: 'shielded', sender: 'shielded', recipient: 'shielded' };
}
// Disclose only chosen fields (e.g. prove to family/tax office you sent X,
// without revealing recipient address or note).
export function disclose(r, keys) {
  const out = { id: r.id, root: r.root, revealed: {} };
  for (const k of keys) out.revealed[k] = { value: r.fields[k], salt: r.salts[k], commitment: r.committed[k] };
  return out;
}
export function verifyDisclosure(d) {
  return Object.values(d.revealed).every(({ value, salt, commitment }) => verifyField(value, salt, commitment));
}
// Duplicate guard: same recipient+amount+day is almost always a double-tap.
export function duplicateKey(r, day = r.createdAt.slice(0, 10)) {
  return sha(`${r.fields.recipient}:${r.fields.amount}:${r.fields.asset}:${day}`);
}
export class RemittanceBook {
  constructor() { this.items = []; this.seen = new Set(); }
  add(r) { const k = duplicateKey(r); if (this.seen.has(k)) throw new Error('duplicate remittance blocked'); this.seen.add(k); this.items.push(r); return r; }
  aggregate() { // what a family dashboard may show publicly
    return { count: this.items.length, asset: 'USDT', totalBucket: this.items.length ? 'shielded' : '0' };
  }
}
