# Postfiatd LoanPay evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd or
observe a ledger. [ESTIMASI] Worked fee/accounting numbers
use synthetic inputs, labelled where they appear.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanPay.cpp/.h are
transactor-detail files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttLOAN_PAY` is transaction type 84, delegatable,
gated on `featureLendingProtocol`, with privileges
`mayAuthorizeMPT | mustModifyVault` and required fields
`sfLoanID` and `sfAmount` (the latter MPT-supported)
(`include/xrpl/protocol/detail/transactions.macro:1074-1080`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares `checkExtraFeatures`,
`getFlagsMask`, `preflight`, `calculateBaseFee`,
`preclaim`, and `doApply` (`LoanPay.h:8-34`).
[FAKTA] `checkExtraFeatures` delegates to
`checkLendingProtocolDependencies` (`LoanPay.cpp:15-19`),
so lending-protocol dependency amendments gate the
transaction in addition to the macro feature.
[FAKTA] The specific flags are `tfLoanOverpayment`
0x00010000, `tfLoanFullPayment` 0x00020000, and
`tfLoanLatePayment` 0x00040000; `tfLoanPayMask` excludes
exactly those plus the universal flags
(`include/xrpl/protocol/TxFlags.h:288-306`), and
`getFlagsMask` returns that mask (`LoanPay.cpp:21-25`).
Any other specific flag bit is therefore invalid. The
loan object is `ltLOAN` 0x0089
(`include/xrpl/protocol/detail/ledger_entries.macro:559`).

## A2. Preflight

[FAKTA] Preflight runs in source order: a zero
`sfLoanID` returns `temINVALID` (`LoanPay.cpp:30-31`);
then a non-positive `sfAmount` returns `temBAD_AMOUNT`
(`LoanPay.cpp:33-34`); then the three payment flags are
mutually exclusive — more than one set (popcount of the
specific flags above 1, universal flags masked out)
returns `temINVALID_FLAG` (`LoanPay.cpp:36-47`).
Otherwise preflight returns `tesSUCCESS`
(`LoanPay.cpp:49`). [ANALISIS] No flag means a regular
payment; exactly one flag selects late, full, or
overpayment semantics in apply (A5). Preflight does not
check that the loan exists or that the amount covers any
payment due; those are preclaim/apply concerns.

## A3. Base fee scaling

[FAKTA] `calculateBaseFee` starts from the normal
transactor cost. Full and late payments always cost the
normal fee (`LoanPay.cpp:57-62`). For regular and
overpayment transactions the fee scales with the
estimated number of payments covered, at one base fee
per `loanPaymentsPerFeeIncrement` = 5 payments
(`include/xrpl/protocol/Protocol.h:195`;
`LoanPay.cpp:64-65,116-123`).
[FAKTA] The estimate is skipped (normal fee) when the
loan is missing, when payments remaining are at most 5,
when the next payment is already expired, when the
broker or vault is missing, or when the amount asset
does not match the vault asset — each deferring the real
error to preclaim (`LoanPay.cpp:69-100`).
[FAKTA] Otherwise the regular payment is the periodic
payment rounded to the loan scale plus the loan service
fee (`LoanPay.cpp:102-106`); the estimated payment
count is amount divided by that regular payment,
rounded up for overpayments and down otherwise
(`LoanPay.cpp:108-114`); fee increments are that
estimate divided by 5, rounded up, with a minimum of
one, times the normal cost (`LoanPay.cpp:116-123`).
[ESTIMASI] Synthetic example: normal cost 10, regular
payment 100, amount 1100 gives an estimate of 11
payments and 3 increments, i.e. a fee of 30; amount 1010
estimates 10 payments regularly (fee 20) but 11 as an
overpayment (fee 30).

## A4. Preclaim

[FAKTA] Preclaim checks, in source order: a missing
loan returns `tecNO_ENTRY` (140) (`LoanPay.cpp:135-140`;
`include/xrpl/protocol/TER.h:306`); a sender who is not
the loan borrower returns `tecNO_PERMISSION` (139)
(`LoanPay.cpp:142-146`; `TER.h:305`); an overpayment
flag on a loan without `lsfLoanOverpayment` returns
`temINVALID_FLAG` (`LoanPay.cpp:148-153`); a loan with
zero payments remaining or zero principal outstanding
returns `tecKILLED` (150) (`LoanPay.cpp:155-162`;
`TER.h:316`); a missing broker or vault — commented
impossible and coverage-excluded — returns
`tefBAD_LEDGER` (`LoanPay.cpp:164-183`); an amount
asset differing from the vault asset returns
`tecWRONG_ASSET` (194) (`LoanPay.cpp:184-191`;
`TER.h:360`).
[FAKTA] Then freeze/auth checks pass through unchanged:
borrower frozen (`checkFrozen`, `LoanPay.cpp:193-197`),
vault pseudo-account deep-frozen (`checkDeepFrozen`,
`LoanPay.cpp:198-203`), and borrower not authorized for
the asset (`requireAuth`, `LoanPay.cpp:204-208`).
[FAKTA] Finally the borrower must hold the full
transaction amount — partial payments are not supported
even if the loan takes less — measured with frozen and
unauthorized balances as zero over the full balance;
shortfall returns `tecINSUFFICIENT_FUNDS` (159)
(`LoanPay.cpp:209-227`; `TER.h:325`). Success returns
`tesSUCCESS` (`LoanPay.cpp:229`).

## A5. Apply: payee routing, unimpair, payment computation

[FAKTA] `doApply` re-peeks loan, broker, and vault;
any missing returns `tefBAD_LEDGER` as a coverage-
excluded impossibility (`LoanPay.cpp:241-257`).
[FAKTA] The broker fee goes to the broker owner only
when cover available is at least the minimum cover
(debt total times cover-rate minimum, rounded up to
the loan scale), the owner is not deep-frozen, and the
owner is strongly authorized; otherwise the whole fee
goes to the broker pseudo-account as first-loss cover
(`LoanPay.cpp:259-287,482-489`). If the fee must go to
the pseudo-account and that account is deep-frozen, the
payment fails with that check's result
(`LoanPay.cpp:289-300`).
[FAKTA] An impaired loan is unimpaired before payment
so original values apply; failure returns unchanged and
discards the change (`LoanPay.cpp:305-316`).
[FAKTA] Payment type is selected from the single flag:
late, full, overpayment, else regular
(`LoanPay.cpp:318-327`). `loanMakePayment` computes
principal, interest, fee, and value change; its error
returns unchanged (`LoanPay.cpp:329-339`), and on
success the modified loan object is written
(`LoanPay.cpp:341-343`). Negative principal, interest,
or fee parts return `tecLIMIT_EXCEEDED` (195) as a
coverage-excluded guard (`LoanPay.cpp:365-372`;
`TER.h:361`). [ANALISIS] The internal arithmetic of
`loanMakePayment` (interest accrual, late/full/
overpayment schedules) is outside LoanPay.cpp and is
modelled here only through its returned parts; it is
unproven by this pack beyond the call contract above.

## A6. Apply: accounting and fund movement

[FAKTA] The vault receives principal plus interest,
rounded down to the vault asset scale
(`LoanPay.cpp:387-398`); broker debt is reduced by the
raw vault amount minus value change, via an imprecise-
number adjustment at vault scale (`LoanPay.cpp:399-427`).
Vault assets available increase by the rounded amount
and assets total by the value change
(`LoanPay.cpp:451-452`); available exceeding total
returns `tecINTERNAL` (144) as a coverage-excluded
guard (`LoanPay.cpp:454-468`; `TER.h:310`).
[FAKTA] Before moving funds, strong authorization is
required for the vault pseudo-account when the vault
amount is non-zero, and for the broker payee when the
fee is non-zero; a broker payee who is the payer gets
a recreated empty holding if needed, ignoring
`tecDUPLICATE` (`LoanPay.cpp:532-558`).
[FAKTA] Funds move in one `accountSendMulti` from the
borrower to the vault pseudo-account and broker payee
with the transfer fee waived; its result returns
unchanged on failure (`LoanPay.cpp:560-568`). Success
returns `tesSUCCESS` (`LoanPay.cpp:646`).
[ANALISIS] Because preclaim requires the full amount
but apply may take less (A4), the unspent remainder
simply stays with the borrower; there is no refund leg.

## A7. Result codes and negative cases

[FAKTA] Malformed: `temINVALID` (zero LoanID),
`temBAD_AMOUNT` (non-positive amount), `temINVALID_FLAG`
(multiple payment flags, unknown specific flag, or
overpayment not allowed) (A1, A2, A4). Claimable:
`tecNO_ENTRY`, `tecNO_PERMISSION`, `tecKILLED`,
`tecWRONG_ASSET`, freeze/auth passthroughs,
`tecINSUFFICIENT_FUNDS` (A4). Apply: `tefBAD_LEDGER`
impossibilities, broker deep-freeze passthrough,
unimpair and payment-computation passthroughs,
`tecLIMIT_EXCEEDED`, `tecINTERNAL`, auth and send
passthroughs (A5, A6).
[ANALISIS] Negative space: LoanPay itself never checks
payment-due timing — late/early semantics are enforced
inside `loanMakePayment`; it never partially pays below
the stated amount's balance requirement; and it never
splits the broker fee between owner and cover.

## A8. Limitations

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, observe a
  ledger, or prove `loanMakePayment`, `unimpairLoan`,
  freeze/auth helpers, or `accountSendMulti` internals.
- Fee and accounting examples are synthetic inputs
  exercising the cited formulas, not observed values.
- Coverage-excluded impossibility branches are modelled
  as written; their unreachability is not proven here.
