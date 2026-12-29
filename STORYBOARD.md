# QuietSend pitch storyboard — 60 seconds, one story

Character thread: **Ana**, working abroad, must send exactly **317.42 USDT**
home to her mother for school fees. Every scene is cause → effect. No
decorative scenes. The phone on the right always shows the same QuietSend
flow Ana is using; the left panel shows only what the narration is explaining.

Layout system (all scenes): 64px margins · header (QuietSend / BNB Chain ·
AnomaPay) · step label · 44px title · 22px body · left visual panel
(680×290) · right phone (336×488) · one-line English subtitle bar.
Flat navy background, gold/teal accents, no city, no courier, no particles.

| Time | Step | Narration / subtitle (exact) | Left visual | Phone UI |
|---|---|---|---|---|
| 0:00–0:07.5 | 1 · The need | Ana works abroad. This month she must send exactly 317.42 USDT home. | Ana (abroad) → 317.42 card → Mom (home), note: school fees | To: Mom · amount typed 317.42 · purpose: school fees |
| 0:07.5–0:15 | 2 · The problem | On a public chain, anyone can see who sent it, when, and how much. | Public explorer card: From / To / Amount 317.42 / Time, PUBLIC badge | Same transfer marked “Visible to everyone” |
| 0:15–0:22.5 | 3 · The hidden leak | Even shielded, a unique amount can link the deposit and withdrawal edges. | Deposit 317.42 → shielded pool → Withdrawal 317.42, red dashed “same amount” link | Warning: unique amount |
| 0:22.5–0:30 | 4 · The check | QuietSend checks first: 317.42 scores 70 out of 100 — high risk. | Score breakdown: non-round cents +45, odd whole number +25, total 70 | Fingerprint risk meter animates to 70/100 HIGH |
| 0:30–0:37.5 | 5 · The fix | So Ana splits it across days — 107.42, 105, and 105. The total stays exact. | Timeline Day 0 / Day 2 / Day 4 with equation = 317.42 | Split schedule rows, total 317.42 ✓ |
| 0:37.5–0:45 | 6 · The address | Mom's Pay Address is created locally with the real Anoma SDK. Her key never leaves her device. | Mom's device card: 184-char Pay Address, key stays local | To: Mom · Pay Address verified ✓ |
| 0:45–0:52.5 | 7 · The send | Ana sends the parts shielded. The public sees no amount, sender, or recipient. | Three parts → shielded pool → Mom; public view: shielded / shielded / shielded | Sending parts → Shielded ✓ |
| 0:52.5–1:00 | 8 · The proof | Later, Ana can prove the amount — without revealing Mom's address or her note. | Selective-disclosure receipt: Amount 317.42 ✓ revealed, recipient hidden, note hidden | Family proof ready ✓ · tagline |

Closing line on screen: “Send money home. Keep the amount yours.”
Honest-scope footnote (scene 8, small): “Real Anoma SDK · shielded settlement
is a labelled mock handoff in this demo.”

Split amounts match `splitSchedule(317.42)` in `src/core.mjs`
(107.42 + 105.00 + 105.00 = 317.42, days 0/2/4). Risk score 70/100 matches
`fingerprintScore(317.42)`.
