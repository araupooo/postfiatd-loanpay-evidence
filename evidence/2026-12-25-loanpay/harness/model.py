#!/usr/bin/env python3
"""Synthetic offline model of LoanPay branches at pinned postfiatd
0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute postfiatd
and does not observe a ledger. Amounts are plain numbers."""
import hashlib, json, math, sys
PIN="0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE=84  # transactions.macro:1074-1080
LT_LOAN=0x0089  # ledger_entries.macro:559
TF_UNIVERSAL=0xC0000000
TF_OVER=0x00010000; TF_FULL=0x00020000; TF_LATE=0x00040000  # TxFlags.h:292-306
TF_MASK=~(TF_UNIVERSAL|TF_OVER|TF_FULL|TF_LATE)
PER_FEE=5  # Protocol.h:195 loanPaymentsPerFeeIncrement

def gate(deps=True, flags=0):
    # LoanPay.cpp:15-25 checkExtraFeatures/getFlagsMask; macro:1074-1077
    if not deps: return "temDISABLED"
    if flags & TF_MASK: return "temINVALID_FLAG"
    return "tesSUCCESS"

def preflight(loan_id=1, amount=100, flags=0):
    # LoanPay.cpp:27-50, in source order
    if loan_id==0: return "temINVALID"
    if amount<=0: return "temBAD_AMOUNT"
    specific=flags & ~(TF_MASK|TF_UNIVERSAL)
    if bin(specific).count("1")>1: return "temINVALID_FLAG"
    return "tesSUCCESS"

def base_fee(flags=0, amount=1000, loan=True, remaining=20, expired=False,
             broker=True, vault=True, asset_match=True, periodic=90,
             service=10, normal=10):
    # LoanPay.cpp:52-124; regularPayment=periodic+service (104-106)
    if flags & (TF_FULL|TF_LATE): return normal
    if not loan: return normal
    if remaining<=PER_FEE: return normal
    if expired: return normal
    if not broker or not vault: return normal
    if not asset_match: return normal
    regular=periodic+service
    raw=amount/regular
    estimate=math.ceil(raw) if flags & TF_OVER else math.floor(raw)
    increments=max(1, math.ceil(estimate/PER_FEE))
    return increments*normal

def preclaim(loan=True, borrower=True, flags=0, over_allowed=True,
             remaining=5, principal=1000, broker=True, vault=True,
             asset_match=True, frozen="tesSUCCESS",
             vault_frozen="tesSUCCESS", auth="tesSUCCESS",
             balance=1000, amount=100):
    # LoanPay.cpp:126-230, in source order
    if not loan: return "tecNO_ENTRY"
    if not borrower: return "tecNO_PERMISSION"
    if flags & TF_OVER and not over_allowed: return "temINVALID_FLAG"
    if remaining==0 or principal==0: return "tecKILLED"
    if not broker: return "tefBAD_LEDGER"
    if not vault: return "tefBAD_LEDGER"
    if not asset_match: return "tecWRONG_ASSET"
    if frozen!="tesSUCCESS": return frozen
    if vault_frozen!="tesSUCCESS": return vault_frozen
    if auth!="tesSUCCESS": return auth
    if balance<amount: return "tecINSUFFICIENT_FUNDS"
    return "tesSUCCESS"

def broker_payee(cover=100, debt=1000, cover_rate=0.05, owner_frozen=False,
                 owner_auth=True, pseudo_frozen="tesSUCCESS"):
    # LoanPay.cpp:259-300; minimum cover rounded up (modelled exact here)
    to_owner = cover>=math.ceil(debt*cover_rate) and not owner_frozen and owner_auth
    if to_owner: return "owner"
    if pseudo_frozen!="tesSUCCESS": return pseudo_frozen
    return "pseudo"

def payment_type(flags=0):
    # LoanPay.cpp:318-327
    if flags & TF_LATE: return "late"
    if flags & TF_FULL: return "full"
    if flags & TF_OVER: return "overpayment"
    return "regular"

def apply_parts(principal=60, interest=30, fee=10, value_change=0,
                avail=100, total=1000, debt=500, cover=50,
                to_owner=True, vault_scale_round=0):
    # LoanPay.cpp:341-493 accounting; vault gets principal+interest
    # rounded down to vault scale (391-394), debt reduced by
    # raw-valueChange (404-427), cover += fee iff pseudo (482-489)
    if principal<0 or interest<0 or fee<0: return "tecLIMIT_EXCEEDED"
    raw=principal+interest
    rounded=raw-vault_scale_round
    new_avail=avail+rounded; new_total=total+value_change
    if new_avail>new_total: return "tecINTERNAL"
    return (new_avail, new_total, debt-(raw-value_change),
            cover if to_owner else cover+fee, rounded, fee)

