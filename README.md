# MDI Soft — Developer Website

Official bilingual developer website for **MDI Soft**, published at https://mdisoft.pages.dev/.

## Products

- **Jamtronome:** Android metronome for individual practice and nearby synchronized rehearsals. Released on Google Play. [Google Play](https://play.google.com/store/apps/details?id=com.mankko.jamtronome).
- **ScoreBinder:** Android offline PDF/image sheet music viewer, album library, flexible page layouts and Bluetooth HID page turning. Released on Google Play. [Google Play](https://play.google.com/store/apps/details?id=com.mdisoft.scorebinder).
- **Stem Lab:** Windows stem separation, analysis and music practice tools. [Stem Lab Free releases](https://github.com/Mankko/stem-lab-releases).

## Deployment

The website is deployed through the existing **Cloudflare Pages** project `mdisoft` at https://mdisoft.pages.dev/, connected to the `main` branch of `Mankko/mdisoft`. The website is static and has no application compilation step.

Source files:
- `index.html`: company homepage and product summaries.
- `jamtronome/index.html`, `jamtronome/en/index.html`: Korean and English Jamtronome product landing pages with reciprocal hreflang, self-canonical, metadata, SoftwareApplication JSON-LD, group setup and FAQ.
- `jamtronome/style.css`: shared responsive product page style.
- `jamtronome/assets/`: actual app icon copied from the Android repository, plus localized Korean and English promotional screenshots and feature banners.
- `scorebinder/index.html`, `scorebinder/en/index.html`: Korean and English ScoreBinder product landing pages, reciprocal hreflang, self-canonical, SoftwareApplication JSON-LD, feature guide and FAQ.
- `scorebinder/style.css`: responsive product styling based on Jamtronome.
- `scorebinder/assets/`: localized phone and tablet promotional images (WebP).
- `robots.txt`, `sitemap.xml`: public crawler access and URL discovery.
- `app-ads.txt`: AdMob authorized seller declaration (do not modify without verifying the publisher account).
- `.nojekyll`: compatibility with GitHub Pages.
- `README.md`: site documentation.

The prior instructions describing GitHub Pages as the primary deployment site are historical and have been superseded by Cloudflare Pages.

## Jamtronome product pages and search discovery

- Korean: https://mdisoft.pages.dev/jamtronome/
- English: https://mdisoft.pages.dev/jamtronome/en/
- Sitemap: https://mdisoft.pages.dev/sitemap.xml

Static HTML content does not require JavaScript or sign-in. Keep both localized pages aligned with released app capabilities; no unverified ratings, latency guarantees or unreleased player. The expanded product pages (2026-12-04) include six feature cards, an illustrated subdivision guide, four-step group setup, wired/Bluetooth/speaker guidance, troubleshooting and eight FAQs in both languages. The app icon is an actual app asset; the connection and rhythm diagrams are illustrations, not screenshots. The pages also include the developer-supplied October 2026 promotional artwork: eight phone images and one feature banner per language, optimized as 18 uncropped WebP assets in `jamtronome/assets/`. Galleries explicitly disclose that the current design and some settings may differ. Images open in a larger view; the localized banner is used as the social preview. Subdivisions are described as version-dependent pending release confirmation. SoftwareApplication markup deliberately omits unknown reviews/ratings; Google app rich-result eligibility is not guaranteed.

After deployment, verify URLs return HTTP 200 and matching content, then use Google Search Console URL-prefix property `https://mdisoft.pages.dev/` to submit `sitemap.xml` and request indexing of the two product pages. Search indexing and ranking are not guaranteed. Existing app-ads.txt and ScoreBinder privacy policy must remain unchanged.

## ScoreBinder product pages

- Korean: https://mdisoft.pages.dev/scorebinder/
- English: https://mdisoft.pages.dev/scorebinder/en/
- Google Play: https://play.google.com/store/apps/details?id=com.mdisoft.scorebinder

Published source for the alpha116 release (2026-12-04); actual Cloudflare deployment and search indexing require independent verification. The hero and galleries use the developer-supplied localized Google Play promotional images containing actual app screenshots. Sixteen selected phone and tablet images are optimized as WebP (long edge 1440px) in `scorebinder/assets/`. Images are displayed uncropped with localized alternative text and click-through larger views. Content covers released offline library, viewer, annotations, bookmarks, practice audio and backup capabilities. Keep both translations in sync. After deployment, verify both URLs and submit the updated sitemap in Search Console.

## ScoreBinder Privacy Policy

Public bilingual policy: https://mdisoft.pages.dev/scorebinder-privacy-policy.html. The page discloses local sheet music storage, exported ZIP backups, Google Mobile Ads/UMP data handling, retention/deletion, privacy contact and security practices. Linked from the ScoreBinder product card and footer.

After editing, verify the Cloudflare Pages public URL actually returns HTTP 200 and is accessible without authentication. Keep its wording consistent with the current app and Play Data safety declaration.

## Google AdMob app-ads.txt

The public seller declaration is served at https://mdisoft.pages.dev/app-ads.txt. Verify that its content continues to match AdMob when advertising settings change.

## Safety and release operations

- Do not commit passwords, signing keys, private data, or AdMob account secrets to this repository.
- **Android APK/AAB builds and tests are local-only** in their respective Windows development folders; no GitHub Actions Android builds may be introduced for ScoreBinder.
- Updating this static homepage through Git does not constitute building, signing, or publishing an Android app.
- ScoreBinder's Play link is included in the homepage and both localized product pages.

## IndexNow — automated website discovery

Bing Webmaster Tools was registered and its sitemap reported success with six discovered URLs on 2026-12-04. This repository uses the IndexNow protocol to notify participating search engines of changes to the production site; it does not replace Google Search Console, guarantee indexing, or submit an Android app.

- The root `243a488d511ae46a4a4749b1acdb2adf.txt` file is the **public** IndexNow ownership verification key (not a password or credential). Keep its filename and contents identical except for an optional final newline. No separate Bing API key, Cloudflare API token or GitHub secret is required.
- `.github/workflows/indexnow.yml` runs on relevant main-branch pushes, and can be started manually via Actions → IndexNow → Run workflow (main). It uses only read permissions, a pinned checkout action and Python's standard library.
- `scripts/indexnow.py` selects new, changed and removed sitemap URLs from the push diff. Changes to product CSS/JS/images also select the corresponding localized pages; image changes include the company homepage. New key installation and manual runs submit the entire sitemap. Documentation-only changes do not submit URLs.
- Before sending, the script waits for the actual commit's Cloudflare Pages successful check run (observed app slug `cloudflare-workers-and-pages`), verifies the public key and sitemap, and compares selected live pages with checked-out static HTML. An expected extensionless redirect for a .html URL is allowed. Removed URLs must return 404/410 or redirect on the same host. If production content is transformed, a deploy is skipped, or a newer deploy supersedes the checked-out version, verification can fail safely without submission. Inspect the latest Cloudflare deployment and manually run on the deployed main revision after resolving any mismatch; do not bypass verification.
- The official endpoint is https://api.indexnow.org/indexnow. HTTP 200 means accepted; 202 means received with key validation pending. Other responses (including 429) fail visibly rather than repeatedly resubmitting.
- For operational recovery after multiple rapid commits or any failed notification, run the workflow manually on the latest successfully deployed main branch to submit all current sitemap URLs. For deleted URLs no longer in that sitemap, rerun the original push job while its deployment remains current, or submit the removed URL using the verified key after checking its live response.
- Local offline tests: `python3 -m unittest discover -s scripts -p 'test_indexnow.py' -v`. To preview selected URLs without network requests: `python3 scripts/indexnow.py --full --dry-run`. The GitHub workflow runs the tests before attempting submission. Local tests use mocked responses; actual submission requires a successful workflow run.
- Check [Actions](https://github.com/Mankko/mdisoft/actions) and Bing Webmaster Tools → IndexNow to confirm reception. Do not submit unchanged URLs repeatedly. Existing sitemap, robots.txt, app-ads.txt, privacy policy and all product pages are unchanged.
