# ACR · Architectural Concepts & References

Browsable collection of original architectural environment studies and related map-making work. Every artwork receives a permanent public archive ID, with original image bytes preserved, exact SHA-256, native pixel dimensions and descriptive catalogue metadata.

- [Browse the gallery](https://techrote.github.io/acrmaps/) with search, category/tag/batch/stage filters, thumbnail sizing, original-resolution viewing and keyboard navigation.
- [Local gallery](index.html) also works directly from a checkout, without a server.
- [Catalogue](catalogue.json) is the canonical machine-readable index.
- [Original PNGs](art/) retain their source bytes. [WebP thumbnails](thumbs/) are derived only for browsing.
- [Prompt receipts](prompts/) preserve recovered generation and repair text; reference images are linked by public archive ID. Original references without recovered prompts are explicitly marked as such.
- [Map work](maps/) contains summaries and links to authored map deliverables when available. Commissioned does not mean implemented; no fictional native-evaluator proof.

## Keeping it current

Assign the next unused permanent ID (ACR-0001, etc.; IDs are never recycled); copy the native PNG unchanged to art/ID.png, produce an appropriately sized WebP at thumbs/ID.webp (640px maximum long edge; original pixels are never replaced), add an entry to catalogue.json with native dimensions, size, SHA-256 and descriptive metadata, and if available preserve the actual prompt in prompts/ID.json. Use existing entries as schema examples. Map source / receipts / images belong in maps/ID/; update the entry's stage and work links to actual relative files as milestones land. Keep other map workers' paths intact.

    python3 scripts/validate_catalogue.py --sync
    python3 scripts/validate_catalogue.py

No game-engine builds, GPU runners, API credentials or private Library IDs are required to validate this archive.
