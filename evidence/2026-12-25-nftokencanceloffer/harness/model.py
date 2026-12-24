#!/usr/bin/env python3
"""Synthetic offline model of NFTokenCancelOffer branches at pinned
postfiatd 0085a1ff885d6a446369cf73a4430f75af22be55. Does not execute
postfiatd and does not observe a ledger. Offer IDs are plain strings;
expiry compares integer parent-close time with integer expiration."""
import hashlib, json, sys

PIN = "0085a1ff885d6a446369cf73a4430f75af22be55"
TX_TYPE = 28  # transactions.macro:382-388
LT_NFTOKEN_OFFER = 0x0037  # ledger_entries.macro:45-55
OFFER_FIELDS = ("sfOwner", "sfNFTokenID", "sfAmount", "sfOwnerNode",
                "sfNFTokenOfferNode", "sfDestination", "sfExpiration",
                "sfPreviousTxnID", "sfPreviousTxnLgrSeq")
TF_UNIVERSAL = 0xC0000000  # TxFlags.h:60-63
MAX_CANCEL = 500  # Protocol.h:71-72
LSF_SELL_NFTOKEN = 0x00000001  # LedgerFormats.h:180

def preflight(feature=True, flags=0, ids=("offer1",)):
    # Gate order: Transactor.h:412-431 (feature, extra features,
    # flag mask, then T::preflight). Mask TxFlags.h:234-235 via
    # NFTokenCancelOffer.cpp:30-35. No checkExtraFeatures override
    # (NFTokenCancelOffer.h:27-46), base returns true
    # (Transactor.h:375-379).
    if not feature:
        return "temDISABLED"
    if flags & ~TF_UNIVERSAL:
        return "temINVALID_FLAG"
    # NFTokenCancelOffer::preflight cpp:37-52.
    if len(ids) == 0 or len(ids) > MAX_CANCEL:  # cpp:40-42
        return "temMALFORMED"
    ordered = sorted(ids)  # cpp:46-49: sort, adjacent duplicate check
    if any(a == b for a, b in zip(ordered, ordered[1:])):
        return "temMALFORMED"
    return "tesSUCCESS"  # cpp:51

def has_expired(parent_close, expiration):
    # View.cpp:174-181: exp && parentCloseTime >= exp.
    return expiration is not None and parent_close >= expiration

def offer(owner="owner", destination=None, expiration=None,
          entry_type="ltNFTOKEN_OFFER", sell=True):
    return dict(owner=owner, destination=destination,
                expiration=expiration, type=entry_type, sell=sell)

def preclaim(account="owner", ids=("offer1",), offers=None,
             parent_close=1000):
    # NFTokenCancelOffer::preclaim cpp:54-94. Returns
    # (result, first_bad_index_or_None); find_if stops at the first
    # id whose predicate is true (cpp:61-91).
    offers = offers or {}
    for i, oid in enumerate(ids):
        o = offers.get(oid)  # ctx.view.read(keylet::child(id)), cpp:62
        if o is None:  # cpp:66-68: assumed already consumed
            continue
        if o["type"] != "ltNFTOKEN_OFFER":  # cpp:72-73
            return ("tecNO_PERMISSION", i)
        if has_expired(parent_close, o["expiration"]):  # cpp:76-77
            continue
        if o["owner"] == account:  # cpp:80-81
            continue
        if o["destination"] is not None and o["destination"] == account:
            continue  # cpp:84-85
        return ("tecNO_PERMISSION", i)  # cpp:87, then 90-91
    return ("tesSUCCESS", None)  # cpp:93

def delete_token_offer(o, owner_dir_ok=True, nft_dir_ok=True):
    # nft::deleteTokenOffer, NFTokenUtils.cpp:681-713. Returns
    # (ok, dirs_removed, owner_count_delta, erased).
    if o["type"] != "ltNFTOKEN_OFFER":  # 684-685
        return (False, (), 0, False)
    if not owner_dir_ok:  # owner directory, 689-694
        return (False, (), 0, False)
    dirs = ("ownerDir",)
    # Sell flag selects nft_sells, else nft_buys (698-703). If this
    # removal fails, the owner-directory removal already happened.
    if not nft_dir_ok:
        return (False, dirs, 0, False)
    dirs = dirs + ("nft_sells" if o["sell"] else "nft_buys",)
    # adjustOwnerCount(-1) then erase (705-712).
    return (True, dirs, -1, True)

