# RahasiaKirim — Send money home. Keep the amount yours.

**BNB Chain Privacy Hackathon · AnomaPay track "Onchain Privacy Made Easy" ($10,000)**
Deadline: 15 Jan 2027 23:59 UTC = 16 Jan 2027 06:59 WIB · Submit on HackQuest

Millions of workers send money home every month. On a public chain the whole
village can see exactly how much arrived, from whom, and when. RahasiaKirim
sends family remittance shielded through AnomaPay on BNB Smart Chain — and,
uniquely, it guards the leak most privacy apps ignore: **the amount itself**.
A unique amount like 317.42 USDT is a fingerprint at the shield/unshield
edges. RahasiaKirim scores that risk, suggests rounding to common
denominations, or splits the remittance into common-shaped parts across days
that still sum exactly.

## What is real vs mock (honest scope)
| Layer | Status |
|---|---|
| Keyring + 184-char Pay Address (`createUserKeyring`, `getPayAddressFromKeyring`, `isValidPayAddress`) | ✅ Real, official `@anomaorg/anoma-app-sdk@2.0.1`, local only |
| Amount-fingerprint guard + split schedule | ✅ Real, tested |
| Per-field SHA-256 commitments, selective-disclosure receipts | ✅ Real local documents (not ZK proofs) |
| Duplicate-remittance blocking | ✅ Real, tested |
| Shielded settlement mint → transfer → burn | **Mock handoff, labelled** — needs Heliax-issued backend/indexer credentials; no funds move, no fake tx hash |

## Run it
```bash
npm install
npm test        # 7/7
npm run cli     # real SDK Pay Address + fingerprint + proof demo
npm run demo    # http://localhost:8791  (static demo in public/)
```

## Production path
Connect wallet (wagmi) → mint via Permit2/forwarder → shielded transfer to the
family Pay Address → burn to withdraw, per Anoma transfers docs, once backend
access is granted. The fingerprint guard runs before mint, where the leak is.

Built with LLM assistance, which the AnomaPay track explicitly welcomes.
