ARCHIV v9 — access control and company workspace (update patch for v8)

IMPORTANT: Before publishing these rules, verify the protected owner account.
Firebase Console > archiv-minions > Firestore > Data:
  collection config / document teamAdmin / string field email
  Set email to the exact verified Google email of your intended owner.
  This is the recovery/bootstrap owner. It cannot be changed from the website.
  If this document is missing, previously approved accounts will NOT automatically
  gain access. The Firebase project owner can correct the document in the console.
  Keep config/emailImport unchanged for the approved company source account.

1. Back up your existing Vercel project files. Extract this patch over the v8 root
   (the folder containing public/, api/, firebase.json and vercel.json).
   This patch intentionally does not replace .vercel, .env.local, vercel.json,
   firebase.json, github.py, github-callback.html or any Android asset links.
2. Publish firestore.rules in Firebase Console or run:
   firebase deploy --only firestore:rules --project archiv-minions
3. Deploy the website and Adaption proxy together:
   npx vercel --prod
   Existing Adaption and GitHub environment variables remain unchanged.
   There is a brief compatibility gap between publishing rules and deploying
   the updated frontend; deploy both in the same maintenance window.
4. Sign in as the protected owner. Go to Organization > Team Management or
   Access Control. Enter the exact approved Google email and role. This is
   an allowlist, not an emailed invitation. If the approved company Gmail/Drive/
   GitHub account differs from the owner, add it as Editor or Administrator.
5. Sign in using another approved account in an incognito browser. Choose the
   company workspace from the page banner. No data is copied automatically.

PERMISSIONS
Administrator: read own private and company knowledge; AI chat; import/analyze;
  maintain tasks and meetings; manage approved membership. Can list registered
  profile metadata, NOT another person's private documents/chats. Protected owner
  cannot be revoked or demoted in the app. Admins cannot change their own role.
Editor: same knowledge, tasks and meetings privileges, without membership admin.
Viewer: read-only private/company knowledge, search, chat, private saved chat
  history and alert read status; cannot write knowledge, tasks or meetings or
  connect company sources. Any approved editor/admin can remove shared copies.
Revoked/unapproved: cannot load data or use the hosted AI/GitHub APIs under these
  rules. Google may still authenticate the account; ARCHIV denies workspace access.
  Role checked at startup, on focus and approximately every 30s while open.
  Previously downloaded content or already granted OAuth tokens cannot be recalled.

WORKSPACES
Private uses the original users/{uid}/documents, intelligence, tasks and meetings.
Company uses workspaces/company/{documents,intelligence,tasks,meetings}.
The company library is visible to all approved accounts; there is no per-document
  or multi-organization ACL. Current uploads and imports write to the active library.
  Switch via the banner/profile menu. Switching reloads the page and resets in-memory
  source OAuth connections; existing private data remains intact.
Company chat/alert state stays private under users/{uid}/workspaceState/company.
Explicit Share selected source copies metadata (including existing embedded AI
  findings) and extracted pages, not separate analysis, tasks, meetings or chats.
Remove company copy removes its source and analysis, not private originals or
  external provider files. Already created tasks, meetings and saved chat answers
  are not erased. Do not share sensitive documents without authorization.
The company mailbox restriction for Gmail/Drive/GitHub is unchanged. Provider
  permission and approved company account are required in addition to role.

CHECKS TO RUN ON YOUR DEPLOYMENT
- Protected owner signs in and grants Viewer to a second Google account.
- Unapproved Google account sees Access pending. Direct Firebase and AI API reads
  or writes beyond its own membership lookup must be rejected.
- Editor uploads a dummy PDF in Private, then shares it. Viewer cannot see that
  PDF in their Private workspace but can read it in Company and ask AI about it.
- Viewer cannot import, create a task, save a meeting, alter roles or directly
  write company records. Check rules using Firebase Rules Playground/emulator.
- Editor can create shared tasks/meetings. Viewer refreshes to see them.
- Change viewer to Revoked. Fresh data reads and API calls should fail. The open
  client should reload on its next role check. Reactivate if desired.
- An admin cannot read another user's private library and cannot change protected
  owner membership through the client. The source connectors still require the
  approved company Google account and provider authorization.

TESTING COMPLETED IN BUILD ENVIRONMENT
JavaScript syntax checked for all eight inline scripts. Python modules compiled.
Mocked Adaption token/membership tests: owner, admin, editor, viewer permitted;
  revoked, absent, unverified, missing token and wrong provider rejected; access
  service failure rejects requests. Mocked GitHub config permission rejection.
Static rule/path checks performed. No live Firebase rules emulator, provider OAuth,
  Vercel deployment or end-to-end browser test was available here. Validate the
  rules and perform the above cross-account checks before using real company data.
Existing AI quotas and import limits still apply. No background sync or multi-org
  support is added. Access checks add Firestore reads; monitor Spark quota.
