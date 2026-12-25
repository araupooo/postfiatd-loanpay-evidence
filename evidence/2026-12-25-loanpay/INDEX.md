# Claim index — LoanPay

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. LoanPay.cpp/.h are transactor-detail
files unless pathed.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttLOAN_PAY=84 delegatable, LoanID+Amount required (A1) | transactions.macro:1074-1080; tx_format_type84_delegatable_required_fields | format | verified |
| Lending dependencies off (A1) | LoanPay.cpp:15-19; feature_lending_deps_off_disabled | temDISABLED | verified |
| Flag mask: 3 payment flags, other bit invalid (A1) | LoanPay.cpp:21-25; TxFlags.h:292-306; flags_mask_three_payment_flags | temINVALID_FLAG | verified |
| Zero LoanID, before amount (A2) | LoanPay.cpp:30-34; preflight_zero_loan_id_invalid_before_amount | temINVALID | verified |
| Non-positive amount (A2) | LoanPay.cpp:33-34; preflight_nonpositive_amount_bad_amount | temBAD_AMOUNT | verified |
| Two payment flags (A2) | LoanPay.cpp:36-47; preflight_two_flags_invalid_flag | temINVALID_FLAG | verified |
| Three payment flags (A2) | LoanPay.cpp:41-47; preflight_three_flags_invalid_flag | temINVALID_FLAG | verified |
| Single flag each (A2) | LoanPay.cpp:41-49; preflight_single_flag_each_ok | tesSUCCESS | verified |
| No flag regular (A2) | LoanPay.cpp:41-49; preflight_no_flag_regular_ok | tesSUCCESS | verified |
| Universal flag ignored in popcount (A2) | LoanPay.cpp:38-42; preflight_universal_flag_ignored_in_popcount | tesSUCCESS | verified |
| Full/late base fee normal (A3) | LoanPay.cpp:59-62; fee_full_or_late_payment_normal | normal | verified |
| Missing loan fee normal (A3) | LoanPay.cpp:69-72; fee_missing_loan_normal | normal | verified |
| Remaining <=5 fee normal (A3) | LoanPay.cpp:74-79; Protocol.h:195; fee_remaining_at_increment_normal | normal | verified |
| Remaining >5 fee estimate (A3) | LoanPay.cpp:104-123; fee_remaining_above_increment_estimate | 2x normal | verified |
| Expired fee normal (A3) | LoanPay.cpp:81-84; fee_expired_normal | normal | verified |
| Missing broker/vault fee normal (A3) | LoanPay.cpp:86-94; fee_missing_broker_or_vault_normal | normal | verified |
| Asset mismatch fee normal (A3) | LoanPay.cpp:96-100; fee_asset_mismatch_normal | normal | verified |
| Overpayment estimate rounds up (A3) | LoanPay.cpp:108-121; fee_overpayment_rounds_estimate_up | 3x vs 2x | verified |
| Fee increments minimum one (A3) | LoanPay.cpp:118-123; fee_increments_minimum_one | normal | verified |
| Fee increments ceil division (A3) | LoanPay.cpp:116-123; fee_increments_ceil_division | 3x normal | verified |
| Missing loan (A4) | LoanPay.cpp:135-140; TER.h:306; preclaim_missing_loan_no_entry | tecNO_ENTRY | verified |
| Not borrower (A4) | LoanPay.cpp:142-146; TER.h:305; preclaim_not_borrower_no_permission | tecNO_PERMISSION | verified |
| Overpayment not allowed (A4) | LoanPay.cpp:148-153; preclaim_overpayment_not_allowed_invalid_flag | temINVALID_FLAG | verified |
| Overpayment allowed (A4) | LoanPay.cpp:148-153; preclaim_overpayment_allowed_ok | tesSUCCESS | verified |
| Paid off remaining/principal zero (A4) | LoanPay.cpp:158-162; TER.h:316; preclaim_paid_off_killed | tecKILLED | verified |
| Missing broker/vault (A4) | LoanPay.cpp:164-183; preclaim_missing_broker_or_vault_bad_ledger | tefBAD_LEDGER | verified |
| Wrong asset (A4) | LoanPay.cpp:187-191; TER.h:360; preclaim_wrong_asset | tecWRONG_ASSET | verified |
| Borrower frozen passthrough (A4) | LoanPay.cpp:193-197; preclaim_borrower_frozen_passthrough | passthrough | verified |
| Vault deep-frozen passthrough (A4) | LoanPay.cpp:198-203; preclaim_vault_deep_frozen_passthrough | passthrough | verified |
| Borrower unauthorized passthrough (A4) | LoanPay.cpp:204-208; preclaim_borrower_unauthorized_passthrough | passthrough | verified |
| Insufficient funds full amount (A4) | LoanPay.cpp:209-227; TER.h:325; preclaim_insufficient_funds_full_amount | tecINSUFFICIENT_FUNDS | verified |
| Exact balance (A4) | LoanPay.cpp:213-229; preclaim_exact_balance_ok | tesSUCCESS | verified |
| Order borrower before paid-off (A4) | LoanPay.cpp:142-162; preclaim_order_borrower_before_paid_off | tecNO_PERMISSION | verified |
| Apply missing objects (A5) | LoanPay.cpp:241-255; apply_missing_objects_bad_ledger | tefBAD_LEDGER | verified |
| Broker fee to owner cover sufficient (A5) | LoanPay.cpp:264-287; apply_broker_fee_to_owner_cover_sufficient | owner | verified |
| Broker fee to pseudo cover short (A5) | LoanPay.cpp:272-287; apply_broker_fee_to_pseudo_cover_short | pseudo | verified |
| Broker fee pseudo owner frozen/unauth (A5) | LoanPay.cpp:281-287; apply_broker_fee_to_pseudo_owner_frozen_or_unauth | pseudo | verified |
| Both broker routes deep-frozen (A5) | LoanPay.cpp:289-300; apply_both_broker_routes_deep_frozen_fail | passthrough | verified |
| Unimpair before payment (A5) | LoanPay.cpp:305-316; apply_unimpair_before_payment_failure_passthrough | passthrough | verified |
| Payment type selection (A5) | LoanPay.cpp:318-327; apply_payment_type_selection | 4 types | verified |
| Payment parts error passthrough (A5) | LoanPay.cpp:329-339; apply_payment_parts_error_passthrough | passthrough | verified |
| Negative parts (A5) | LoanPay.cpp:365-372; TER.h:361; apply_negative_parts_limit_exceeded | tecLIMIT_EXCEEDED | verified |
| Vault/broker accounting (A6) | LoanPay.cpp:384-427,451-452; apply_vault_broker_accounting | avail/total/debt | verified |
| Value change and cover credit (A6) | LoanPay.cpp:399-427,482-489; apply_value_change_and_cover_credit | cover+=fee | verified |
| Vault rounding down, internal guard (A6) | LoanPay.cpp:391-394,454-468; apply_vault_rounding_down_and_internal_guard | tecINTERNAL | verified |
| Auth and send flow (A6) | LoanPay.cpp:532-568; apply_auth_and_send_flow | passthrough | verified |
| Broker holding recreate duplicate ignored (A6) | LoanPay.cpp:539-558; apply_broker_holding_recreate_duplicate_ignored | tecDUPLICATE ok | verified |
| Apply success (A6) | LoanPay.cpp:560-568,646; apply_success_tes_success | tesSUCCESS | verified |
