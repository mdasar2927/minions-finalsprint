ARCHIV v12 — Company library repair and Knowledge Hub audit

This patch is for ARCHIV v9–v11. It replaces public/index.html and firestore.rules only. Existing APIs, Firebase configuration, Vercel settings, OAuth credentials, Android wrapper, and asset links are not replaced. Back up the project and keep the original Firestore rules before deploying.

INSTALL (Windows PowerShell, from the existing ARCHIV_online website project)
1. Extract the ZIP over the existing project root.
2. Check config/teamAdmin in the archiv-minions Firestore project still contains the correct verified Google admin email. Keep config/emailImport unchanged.
3. Publish the updated Firestore rules FIRST:
     firebase deploy --only firestore:rules --project archiv-minions
   If Firebase CLI is unavailable, use Firestore > Rules in the Firebase console, paste the entire new firestore.rules, and Publish. Do not deploy a partially copied rules file.
4. Deploy the frontend:
     npx vercel --prod
5. Sign in as an Administrator. The default workspace has been reset to Company. Open Knowledge Hub and click Consolidate all users' files. Confirm only if all legacy documents are authorized organizational records and may be read by every approved company member. The tool scans users/{uid}/documents across all users, not just the signed-in account; it does not scan credentials, chats, arbitrary unrelated database collections, or provider accounts. If the data includes genuinely private documents, cancel. Individual selective migration is not provided in this patch.
6. The report shows copied, already present, and failed sources. Incomplete originals are reported and not silently fabricated. Interrupted staged copies can be resumed by running the operation again. Existing complete company copies with the same source ID and owner are not overwritten. Originals remain intact. No AI calls are used for consolidation. Firestore reads/writes count against its quota. A large database may require retrying after quota resets. Old personal meetings/tasks/chats are not copied; per-source intelligence is copied for newly migrated sources.
7. Sign in as another approved editor or viewer, open Company Knowledge Hub and click Refresh from Firestore. Verify a file from each uploader appears. Open a source, read its saved text and its Connected files, use the graph and ask a cross-file question. All these features operate on the same shared company collection.
8. All new uploads and imports go to the company collection. My legacy files is read-only, accessible to its original owner; administrators can read legacy knowledge for migration. Unapproved and revoked accounts cannot read company records. Editors and viewers cannot enumerate other user libraries. Existing company role and approved-mailbox checks remain. Chat histories remain separate and personal.

FIXES
- Hub cards, search, type filter, table view, detail and graph actions rebuilt using defensive normalization of real database records. Old conflict record schema no longer crashes the confidence helper. No demo confidence displayed in the Hub.
- Server-fetched metadata for all completed company sources is used for retrieval, instead of the previous 301-record cap. AI still selects up to 12 relevant sources and limits excerpts; the graph still has a display/relationship comparison cap. Full text is fetched for selected sources, not every source on every request.
- Pending migration records are excluded from normal UI and AI retrieval until completed; migration reports missing pages. Company metadata is still readable by approved users under the existing company read policy. Migration stages source metadata before writing pages in small batches.
- Rules intentionally deny new legacy document/page writes. Existing company writes remain available to approved editors/admins. Only admin can stage legacy copies, and copied metadata/pages must match the originals except the documented migration fields. The original owner UID is retained. Collision IDs are deterministic hashes of original user ID and source ID.

TESTS PERFORMED
- All inline JS syntax checks; existing Python API compilation.
- Mocked Chromium with real frontend renderers: all 20 routes rendered, including Hub, search, graph, decisions, conflicts, meetings, tasks, alerts, reports, RBAC. Hub search/reset/table switch and source inspector checked with missing metadata and extracted conflicts. Tested viewer UI guard.
- Mocked migration with two different owners and colliding source ID: copied a distinct source, skipped existing copy, reported a missing-page original, repeated migration without duplicate copies, rejected viewer migration. No production database access or emulator validation of Firestore rules was available. Browser navigation to test hostname was blocked, so mocked tests ran using set_content. No live Firebase, Vercel, OAuth, or Adaption integration test was performed. Deploy rules and follow step 7 before relying on this update.
