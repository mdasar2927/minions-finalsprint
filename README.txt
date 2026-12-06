# ARCHIV – Setup and Deployment Guide
## Version-specific instructions
- ARCHIV v8: Read README_V8.txt before deploying. Publish the new Firestore rules first.
- ARCHIV v7: Start with SOURCE_INBOX_REASONING_SETUP.txt and GITHUB_SETUP.txt.
- ARCHIV v4: Read ATTACHMENTS_AND_ALERTS.txt for Gmail attachments and alerts. For first-time Gmail setup, refer to EMAIL_SETUP.txt.
- ARCHIV v2: Introduces Google authentication and meeting management.
Older Gmail, Drive and PDF setup documents are included for reference. Keep a backup of your existing live project before upgrading.
## 1. Firebase Authentication
1. Open Firebase Console.
2. Select the archiv-minions project.
3. Navigate to Authentication → Get started → Sign-in method.
4. Enable Google authentication.
5. Select a support email and save.
6. Navigate to Authentication → Settings → Authorized domains.
7. Add your stable Vercel hostname without https://.
8. Add localhost if testing locally.
Popup sign-in is used, so ensure popups are allowed. Authorize preview hostnames when required.
## 2. Firestore Security Rules
1. Navigate to Firestore → Rules.
2. Copy the contents of firestore.rules.
3. Replace the old temporary public rules.
4. Click Publish.
Alternatively, deploy using:
firebase deploy --only firestore:rules --project archiv-minions


Firebase CLI and authentication are required for this command.

Important: If the Firebase project hosts unrelated applications, merge their legitimate rules instead of replacing them blindly. Firebase Hosting deployment is not required.
## 3. Vercel Deployment
Copy the following files into the existing linked Vercel project:
ARCHIV_online/
├── .vercel/
├── public/
│   └── index.html
├── api/
│   └── adaption.py
├── firestore.rules
└── vercel.json


Preserve the existing .vercel directory and ADAPTION_API_KEY production environment variable.

Deploy using:
npx vercel --prod


No new Vercel secret is required for the v2 setup. Rotate any previously exposed Adaption API key. Do not place firestore.rules inside public/.
## 4. Testing and Verification
1. Sign in using Google.
2. Verify that the users/{uid} profile appears in Firestore.
3. Upload a PDF and ask the AI a question.
4. Open Meetings & Tasks under the existing Tasks route.
5. Paste a meeting request or select an uploaded PDF.
6. Review the extracted fields and confirm.
7. Check the dashboard calendar.
8. Refresh and verify data persistence.
9. Sign in using another Google account to verify data isolation.
10. Sign out and verify the login gate.
11. Verify that a direct POST request without a token returns HTTP 401 when using a same-origin header.
## 5. Firestore Data Structure
users/
└── {uid}/
    ├── documents/
    │   └── {documentId}/
    │       └── pages/
    │           └── {pageNumber}
    └── meetings/
        └── {meetingId}


Old archivTestDocuments records are neither copied nor deleted. Users must reupload their PDFs or migrate them through a trusted administrator after identifying their respective owners.
## 6. Features and Limitations (v2)
Feature	Status
Google authentication	Supported
User data isolation	Supported
PDF uploads	Supported
AI document queries	Supported
Meeting extraction	On demand
Meeting persistence	Supported
Manual task persistence	Session only
Gmail synchronization	Not supported in v2
Google Calendar synchronization	Not supported in v2
Automatic invitations	Not supported
Timezone review	Supported
AI requests per extraction	1
Maximum meeting proposals	3
Automatic retry	Not supported
User credit quota	Not implemented
Invite restrictions	Not implemented

PDFs exceeding 12,000 extracted characters should be pasted in smaller sections for meeting extraction. Signed-in users can consume AI credits.
## 7. Final Upgrade Notes
- Read the version-specific documentation before deployment.
- Publish the latest Firestore rules before deploying v8.
- Preserve existing environment variables and project configurations.
- Test using dummy data before production use.
