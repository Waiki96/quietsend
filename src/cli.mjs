#!/usr/bin/env node
// Real Anoma SDK proof: generate a keyring + 184-char Pay Address locally.
import { createUserKeyring, getPayAddressFromKeyring, isValidPayAddress } from '@anomaorg/anoma-app-sdk';
import { createRemittance, publicView, disclose, verifyDisclosure } from './core.mjs';

const family = createUserKeyring();
const payAddress = getPayAddressFromKeyring(family);
console.log('Family Pay Address (real @anomaorg/anoma-app-sdk v2.0.1):');
console.log(payAddress);
console.log('length:', payAddress.length, '| isValidPayAddress:', isValidPayAddress(payAddress));
const r = createRemittance({ senderAlias: 'worker-abroad', recipientPayAddress: payAddress, amount: 317.42, note: 'monthly family support' });
console.log('\nFingerprint guard:', r.fingerprint.level, r.fingerprint.score, '-', r.fingerprint.suggestion);
console.log('Public view:', publicView(r));
const proof = disclose(r, ['amount', 'asset']);
console.log('Selective-disclosure proof verifies:', verifyDisclosure(proof));
console.log(r.settlement);