def do_apply(ids=("offer1",), offers=None, delete_ok=None):
    # NFTokenCancelOffer::doApply cpp:96-113: iterate ids in order,
    # peek keylet::nftoffer(id) (Indexes.h:266-270); missing offers
    # are skipped; a failed delete is tefBAD_LEDGER immediately,
    # after any earlier deletions in the same loop.
    offers = offers or {}
    delete_ok = delete_ok or {}
    deleted = []
    for oid in ids:
        if oid not in offers:  # cpp:101: offer null, skip
            continue
        if not delete_ok.get(oid, True):  # cpp:101-108
            return ("tefBAD_LEDGER", tuple(deleted))
        deleted.append(oid)
    return ("tesSUCCESS", tuple(deleted))  # cpp:112

CASES = []
def case(name, got, want):
    CASES.append((name, got, want))

case("tx_format_type28_delegatable_required_offers",
     (TX_TYPE, "delegatable", "featureNonFungibleTokensV1", "soeREQUIRED"),
     (28, "delegatable", "featureNonFungibleTokensV1", "soeREQUIRED"))
case("flags_universal_only_mask",
     (preflight(flags=0x00000001), preflight(flags=TF_UNIVERSAL),
      preflight(flags=0)),
     ("temINVALID_FLAG", "tesSUCCESS", "tesSUCCESS"))
case("feature_nft_v1_off_disabled", preflight(feature=False), "temDISABLED")
case("feature_gate_before_flag_mask",
     preflight(feature=False, flags=0x00000001), "temDISABLED")
case("preflight_empty_list_malformed", preflight(ids=()), "temMALFORMED")
case("preflight_single_id_ok", preflight(ids=("a",)), "tesSUCCESS")
case("preflight_max_500_ids_ok",
     preflight(ids=tuple(f"id{i}" for i in range(500))), "tesSUCCESS")
case("preflight_501_ids_malformed",
     preflight(ids=tuple(f"id{i}" for i in range(501))), "temMALFORMED")
case("preflight_adjacent_duplicate_malformed",
     preflight(ids=("a", "a", "b")), "temMALFORMED")
case("preflight_nonadjacent_duplicate_sorted_malformed",
     preflight(ids=("b", "a", "c", "a")), "temMALFORMED")
case("preflight_unsorted_unique_ok",
     preflight(ids=("c", "a", "b")), "tesSUCCESS")
case("preflight_500_with_duplicate_malformed",
     preflight(ids=tuple([f"id{i}" for i in range(499)] + ["id0"])),
     "temMALFORMED")
case("preflight_501_with_duplicate_malformed",
     preflight(ids=tuple([f"id{i}" for i in range(500)] + ["id0"])),
     "temMALFORMED")
case("lt_nftoken_offer_fields", (LT_NFTOKEN_OFFER, len(OFFER_FIELDS)),
     (0x0037, 9))
case("field_and_cap_constants", (MAX_CANCEL, LSF_SELL_NFTOKEN), (500, 1))
case("has_expired_no_expiration", has_expired(1000, None), False)
case("has_expired_future_expiration", has_expired(1000, 1001), False)
case("has_expired_equal_boundary", has_expired(1000, 1000), True)
case("has_expired_past_expiration", has_expired(1000, 999), True)
case("preclaim_missing_offer_ok",
     preclaim(ids=("gone",), offers={}), ("tesSUCCESS", None))
case("preclaim_all_missing_ok",
     preclaim(ids=("a", "b", "c"), offers={}), ("tesSUCCESS", None))
case("preclaim_wrong_type_stranger_no_permission",
     preclaim(account="stranger", offers={"offer1": offer(
         entry_type="ltACCOUNT_ROOT")}), ("tecNO_PERMISSION", 0))
case("preclaim_wrong_type_expired_still_no_permission",
     preclaim(account="stranger", offers={"offer1": offer(
         entry_type="ltACCOUNT_ROOT", expiration=1)}),
     ("tecNO_PERMISSION", 0))
case("preclaim_wrong_type_owner_still_no_permission",
     preclaim(account="owner", offers={"offer1": offer(
         entry_type="ltACCOUNT_ROOT")}), ("tecNO_PERMISSION", 0))
case("preclaim_expired_stranger_ok",
     preclaim(account="stranger",
              offers={"offer1": offer(expiration=1000)}),
     ("tesSUCCESS", None))
case("preclaim_expired_destination_other_stranger_ok",
     preclaim(account="stranger", offers={"offer1": offer(
         destination="someone", expiration=999)}), ("tesSUCCESS", None))
case("preclaim_unexpired_owner_ok",
     preclaim(account="owner",
              offers={"offer1": offer(expiration=2000)}),
     ("tesSUCCESS", None))
case("preclaim_no_expiration_owner_ok",
     preclaim(account="owner", offers={"offer1": offer()}),
     ("tesSUCCESS", None))
case("preclaim_unexpired_destination_ok",
     preclaim(account="dest", offers={"offer1": offer(
         destination="dest", expiration=2000)}), ("tesSUCCESS", None))
