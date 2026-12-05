ARCHIV v8 — Firestore-backed intelligence and GitHub files

Deploy into your existing Vercel-linked project. Keep .vercel, .env.local and .git.
1. Extract this ZIP over the existing ARCHIV_online directory, not a nested folder.
2. IMPORTANT: publish the included firestore.rules first, or new reads at login will be denied.
   firebase deploy --only firestore:rules --project archiv-minions
   Alternatively copy firestore.rules into the Firestore Rules console and publish.
3. npx vercel --prod
4. Sign in again. Existing Vercel keys and Firebase Google/OAuth settings are retained.

Optional team directory: in Firestore console create config/teamAdmin with field email (string),
set to the verified Google email of the intended directory administrator. Ordinary users see their
own saved profile; only the admin can list up to 100 user profiles. No access to other users' docs.
This is not organization-wide RBAC, invitations or shared knowledge. Existing config/emailImport remains unchanged.

New source intelligence:
- Direct PDFs: tick the analysis checkbox when uploading. One additional reasoning request extracts
  decisions, issues, tasks, historical lessons, explicit conflicts, dated events and meeting drafts.
- Gmail, Drive and GitHub import automatically request structured findings in the existing analysis call.
- For existing documents use Analyze source on the Intelligence pages or the Knowledge Hub inspector.
- Review and confirm meetings in Meetings & Tasks; create saved tasks from task suggestions in Issues & Tasks.
- The task status, confirmed meetings, chat (last 30 messages/thread, latest 30 threads loaded),
  alert review state (last 1000 entries), and source analysis records are persisted in Firestore.
- Meeting drafts and connected-source OAuth tokens remain session-only. UI accessibility preference remains local.
- The new views use saved records, not seeded sample data. Old shared test collection stays denied and is not deleted.
- Source inbox still polls while open; no automatic background processing.

GitHub: PDF and PNG/JPG/JPEG binary files up to 2 MiB, eight PDF pages max, plus CSV/Markdown/TXT and selected
source-code extensions (up to 150 KB file size, 60,000 extracted characters). All read-only. File listings
capped at 100 and scan batch remains capped. No new GitHub app permissions or Vercel variables.
Do not import confidential code, credentials or personal data. Filename exclusions cannot guarantee secret detection.

Reasoning: existing Gemma 4 31B default (or already configured ADAPTION_REASONING_MODEL) for chat and structured
analysis, 8 retrieved sources and up to 32,000 evidence characters, 1,600 output tokens for chat. Imported source
analysis uses a single reasoning call on limited excerpts (10,000 chars; explicit Analyze source uses 28,000).
Search ranks up to 301 stored metadata records, then reads selected saved pages. No embeddings or semantic index.
AI items without a matching verbatim normalized source quote are rejected. A matching quote does not prove the
interpretation correct. No automated cross-document conflict adjudication. Historical overlap and relationships
are lexical candidates, not verified causal links. No fabricated confidence percentages.

Validation: JavaScript syntax and Python compilation, mocked GitHub PDF retrieval + blob fallback, path/format
checks and AI quote validation passed. Browser integration was attempted but the runtime blocked navigation;
live Firebase rules, Google/GitHub OAuth, Adaption calls and UI workflows remain to be tested after deploy.