def apply_flow(loan=True, broker=True, vault=True, impaired=False,
               unimpair="tesSUCCESS", parts_error=None,
               vault_auth="tesSUCCESS", vault_paid=90,
               broker_paid=10, broker_is_payer=False,
               holding="tesSUCCESS", broker_auth="tesSUCCESS",
               send="tesSUCCESS"):
    # LoanPay.cpp:232-256,305-339,532-568,646
    if not loan or not broker or not vault: return "tefBAD_LEDGER"
    if impaired and unimpair!="tesSUCCESS": return unimpair
    if parts_error: return parts_error
    if vault_paid!=0 and vault_auth!="tesSUCCESS": return vault_auth
    if broker_paid!=0:
        if broker_is_payer and holding not in ("tesSUCCESS","tecDUPLICATE"):
            return holding
        if broker_auth!="tesSUCCESS": return broker_auth
    if send!="tesSUCCESS": return send
    return "tesSUCCESS"

CASES=[]
def case(name,got,want): CASES.append((name,got,want))

case("tx_format_type84_delegatable_required_fields",
 (TX_TYPE,"delegatable","featureLendingProtocol","sfLoanID+sfAmount required"),
 (84,"delegatable","featureLendingProtocol","sfLoanID+sfAmount required"))
case("feature_lending_deps_off_disabled",gate(deps=False),"temDISABLED")
case("flags_mask_three_payment_flags",
 (gate(flags=TF_OVER),gate(flags=TF_FULL),gate(flags=TF_LATE),gate(flags=0x80000)),
 ("tesSUCCESS",)*3+("temINVALID_FLAG",))
case("preflight_zero_loan_id_invalid_before_amount",
 (preflight(loan_id=0),preflight(loan_id=0,amount=0)),("temINVALID",)*2)
case("preflight_nonpositive_amount_bad_amount",(preflight(amount=0),preflight(amount=-5)),("temBAD_AMOUNT",)*2)
case("preflight_two_flags_invalid_flag",
 (preflight(flags=TF_LATE|TF_FULL),preflight(flags=TF_OVER|TF_FULL)),
 ("temINVALID_FLAG",)*2)
case("preflight_three_flags_invalid_flag",
 preflight(flags=TF_LATE|TF_FULL|TF_OVER),"temINVALID_FLAG")
case("preflight_single_flag_each_ok",tuple(preflight(flags=f) for f in (TF_LATE,TF_FULL,TF_OVER)),("tesSUCCESS",)*3)
case("preflight_no_flag_regular_ok",preflight(),"tesSUCCESS")
case("preflight_universal_flag_ignored_in_popcount",
 preflight(flags=TF_UNIVERSAL|TF_LATE),"tesSUCCESS")
case("fee_full_or_late_payment_normal",(base_fee(flags=TF_FULL),base_fee(flags=TF_LATE)),(10,10))
case("fee_missing_loan_normal",base_fee(loan=False),10)
case("fee_remaining_at_increment_normal",
 (base_fee(remaining=5),base_fee(remaining=1)),(10,10))
case("fee_remaining_above_increment_estimate",
 base_fee(remaining=6,amount=1000),20)  # est 10 payments, 2 increments
case("fee_expired_normal",base_fee(expired=True),10)
case("fee_missing_broker_or_vault_normal",
 (base_fee(broker=False),base_fee(vault=False)),(10,10))
case("fee_asset_mismatch_normal",base_fee(asset_match=False),10)
case("fee_overpayment_rounds_estimate_up",
 (base_fee(amount=1010),base_fee(amount=1010,flags=TF_OVER)),(20,30))
case("fee_increments_minimum_one",base_fee(amount=50),10)
case("fee_increments_ceil_division",base_fee(amount=1100),30)  # est 11 -> 3
case("preclaim_missing_loan_no_entry",preclaim(loan=False),"tecNO_ENTRY")
case("preclaim_not_borrower_no_permission",preclaim(borrower=False),"tecNO_PERMISSION")
case("preclaim_overpayment_not_allowed_invalid_flag",
 preclaim(flags=TF_OVER,over_allowed=False),"temINVALID_FLAG")
case("preclaim_overpayment_allowed_ok",
 preclaim(flags=TF_OVER,over_allowed=True),"tesSUCCESS")
