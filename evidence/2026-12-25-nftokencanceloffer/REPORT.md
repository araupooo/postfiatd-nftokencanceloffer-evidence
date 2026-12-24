# Postfiatd NFTokenCancelOffer evidence pack

Pinned postfiatd `0085a1ff885d6a446369cf73a4430f75af22be55`. [FAKTA] Every source claim below
was read at that commit in a local checkout and cited by
file and line. [ANALISIS] The harness is a synthetic branch
model of those citations; it does not execute postfiatd.
[ESTIMASI] No live-network quantities are estimated.

Paths: transactors `src/xrpld/app/tx/detail/`, protocol
`include/xrpl/protocol/`. NFTokenCancelOffer.cpp/.h,
NFTokenUtils.cpp, and Transactor.h are transactor-detail
files unless pathed.

## A1. Transactor, format, flags, feature gate

[FAKTA] `ttNFTOKEN_CANCEL_OFFER` is transaction type 28,
delegatable, gated on `featureNonFungibleTokensV1`, with a
single required field `sfNFTokenOffers`
(`include/xrpl/protocol/detail/transactions.macro:378-388`).
The class derives from `Transactor`, uses a `Normal`
consequences factory, and declares `getFlagsMask`,
`preflight`, `preclaim`, and `doApply`, with no other
helpers (`NFTokenCancelOffer.h:27-46`).
[FAKTA] The gate runs before the transactor's own
preflight: `invokePreflight` returns `temDISABLED` when the
transaction type's feature is not enabled, then when
`checkExtraFeatures` fails, then flag-mask preflight, then
`T::preflight` (`Transactor.h:412-431`).
NFTokenCancelOffer declares no `checkExtraFeatures`
override (`NFTokenCancelOffer.h:27-46`), so the base
implementation returning `true` applies
(`Transactor.h:375-379`); the macro feature is therefore
the only feature gate at preflight entry, and it is
declared supported as obsolete
(`include/xrpl/protocol/detail/features.macro:141`); that
declaration alone does not establish enablement on any
live network.
[FAKTA] Flags are universal-only: `getFlagsMask` returns
`tfNFTokenCancelOfferMask` (`NFTokenCancelOffer.cpp:30-35`),
which is `~tfUniversal`
(`include/xrpl/protocol/TxFlags.h:234-235`), and
`tfUniversal` is `tfFullyCanonicalSig | tfInnerBatchTxn`
(`TxFlags.h:60-63`). Any other flag bit is rejected by
flag-mask preflight before `T::preflight`
(`Transactor.h:425-428`), and the feature gate precedes
even that (`Transactor.h:419-423`).
[FAKTA] `sfNFTokenOffers` is a VECTOR256 field, number 4
(`include/xrpl/protocol/detail/sfields.macro:355`). No
`calculateBaseFee` override is declared
(`NFTokenCancelOffer.h:27-46`), so no owner-reserve base
fee is added by this transactor.

## A2. Offer ledger object

[FAKTA] An offer is `ltNFTOKEN_OFFER` (0x0037) with
required `sfOwner`, `sfNFTokenID`, `sfAmount`,
`sfOwnerNode`, `sfNFTokenOfferNode`, `sfPreviousTxnID`,
`sfPreviousTxnLgrSeq`, and optional `sfDestination`,
`sfExpiration`
(`include/xrpl/protocol/detail/ledger_entries.macro:45-55`).
Only `sfOwner`, `sfDestination`, and `sfExpiration` are
consulted by preclaim (A4); the amount, token ID, and
sell/buy flag are not.
[FAKTA] Sell versus buy is the `lsfSellNFToken` ledger
flag, 0x00000001 (`include/xrpl/protocol/LedgerFormats.h:180`).
Cancellation permission does not depend on it (A4); it
only selects which NFT directory the offer is removed
from at apply (A5).
[FAKTA] Preclaim reads each ID through `keylet::child(id)`
(`NFTokenCancelOffer.cpp:62`; declared at
`include/xrpl/protocol/Indexes.h:66`), which can return a
non-offer entry, hence the explicit type check in A4.
Apply instead peeks `keylet::nftoffer(id)`
(`NFTokenCancelOffer.cpp:101`), the typed keylet
`{ltNFTOKEN_OFFER, offer}` (`Indexes.h:266-270`).

## A3. Preflight: list size and duplicates

[FAKTA] An empty `sfNFTokenOffers` list, or one with more
than `maxTokenOfferCancelCount` entries, is
`temMALFORMED` (`NFTokenCancelOffer.cpp:40-42`).
`maxTokenOfferCancelCount` is 500, "the maximum number of
token offers that can be canceled at once"
(`include/xrpl/protocol/Protocol.h:71-72`), so exactly 500
IDs pass the size check and 501 fail it.
[FAKTA] Duplicates are disallowed "in order to prevent
unnecessarily overlarge transactions": the IDs are copied,
sorted, and any adjacent equal pair after sorting is
`temMALFORMED` (`NFTokenCancelOffer.cpp:44-49`). Sorting
first means duplicates are caught wherever they sit in
the submitted order, and an unsorted list of unique IDs
passes. Otherwise preflight returns `tesSUCCESS`
(`NFTokenCancelOffer.cpp:51`). Preflight checks nothing
about whether the named offers exist or who may cancel
them; that is preclaim (A4). [ANALISIS] The size check
runs before the duplicate check, but both return
`temMALFORMED`, so a 501-entry list with duplicates is
indistinguishable from either violation alone.

