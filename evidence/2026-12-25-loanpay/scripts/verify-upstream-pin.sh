#!/usr/bin/env bash
# Fetch postfiatd at the pinned commit, verify HEAD, and grep anchor
# symbols as spot checks. The greps are anchors only: they do not
# verify every line cited in REPORT.md.
set -euo pipefail
PIN=0085a1ff885d6a446369cf73a4430f75af22be55
WORK="$(mktemp -d)"
git init -q "$WORK"
cd "$WORK"
git remote add origin https://github.com/postfiatorg/postfiatd.git
git fetch -q --depth 1 origin "$PIN"
git checkout -q FETCH_HEAD
HEAD_SHA="$(git rev-parse HEAD)"
echo "$HEAD_SHA"
test "$HEAD_SHA" = "$PIN"
echo "PIN VERIFIED: HEAD == $PIN"
grep -n "LoanPay::checkExtraFeatures" src/xrpld/app/tx/detail/LoanPay.cpp
grep -n "LoanPay::getFlagsMask" src/xrpld/app/tx/detail/LoanPay.cpp
grep -n "LoanPay::preflight" src/xrpld/app/tx/detail/LoanPay.cpp
grep -n "LoanPay::calculateBaseFee" src/xrpld/app/tx/detail/LoanPay.cpp
grep -n "LoanPay::preclaim" src/xrpld/app/tx/detail/LoanPay.cpp
grep -n "LoanPay::doApply" src/xrpld/app/tx/detail/LoanPay.cpp
grep -n "TRANSACTION(ttLOAN_PAY, 84, LoanPay," include/xrpl/protocol/detail/transactions.macro
grep -n "tfLoanPayMask = ~(tfUniversal |" include/xrpl/protocol/TxFlags.h
grep -n "loanPaymentsPerFeeIncrement = 5" include/xrpl/protocol/Protocol.h
grep -n "tecKILLED = 150" include/xrpl/protocol/TER.h
echo "UPSTREAM PIN CHECK PASS"
