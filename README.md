# Hiran M portfolio

Static HTML, CSS and JavaScript. Open index.html directly or preview the Firebase output from the project root.

```sh
python3 build.py
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Visit http://127.0.0.1:8000/. Python uses only its standard library. No application server, database, external fonts or client framework is required.

## Editing and publication

- Edit projects.json for the five engineering categories. Each work field summarizes confirmed contributions. The challenge field explains the design problem separately. Shared tags belong on the category, and app-specific tags belong on the app. The renderer combines them without duplicates.
- Each category has an apps list. Use hidden on an app to omit its name, links, individual tags and contribution to the related app count. Empty categories are omitted. Review permission to identify each app before publishing, especially for subcontracted work.
- Edit source/home.html for the overview and career-wide app count, source/phone.html for the original map and audio illustration, source/layout.html for navigation and source/profile.html for experience and contact.
- Run `python3 build.py` to regenerate index.html and dist. Publish only dist. The source archive holds the former case studies, résumé and store artwork for local reference. Keep it out of public repositories and hosting.

## Firebase Hosting

Select a Spark project with the Firebase CLI. The hosting predeploy hook runs the build and Firebase publishes dist. Use the default free web.app address shown by the CLI after deployment.

```sh
firebase login --reauth
firebase use --add
firebase deploy --only hosting
```

## Local verification

Chrome viewport checks covered the single-page layout at 320, 390, 720, 768, 1024 and 1440 CSS pixels. Also checked sticky navigation, store links, keyboard navigation, filtering, system theme changes, saved preferences and reduced motion. Repeat Lighthouse after deployment and content changes.

## Security and privacy

Only the four files in `dist` are intended for public hosting. The site has no login, backend, form processing, database or external runtime libraries. The only browser storage the app writes is the theme preference. The contact email and all published app associations are public, including links inside collapsed panels. Use `hidden: true` for work that cannot be disclosed. Keep the source archive and raw project data off public hosts and out of public source repositories.

Run `python3 test_security.py` from the project root for isolated build and policy checks. Run `python3 build.py` before serving locally. A failed build can leave the previous preview in place. Firebase's predeploy hook rebuilds the output before publishing.

The Firebase configuration restricts scripts, styles and images, blocks framing and form submissions, suppresses referrer information, and disables unneeded device permissions. The small inline theme initializer runs before paint. If it changes, review the diff before copying the new hash printed by the build into the script-src directive in firebase.json. Keep the rest of the policy intact.

Python's local preview does not apply Firebase HTTP headers. Test with `firebase emulators:start --only hosting --project demo-hiran-portfolio` and check the URL printed by the CLI. After deployment, check the HTTPS response for Content-Security-Policy, X-Content-Type-Options, X-Frame-Options, Referrer-Policy and Permissions-Policy. Confirm that theme switching, filters, motion controls and store links still work. Review access to the Firebase project separately and enable two-step verification for accounts that can deploy.

Configuration references include [Firebase Hosting headers](https://firebase.google.com/docs/hosting/full-config#headers), [MDN on CSP](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP) and [OWASP HTTP headers](https://cheatsheetseries.owasp.org/cheatsheets/HTTP_Headers_Cheat_Sheet.html).
