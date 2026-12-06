ARCHIV v13 — intelligence analysis and display repair

Requires the v12 company library update already deployed. This package updates public/index.html only; retain the existing API, Firestore rules, Vercel configuration, and environment settings. No database deletion or re-upload is required.

1. Extract the ZIP over the existing ARCHIV website directory.
2. Run npx vercel --prod from the website project directory.
3. Hard refresh the deployed site. Sign in as an approved administrator/editor in Company workspace.
4. Open Knowledge Hub or Memory Timeline, select a saved source in AI knowledge analysis, then click Analyze source. Wait for the inline status. The saved count by category appears after completion. Open Decisions, Conflicts, Forgotten Knowledge, Issues & Tasks, or Timeline. The same saved findings power all those pages. Refresh from Firestore to see another member's latest saved findings.
5. New PDF uploads enable analysis and meeting extraction by default (one additional AI request per upload). Uncheck the box to index only. Meeting drafts need confirmation before being saved.

Changes: source-specific compact JSON parser, explicit error and progress states, retained source selection, per-category counts, no destructive overwrite on empty or partially invalid re-analysis of sources with previous findings, invalid legacy rows filtered, separately labeled import and actual event dates, undated findings visible, direct inspector analysis with inline status, and same analysis panel in Knowledge Hub. Read-only access remains enforced; no new permissions. All writes use existing company intelligence rules.

Analysis limits: one inference request per source, at most 6 suggested items, 28,000 characters of source evidence. Exact quotes are checked against the selected text, not independent verification of the interpretation. No made-up results when there are no supported findings. A source with a conflicting instruction must explicitly contain the relevant conflict/supersession evidence; automatic cross-document contradiction detection is not added. Use the existing connected-source AI chat for comparisons across separate files. Existing documents without AI findings must be analyzed once; no extra charges for rendering or refresh. No background analysis or automatic retries.

Tested in headless Chromium with mocked auth, Firestore writes, and AI output: source selection, button click, result persistence, five finding categories, timeline undated records, all 20 render functions with mock data, invalid JSON, empty re-analysis preservation, viewer read-only UI. JS syntax checked. No live Firebase, Adaption or OAuth credentials used; live rules and provider output still need verification.
