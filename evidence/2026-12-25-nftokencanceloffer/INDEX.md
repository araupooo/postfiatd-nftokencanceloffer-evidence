# Claim index — NFTokenCancelOffer

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`.
Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenCancelOffer.cpp/.h,
NFTokenUtils.cpp, and Transactor.h are transactor-detail
files unless pathed. View.cpp is `src/libxrpl/ledger/`.

| Claim | Citation; harness case | Expected | Status |
|---|---|---|---|
| ttNFTOKEN_CANCEL_OFFER=28 delegatable, sfNFTokenOffers required (A1) | transactions.macro:378-388; tx_format_type28_delegatable_required_offers | format | verified |
| Universal-only flags (A1) | NFTokenCancelOffer.cpp:30-35; TxFlags.h:60-63,234-235; flags_universal_only_mask | temINVALID_FLAG | verified |
| featureNonFungibleTokensV1 off (A1) | transactions.macro:384; Transactor.h:419-420; feature_nft_v1_off_disabled | temDISABLED | verified |
| Feature gate precedes flag mask (A1) | Transactor.h:419-428; feature_gate_before_flag_mask | temDISABLED | verified |
| Empty offer list (A3) | NFTokenCancelOffer.cpp:40-42; preflight_empty_list_malformed | temMALFORMED | verified |
| Single ID (A3) | NFTokenCancelOffer.cpp:40-51; preflight_single_id_ok | tesSUCCESS | verified |
| Exactly 500 IDs (A3) | NFTokenCancelOffer.cpp:40-42; Protocol.h:71-72; preflight_max_500_ids_ok | tesSUCCESS | verified |
| 501 IDs (A3) | NFTokenCancelOffer.cpp:40-42; Protocol.h:71-72; preflight_501_ids_malformed | temMALFORMED | verified |
| Adjacent duplicate IDs (A3) | NFTokenCancelOffer.cpp:46-49; preflight_adjacent_duplicate_malformed | temMALFORMED | verified |
| Non-adjacent duplicate, caught after sort (A3) | NFTokenCancelOffer.cpp:44-49; preflight_nonadjacent_duplicate_sorted_malformed | temMALFORMED | verified |
| Unsorted unique IDs (A3) | NFTokenCancelOffer.cpp:46-51; preflight_unsorted_unique_ok | tesSUCCESS | verified |
| 500 IDs with a duplicate (A3) | NFTokenCancelOffer.cpp:40-49; preflight_500_with_duplicate_malformed | temMALFORMED | verified |
| 501 IDs with a duplicate (A3) | NFTokenCancelOffer.cpp:40-49; preflight_501_with_duplicate_malformed | temMALFORMED | verified |
| ltNFTOKEN_OFFER fields (A2) | ledger_entries.macro:45-55; lt_nftoken_offer_fields | object | verified |
| Cancel cap 500, lsfSellNFToken=1 (A2-A3) | Protocol.h:71-72; LedgerFormats.h:180; field_and_cap_constants | 500/1 | verified |
| No expiration never expires (A4) | View.cpp:174-181; has_expired_no_expiration | False | verified |
| Future expiration not expired (A4) | View.cpp:174-181; has_expired_future_expiration | False | verified |
| Expiration equal to parent close is expired (A4) | View.cpp:180; has_expired_equal_boundary | True | verified |
| Past expiration expired (A4) | View.cpp:174-181; has_expired_past_expiration | True | verified |
| Missing offer assumed consumed (A4) | NFTokenCancelOffer.cpp:64-68; preclaim_missing_offer_ok | tesSUCCESS | verified |
| All offers missing (A4) | NFTokenCancelOffer.cpp:64-68,93; preclaim_all_missing_ok | tesSUCCESS | verified |
| Non-offer entry, stranger (A4) | NFTokenCancelOffer.cpp:70-73,90-91; preclaim_wrong_type_stranger_no_permission | tecNO_PERMISSION | verified |
| Non-offer entry expired: type check first (A4) | NFTokenCancelOffer.cpp:70-77; preclaim_wrong_type_expired_still_no_permission | tecNO_PERMISSION | verified |
| Non-offer entry self-owned: type check first (A4) | NFTokenCancelOffer.cpp:70-81; preclaim_wrong_type_owner_still_no_permission | tecNO_PERMISSION | verified |
| Expired offer, anyone may cancel (A4) | NFTokenCancelOffer.cpp:75-77; preclaim_expired_stranger_ok | tesSUCCESS | verified |
| Expired offer, destination is another (A4) | NFTokenCancelOffer.cpp:75-85; preclaim_expired_destination_other_stranger_ok | tesSUCCESS | verified |
| Unexpired offer, owner cancels (A4) | NFTokenCancelOffer.cpp:79-81; preclaim_unexpired_owner_ok | tesSUCCESS | verified |
| No-expiration offer, owner cancels (A4) | NFTokenCancelOffer.cpp:76-81; preclaim_no_expiration_owner_ok | tesSUCCESS | verified |
| Unexpired offer, destination cancels (A4) | NFTokenCancelOffer.cpp:83-85; preclaim_unexpired_destination_ok | tesSUCCESS | verified |
| Unexpired offer, stranger, no destination (A4) | NFTokenCancelOffer.cpp:76-91; preclaim_unexpired_stranger_no_destination_no_permission | tecNO_PERMISSION | verified |
| Unexpired offer, stranger, destination is another (A4) | NFTokenCancelOffer.cpp:83-91; preclaim_unexpired_stranger_destination_other_no_permission | tecNO_PERMISSION | verified |
| Future expiration, stranger (A4) | NFTokenCancelOffer.cpp:76-91; View.cpp:180; preclaim_future_expiration_stranger_no_permission | tecNO_PERMISSION | verified |
| Mixed missing/own/expired list (A4) | NFTokenCancelOffer.cpp:64-93; preclaim_mixed_missing_owner_expired_ok | tesSUCCESS | verified |
| One third-party offer among own (A4) | NFTokenCancelOffer.cpp:61-91; preclaim_one_stranger_among_ok_no_permission | tecNO_PERMISSION | verified |
| First bad ID stops the scan (A4) | NFTokenCancelOffer.cpp:61-91; preclaim_first_bad_index_reported | tecNO_PERMISSION at 1 | verified |
| Owner cancels sell and buy offers alike (A4) | NFTokenCancelOffer.cpp:79-81; preclaim_owner_cancels_sell_and_buy_offers | tesSUCCESS | verified |
| Apply deletes a present offer (A5) | NFTokenCancelOffer.cpp:99-112; doapply_single_delete_ok | tesSUCCESS | verified |
| Apply skips a missing offer (A5) | NFTokenCancelOffer.cpp:101; doapply_missing_skipped_ok | tesSUCCESS | verified |
| Apply all missing is a no-op success (A5) | NFTokenCancelOffer.cpp:99-112; doapply_all_missing_no_deletions_ok | tesSUCCESS | verified |
| Apply deletes in submitted order (A5) | NFTokenCancelOffer.cpp:99-103; doapply_multiple_deletes_in_order | b,a,c | verified |
| Delete failure on first offer (A5) | NFTokenCancelOffer.cpp:101-108; doapply_delete_fail_first_bad_ledger | tefBAD_LEDGER | verified |
| Delete failure after an earlier deletion (A5) | NFTokenCancelOffer.cpp:99-108; doapply_delete_fail_second_keeps_first_deleted | tefBAD_LEDGER | verified |
| Missing offer between deletions (A5) | NFTokenCancelOffer.cpp:99-112; doapply_missing_between_deletes_ok | tesSUCCESS | verified |
| deleteTokenOffer rejects non-offer (A5) | NFTokenUtils.cpp:684-685; delete_wrong_type_false_no_dirs | False | verified |
| Owner-directory removal failure (A5) | NFTokenUtils.cpp:689-694; delete_owner_dir_fail_false | False | verified |
| Sell offer removed from nft_sells (A5) | NFTokenUtils.cpp:698-703; TxFlags.h:230; delete_sell_offer_uses_nft_sells | nft_sells | verified |
| Buy offer removed from nft_buys (A5) | NFTokenUtils.cpp:698-703; delete_buy_offer_uses_nft_buys | nft_buys | verified |
| NFT-directory failure after owner-dir removal (A5) | NFTokenUtils.cpp:689-703; delete_nft_dir_fail_after_owner_dir_removed | False, partial | verified |
| Successful delete: owner count -1, erased (A5) | NFTokenUtils.cpp:705-712; delete_success_owner_count_minus_one_erased | -1/erased | verified |
