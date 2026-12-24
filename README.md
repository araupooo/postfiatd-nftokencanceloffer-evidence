# Postfiatd NFTokenCancelOffer evidence pack

NFTokenCancelOffer transactor rules at a pinned commit:
transaction format and featureNonFungibleTokensV1 gate,
universal-only flags, ltNFTOKEN_OFFER ledger object,
preflight offer-list size cap (500) and duplicate-ID
rejection, preclaim cancellation permission (missing
offers assumed consumed, non-offer entries rejected,
anyone may cancel once expired, owner and named
destination may always cancel), apply deletion loop with
tefBAD_LEDGER on deletion failure, deleteTokenOffer
directory removal and owner-count decrement, and result
codes.
Evidence: `evidence/2026-12-25-nftokencanceloffer/`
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
