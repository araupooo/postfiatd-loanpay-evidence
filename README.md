# Postfiatd LoanPay evidence pack

LoanPay transactor rules at a pinned commit: transaction
format (type 84, delegatable, LoanID and Amount required)
and lending-protocol dependency gate, three mutually
exclusive payment flags (late, full, overpayment),
preflight zero-ID/amount/flag checks, base-fee scaling
by estimated payments covered, preclaim borrower,
overpayment-permission, paid-off, asset, freeze, auth,
and full-amount funds checks, apply broker-fee payee
routing by cover, unimpair-before-payment, payment-type
selection, vault/broker accounting with value change
and rounding, strong-auth and multi-send fund movement,
and result codes.
Evidence: `evidence/2026-12-25-loanpay/`
(REPORT.md, INDEX.md, harness/model.py,
scripts/verify-upstream-pin.sh, unedited logs,
MANIFEST.sha256, clean-clone transcript archived in repo;
the clean-clone check also runs in CI). CI: harness,
upstream pin, manifest, tamper detection, clean clone;
separate tamper-abort expected-failure workflow.
`ci-evidence.md` at the repository root archives the
verification evidence for this pack: harness result and
digest, manifest and tamper checks, and clean-clone
evidence.
