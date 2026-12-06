ARCHIV v10 — Interactive Knowledge Graph

Apply over the v9 access-control build, not an earlier version. Back up your project first. Extract the ZIP directly into ARCHIV_online and overwrite public/index.html. Keep all existing API files, Firestore rules, Vercel settings, and environment variables. Deploy with npx vercel --prod.

Open Knowledge Graph from the web navigation or View Knowledge Graph from a saved source inspector. Search or filter by type, select nodes to inspect evidence, click related records, zoom and reset. Scroll the graph on small screens.

The graph is generated only from records already loaded in the active authorized Firestore workspace. No demo nodes, external dependencies, extra AI calls or new database writes. The app labels stored AI findings for review; dashed keyword-overlap links are lexical candidates, not verified semantic/causal relationships. The first 80 loaded sources are compared for keyword overlap; up to 100 matching nodes plus context (up to 140) are rendered at once. Search finds other loaded records.

Validation: all inline scripts passed Node syntax checks; mocked Chromium tests passed selection, filters, zoom, reset, source evidence, empty search, small viewport and role gate. Live Firebase/Vercel testing remains necessary.
