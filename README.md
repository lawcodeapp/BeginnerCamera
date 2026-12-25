# Beginner Cam website

Plain HTML, CSS and JavaScript on GitHub Pages. Its job is to get people to download the app: every page has store buttons, phones see only their own store, and computers get a QR code.

## Change something

Most pages are built from `src/`. Edit there, then run:

```bash
python3 tools/build.py      # writes the .html pages, sitemap.xml and llms.txt
```

```
src/site.json       release switches, "updated" date, App Store provider token
src/pages/          home, course hub, about, download, support, privacy, terms, 404
src/lessons/        one file per lesson (order: src/data/course.json)
src/data/           guides, looks and scenes from the app (tools/sync_app.py), photo alt texts
css/site.css, js/site.js     the current design
css/style.css, js/main.js, assets/guides/, assets/screens/   the old design, no longer used; safe to delete
tools/images.py     photos, looks, screens and share images from the app repo (needs pillow)
tools/indexnow.py   tells Bing and other engines about changed pages, after a push
```

Change `updated` in `src/site.json` only when the text really changed: Google compares it.

## When version 2.0 is live

In `src/site.json` set `android_2_live` to `true` once 2.0 is on Google Play, and `ios_2_live` once it is on the App Store. Then build and push. The "Coming in version 2.0" heading changes with each switch, and the guide, photo and look counts change when both are on, so the site never promises something a visitor can't install.

## See which pages bring downloads

Store links carry the page's name (`web-home`, `web-rule-of-thirds-iphone`...), never anything about a person. Google Play shows them in Play Console under acquisition reports. The App Store shows them in App Store Connect > Analytics > Acquisition > Campaigns, once a campaign has five first-time downloads. `app_store_pt` in `src/site.json` is the provider token (`pt`) Apple needs for this; it is the same for every campaign. `/tt`, `/ig` and the other short links keep their own codes, and the QR code uses `qr`.

## Address

The site lives at `beginnercam.com` (the `CNAME` file); `www.beginnercam.com` redirects there. Canonical links, Open Graph, the sitemap and robots.txt all use `https://beginnercam.com`, so Google never sees a canonical URL that redirects (that confuses the search result, including its favicon). The app already links to `https://beginnercam.com/privacy.html`; its Terms of Use open Apple's Standard EULA, and Support opens an email to sopheareachte@gmail.com. The support page is at `https://beginnercam.com/support`; use it as the App Store Support URL.

## Also replace

- **Store badges.** The buttons are styled to look like the store badges. Apple and Google ask you to use their official artwork, so swap them in before launch: Apple's badge from <https://developer.apple.com/app-store/marketing/guidelines/> (App Store marketing tools) and Google's from <https://play.google.com/intl/en_us/badges/>.
- **Logo.** The golden ratio camera icon: `assets/icon.webp` (256px, rounded corners baked in) on the page, `assets/icon-192.png` / `icon-512.png` in the web manifest and `apple-touch-icon.png` (180px, square; iOS rounds it). The favicon is the separate golden spiral emblem on a navy circle: `favicon.ico` (16/32/48px) and `assets/favicon-96.png`, with the gold lines thickened at small sizes so they stay visible.
- **Screenshots.** `assets/app/` is made by `tools/images.py` from the app repo. The footer and About page say the example photos were not taken with the app; keep that line.
- **Privacy policy and terms.** Final for the app as of October 22, 2026 (no account, nothing uploaded, RevenueCat for purchases, local notifications, offer times in Keychain and iCloud). Update them whenever the app starts handling data differently (for example analytics or v2 ads), and keep them in step with the App Store privacy labels.

## Host on GitHub Pages

1. Create a new repository and put the **contents** of this folder at its root (so `index.html` is at the top level).
2. Push to the `main` branch.
3. In the repository: **Settings › Pages › Build and deployment**, choose **Deploy from a branch**, branch `main`, folder `/ (root)`, and save.
4. Custom domain: the `CNAME` file says `beginnercam.com`. In **Settings › Pages › Custom domain**, enter `beginnercam.com` and save. At your domain registrar, add a DNS record: `CNAME` for `www` pointing to `<your-github-user>.github.io`. To make `beginnercam.com` (without www) work too, add `A` records for the bare domain pointing to GitHub Pages' IP addresses (listed in GitHub's "Managing a custom domain" docs); GitHub then redirects it to www.
5. When the DNS check passes, tick **Enforce HTTPS**. The privacy link inside the app only works once the site is live.

All links inside the site are relative, so it works both on a custom domain and under a repository path.

## Search (SEO)

What is on the site:
- Home title uses the new store name. Structured data on the home page: Organization (with the social profiles in `sameAs`), WebSite, MobileApplication (no ratings: Google needs real ones shown on the page) and the FAQ.
- Social links in every footer and on the download page (`rel="me"`). Update all of them together if a profile URL changes.
- Lessons in `src/lessons/`: each opens with a direct answer of 40 to 60 words, then examples, a table and questions. Add new ones to `src/data/course.json` and the hub. Write each one by hand; mass-produced pages count as spam to Google.
- `llms.txt`: a plain summary for AI assistants. Google says it does not use it; it does no harm.
- No analytics or cookies (the privacy policy promises that); Search Console gives search data without them.

Checklist for the owner (accounts only you can reach):
- [x] Facebook username `beginnercamapp` (facebook.com/beginnercamapp).
- [x] Instagram: professional account, and Settings › Privacy › allow public photos and videos to appear in search engine results.
- [x] Every bio links to `https://beginnercam.com/download` (sends phones to their store); one display name everywhere: "Beginner Cam: Aesthetic Guide".
- [ ] Google Search Console: submit `https://beginnercam.com/sitemap.xml`, request indexing for the guide pages, and add the Instagram, TikTok and YouTube platform properties (search data for your posts).
- [ ] Google Search Console: check that the site is included in Search generative AI features (AI Overviews, AI Mode).
- [ ] Bing Webmaster Tools: import the site from Search Console and submit the sitemap (Bing also feeds Copilot and ChatGPT search).
- [x] App Store Connect and Play Console: Marketing URL `https://beginnercam.com`, Support URL `https://beginnercam.com/support`.
- [ ] Post a short video for each guide on YouTube with the same title, and use the same words in captions ("photo composition", "rule of thirds", "aesthetic photos").
- [ ] Honest, disclosed outreach: Product Hunt, photography communities' self-promotion threads, phone-photography blogs.

## After it is live

- Submit `https://beginnercam.com/sitemap.xml` in Google Search Console and Bing Webmaster Tools.
- Test the structured data with the Schema Markup Validator (validator.schema.org) and Google's Rich Results Test.
- Check the share preview with a link debugger (for example the Facebook Sharing Debugger or LinkedIn Post Inspector).
- Run Lighthouse in Chrome DevTools for performance, accessibility and SEO.

## Preview

```bash
python3 -m http.server 8000     # then http://localhost:8000 (links without .html work only on GitHub Pages)
```