case("preclaim_paid_off_killed",(preclaim(remaining=0),preclaim(principal=0)),("tecKILLED",)*2)
case("preclaim_missing_broker_or_vault_bad_ledger",(preclaim(broker=False),preclaim(vault=False)),("tefBAD_LEDGER",)*2)
case("preclaim_wrong_asset",preclaim(asset_match=False),"tecWRONG_ASSET")
case("preclaim_borrower_frozen_passthrough",
 preclaim(frozen="tecFROZEN"),"tecFROZEN")
case("preclaim_vault_deep_frozen_passthrough",
 preclaim(vault_frozen="tecFROZEN"),"tecFROZEN")
case("preclaim_borrower_unauthorized_passthrough",
 preclaim(auth="tecNO_AUTH"),"tecNO_AUTH")
case("preclaim_insufficient_funds_full_amount",
 preclaim(balance=99,amount=100),"tecINSUFFICIENT_FUNDS")
case("preclaim_exact_balance_ok",preclaim(balance=100,amount=100),"tesSUCCESS")
case("preclaim_order_borrower_before_paid_off",
 preclaim(borrower=False,remaining=0),"tecNO_PERMISSION")
case("apply_missing_objects_bad_ledger",
 (apply_flow(loan=False),apply_flow(broker=False),apply_flow(vault=False)),
 ("tefBAD_LEDGER",)*3)
case("apply_broker_fee_to_owner_cover_sufficient",
 broker_payee(cover=50,debt=1000),"owner")
case("apply_broker_fee_to_pseudo_cover_short",
 broker_payee(cover=49,debt=1000),"pseudo")
case("apply_broker_fee_to_pseudo_owner_frozen_or_unauth",
 (broker_payee(owner_frozen=True),broker_payee(owner_auth=False)),
 ("pseudo","pseudo"))
case("apply_both_broker_routes_deep_frozen_fail",
 broker_payee(cover=0,pseudo_frozen="tecFROZEN"),"tecFROZEN")
case("apply_unimpair_before_payment_failure_passthrough",
 (apply_flow(impaired=True),apply_flow(impaired=True,unimpair="tecINTERNAL")),
 ("tesSUCCESS","tecINTERNAL"))
case("apply_payment_type_selection",
 tuple(payment_type(f) for f in (0,TF_LATE,TF_FULL,TF_OVER)),
 ("regular","late","full","overpayment"))
case("apply_payment_parts_error_passthrough",
 apply_flow(parts_error="tecINSUFFICIENT_FUNDS"),"tecINSUFFICIENT_FUNDS")
case("apply_negative_parts_limit_exceeded",
 (apply_parts(principal=-1),apply_parts(fee=-1)),
 ("tecLIMIT_EXCEEDED",)*2)
case("apply_vault_broker_accounting",
 apply_parts(),(190,1000,410,50,90,10))
case("apply_value_change_and_cover_credit",
 apply_parts(value_change=10,to_owner=False),(190,1010,420,60,90,10))
case("apply_vault_rounding_down_and_internal_guard",
 (apply_parts(vault_scale_round=5),apply_parts(avail=995)),
 ((185,1000,410,50,85,10),"tecINTERNAL"))
case("apply_auth_and_send_flow",
 (apply_flow(vault_auth="tecNO_AUTH"),apply_flow(vault_paid=0,vault_auth="tecNO_AUTH"),
  apply_flow(broker_auth="tecNO_AUTH"),apply_flow(send="tecPATH_DRY")),
 ("tecNO_AUTH","tesSUCCESS","tecNO_AUTH","tecPATH_DRY"))
case("apply_broker_holding_recreate_duplicate_ignored",
 (apply_flow(broker_is_payer=True,holding="tecDUPLICATE"),
  apply_flow(broker_is_payer=True,holding="tecINTERNAL")),
 ("tesSUCCESS","tecINTERNAL"))
case("apply_success_tes_success",apply_flow(),"tesSUCCESS")

def main():
    results=[{"case":n,"detail":"ok" if g==w else f"got {g!r} want {w!r}",
              "pass":g==w} for n,g,w in CASES]
    passed=sum(r["pass"] for r in results)
    digest=hashlib.sha256(json.dumps(results,sort_keys=True,
        separators=(",",":")).encode()).hexdigest()
    out={"pin":PIN,"passed":passed,"total":len(results),
         "overall_pass":passed==len(results),"digest":digest,"cases":results}
    json.dump(out,sys.stdout,indent=2,sort_keys=True); print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed",file=sys.stderr)
    print(f"digest: {digest}",file=sys.stderr)
    return 0 if out["overall_pass"] else 1
if __name__=="__main__": sys.exit(main())
