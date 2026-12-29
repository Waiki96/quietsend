import { test } from 'node:test';
import assert from 'node:assert';
import { fingerprintScore, splitSchedule, createRemittance, publicView, disclose, verifyDisclosure, RemittanceBook } from '../src/core.mjs';

test('unique amount scores HIGH fingerprint risk', () => {
  assert.equal(fingerprintScore(317.42).level, 'HIGH');
});
test('common denomination scores LOW', () => {
  assert.equal(fingerprintScore(250).level, 'LOW');
});
test('split schedule sums exactly', () => {
  const parts = splitSchedule(317.42, 3);
  const sum = parts.reduce((a, p) => a + Math.round(Number(p.amount) * 100), 0);
  assert.equal(sum, 31742);
});
test('public view hides amount and identities', () => {
  const r = createRemittance({ senderAlias: 'Budi-TKI', recipientPayAddress: 'x'.repeat(184), amount: 250 });
  const v = publicView(r);
  assert.equal(v.amount, 'shielded'); assert.ok(!JSON.stringify(v).includes('Budi'));
});
test('selective disclosure verifies, tampering fails', () => {
  const r = createRemittance({ senderAlias: 'Budi', recipientPayAddress: 'y'.repeat(184), amount: 250, note: 'for mother' });
  const d = disclose(r, ['amount', 'asset']);
  assert.ok(verifyDisclosure(d));
  d.revealed.amount.value = '999.00';
  assert.ok(!verifyDisclosure(d));
  assert.ok(!JSON.stringify(disclose(r, ['amount'])).includes('mother'));
});
test('duplicate remittance blocked', () => {
  const book = new RemittanceBook();
  const mk = () => createRemittance({ senderAlias: 'B', recipientPayAddress: 'z'.repeat(184), amount: 100 });
  book.add(mk()); assert.throws(() => book.add(mk()), /duplicate/);
});
test('invalid amount rejected', () => { assert.throws(() => fingerprintScore(0)); assert.throws(() => fingerprintScore(-5)); });
