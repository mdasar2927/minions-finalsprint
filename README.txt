ARCHIV v7 — Start with SOURCE_INBOX_REASONING_SETUP.txt and GITHUB_SETUP.txt.
Older Gmail/Drive/PDF setup documents are included for reference.

ARCHIV v4 — Gmail attachments and alerts
For this update, read ATTACHMENTS_AND_ALERTS.txt first. For first-time Gmail setup, see EMAIL_SETUP.txt.

ARCHIV v2 — Google authentication and meetings
Built from the previously delivered ARCHIV_online.zip; keep a backup of your live project.

1. Firebase console > archiv-minions > Authentication > Get started > Sign-in method > Google > Enable. Select a support email, save.
2. Authentication > Settings > Authorized domains > Add domain. Enter your stable Vercel hostname (no https://). Add localhost if testing locally. Popup sign-in is used; allow popups. For previews, authorize their actual hostnames as needed.
3. Firestore > Rules: copy firestore.rules, replace old temporary public rules and Publish. This denies old shared demo data. If this project also hosts unrelated apps, merge their legitimate rules instead of replacing them blindly; never leave a broad public allow. Alternatively run firebase deploy --only firestore:rules --project archiv-minions from this folder (firebase-tools and login required). No Firebase Hosting deployment needed.
4. Copy public/index.html, api/adaption.py and vercel.json into the existing linked Vercel project; keep its .vercel directory and existing ADAPTION_API_KEY production variable. No new Vercel secret required. Keep firestore.rules for reference; do not put it in public/. Run npx vercel --prod. Rotate any previously exposed Adaption key.
5. Sign in. users/{uid} profile appears in Firestore. Upload a PDF, ask AI a question, open Meetings & Tasks (under the existing Tasks route), paste a meeting request or choose an uploaded PDF. Review extracted fields, confirm, check dashboard calendar, refresh and confirm persistence. Use a second Google account to check isolation and sign out to check the login gate. Direct POST without token should return 401 (with a same-origin header).

DATA: users/{uid}/documents/{documentId}/pages/{pageNumber}; users/{uid}/meetings/{meetingId}. Old archivTestDocuments records are not copied or deleted. Reupload your own PDFs or migrate via a trusted admin after choosing each owner. Other original prototype pages remain demos. Manual tasks are session-only, meeting records persist. Meeting extraction is on demand, with an opt-in checkbox on PDF upload; no Gmail/Google Calendar sync or invitations. Timezone is reviewable and dates are stored as entered. One AI request per extraction, up to 3 proposals. No auto-retry. PDFs over 12000 extracted chars should be pasted in sections for meeting extraction. Signed-in users can consume credits; no quota or invite restriction yet. No live deployment or Firebase rule emulator test was performed here. Test with dummy data first.

V8 upgrade: read README_V8.txt before deploying. Publish new Firestore rules FIRST.