case("preclaim_unexpired_stranger_no_destination_no_permission",
     preclaim(account="stranger",
              offers={"offer1": offer(expiration=2000)}),
     ("tecNO_PERMISSION", 0))
case("preclaim_unexpired_stranger_destination_other_no_permission",
     preclaim(account="stranger", offers={"offer1": offer(
         destination="dest", expiration=2000)}), ("tecNO_PERMISSION", 0))
case("preclaim_future_expiration_stranger_no_permission",
     preclaim(account="stranger",
              offers={"offer1": offer(expiration=1001)}),
     ("tecNO_PERMISSION", 0))
case("preclaim_mixed_missing_owner_expired_ok",
     preclaim(account="owner", ids=("gone", "mine", "old"), offers={
         "mine": offer(), "old": offer(owner="other", expiration=1)}),
     ("tesSUCCESS", None))
case("preclaim_one_stranger_among_ok_no_permission",
     preclaim(account="owner", ids=("mine", "theirs"), offers={
         "mine": offer(), "theirs": offer(owner="other")}),
     ("tecNO_PERMISSION", 1))
case("preclaim_first_bad_index_reported",
     preclaim(account="owner", ids=("mine", "bad1", "bad2"), offers={
         "mine": offer(), "bad1": offer(owner="x"),
         "bad2": offer(owner="y")}), ("tecNO_PERMISSION", 1))
case("preclaim_owner_cancels_sell_and_buy_offers",
     preclaim(account="owner", ids=("sell1", "buy1"), offers={
         "sell1": offer(sell=True), "buy1": offer(sell=False)}),
     ("tesSUCCESS", None))
case("doapply_single_delete_ok",
     do_apply(offers={"offer1": offer()}), ("tesSUCCESS", ("offer1",)))
case("doapply_missing_skipped_ok",
     do_apply(ids=("gone",), offers={}), ("tesSUCCESS", ()))
case("doapply_all_missing_no_deletions_ok",
     do_apply(ids=("a", "b"), offers={}), ("tesSUCCESS", ()))
case("doapply_multiple_deletes_in_order",
     do_apply(ids=("b", "a", "c"), offers={
         "a": offer(), "b": offer(), "c": offer()}),
     ("tesSUCCESS", ("b", "a", "c")))
case("doapply_delete_fail_first_bad_ledger",
     do_apply(ids=("a", "b"), offers={"a": offer(), "b": offer()},
              delete_ok={"a": False}), ("tefBAD_LEDGER", ()))
case("doapply_delete_fail_second_keeps_first_deleted",
     do_apply(ids=("a", "b", "c"),
              offers={"a": offer(), "b": offer(), "c": offer()},
              delete_ok={"b": False}), ("tefBAD_LEDGER", ("a",)))
case("doapply_missing_between_deletes_ok",
     do_apply(ids=("a", "gone", "b"),
              offers={"a": offer(), "b": offer()}),
     ("tesSUCCESS", ("a", "b")))
case("delete_wrong_type_false_no_dirs",
     delete_token_offer(offer(entry_type="ltACCOUNT_ROOT")),
     (False, (), 0, False))
case("delete_owner_dir_fail_false",
     delete_token_offer(offer(), owner_dir_ok=False),
     (False, (), 0, False))
case("delete_sell_offer_uses_nft_sells",
     delete_token_offer(offer(sell=True)),
     (True, ("ownerDir", "nft_sells"), -1, True))
case("delete_buy_offer_uses_nft_buys",
     delete_token_offer(offer(sell=False)),
     (True, ("ownerDir", "nft_buys"), -1, True))
case("delete_nft_dir_fail_after_owner_dir_removed",
     delete_token_offer(offer(), nft_dir_ok=False),
     (False, ("ownerDir",), 0, False))
case("delete_success_owner_count_minus_one_erased",
     delete_token_offer(offer())[2:], (-1, True))

def main():
    results = [{"case": n, "detail": "ok" if g == w else
                f"got {g!r} want {w!r}", "pass": g == w}
               for n, g, w in CASES]
    passed = sum(r["pass"] for r in results)
    digest = hashlib.sha256(json.dumps(
        results, sort_keys=True, separators=(",", ":")).encode()).hexdigest()
    out = {"pin": PIN, "passed": passed, "total": len(results),
           "overall_pass": passed == len(results), "digest": digest,
           "cases": results}
    json.dump(out, sys.stdout, indent=2, sort_keys=True)
    print()
    print(f"HARNESS {'PASS' if out['overall_pass'] else 'FAIL'}: "
          f"{passed}/{len(results)} cases passed", file=sys.stderr)
    print(f"digest: {digest}", file=sys.stderr)
    return 0 if out["overall_pass"] else 1

if __name__ == "__main__":
    sys.exit(main())