## A4. Preclaim: who may cancel

[FAKTA] Preclaim scans the IDs in submitted order with
`std::find_if` and fails on the first ID whose predicate
is true (`NFTokenCancelOffer.cpp:57-91`); if none is true
it returns `tesSUCCESS` (`NFTokenCancelOffer.cpp:93`),
and a true predicate yields `tecNO_PERMISSION`
(`NFTokenCancelOffer.cpp:90-91`). Per ID, in source order:
[FAKTA] An ID not in the ledger is not a failure: "we
assume the offer was consumed before we got here"
(`NFTokenCancelOffer.cpp:64-68`). Cancelling only missing
offers therefore succeeds at preclaim.
[FAKTA] An ID that is in the ledger but is not an
`ltNFTOKEN_OFFER` is a failure (`NFTokenCancelOffer.cpp:70-73`).
This type check runs before the expiry, owner, and
destination checks, so neither expiry nor ownership of
that other entry rescues it.
[FAKTA] Anyone may cancel an expired offer
(`NFTokenCancelOffer.cpp:75-77`). Expiry is
`hasExpired(view, sfExpiration)`: true only when an
expiration is present and the parent ledger close time is
greater than or equal to it
(`src/libxrpl/ledger/View.cpp:174-181`; declared at
`include/xrpl/ledger/View.h:75`). No expiration, or a
future expiration, is not expired; expiration exactly
equal to the parent close time is expired.
[FAKTA] The offer owner (`sfOwner`) may always cancel
(`NFTokenCancelOffer.cpp:79-81`), and the recipient
(`sfDestination`, when present) may always cancel
(`NFTokenCancelOffer.cpp:83-85`). [ANALISIS] So the three
permitted cancellers of an unexpired offer are its owner
and its named destination; everyone else may cancel only
once it has expired, and a stranger naming one unexpired
third-party offer fails the whole transaction even if
every other listed offer is theirs, missing, or expired.

## A5. Apply: deletion loop and deleteTokenOffer

[FAKTA] `doApply` iterates `sfNFTokenOffers` in submitted
order, peeks each offer, and deletes it with
`nft::deleteTokenOffer`; a missing offer is skipped, and
a failed deletion logs fatal and returns `tefBAD_LEDGER`
immediately (`NFTokenCancelOffer.cpp:96-113`). Earlier
deletions in the same loop have already happened when a
later one fails; the transactor contains no rollback
wrapper, so atomicity rests on the surrounding apply
machinery, which is out of scope here. If every listed
offer is missing or deleted, apply returns `tesSUCCESS`
(`NFTokenCancelOffer.cpp:112`): cancelling nothing is a
successful no-op at apply as well as preclaim.
[FAKTA] `deleteTokenOffer` (`NFTokenUtils.cpp:681-713`,
declared at `NFTokenUtils.h:96`) returns false for a
non-`ltNFTOKEN_OFFER` entry (684-685). It removes the
offer from the owner's directory first (689-694), then
from the NFT's sell directory (`keylet::nft_sells`) if
the `tfSellNFToken` flag (0x00000001,
`TxFlags.h:230`) is set, else the buy directory
(`keylet::nft_buys`) (698-703). Either removal failing
returns false; if the second fails, the owner-directory
removal has already taken effect within the call. On
success it decrements the owner's owner count by one
(705-709) and erases the offer entry (711-712).

## A6. Result codes and negative cases

[FAKTA] Malformed-class (gate/preflight): `temDISABLED`
(feature gate), `temINVALID_FLAG` (non-universal flag),
`temMALFORMED` (empty list, more than 500 IDs, or
duplicate IDs) (A1, A3; `temMALFORMED` = -299 at
`include/xrpl/protocol/TER.h:87`, `temINVALID_FLAG` and
`temDISABLED` at `TER.h:111,114`).
[FAKTA] Claim-class: `tecNO_PERMISSION` = 139
(`TER.h:305`) for a non-offer ID or an unexpired offer
the submitter neither owns nor is the destination of
(A4). Failure-class: `tefBAD_LEDGER` (`TER.h:170`) when
an offer present at apply cannot be deleted (A5).
`tesSUCCESS` = 0 (`TER.h:244`) covers the all-missing
and all-permitted paths.
[ANALISIS] Negative-case summary: feature off, a
non-universal flag, an empty/oversized/duplicate ID list,
an ID pointing at a non-offer entry (even expired or
self-owned), one unexpired third-party offer among
otherwise cancellable ones, and a deletion failure
mid-list all fail at the stages cited in A1-A5. Notably
absent: there is no not-found, expired, amount, funds, or
reserve failure in this transactor, because missing and
expired offers are explicitly permitted.

## What this does not prove

- The harness is a synthetic branch model of the cited
  lines; it does not execute postfiatd, directory removal,
  owner-count adjustment, or ledger erasure, and does not
  observe a ledger. Directory-removal success/failure is
  an input, not computed.
- Whether `view().peek(keylet::nftoffer(id))` can return
  a non-offer entry that preclaim's `keylet::child` read
  would have caught is not modelled; apply is modelled
  over entries already of offer type, matching the typed
  keylet at `Indexes.h:266-270`.
- Amendment enablement (`featureNonFungibleTokensV1`) on
  any live network is not established.
- Delegation permission semantics for a delegatable
  NFTokenCancelOffer are cited at format level only, not
  modelled.
- NFTokenMint/CreateOffer/AcceptOffer/Burn, offer
  creation rules, and invariant checkers over NFToken
  state are out of scope.
