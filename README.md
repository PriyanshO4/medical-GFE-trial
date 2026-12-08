# MedicalGFE: homepage trial (WordPress + Elementor)

A rebuilt homepage for **medicalgfe.com**, made with **WordPress, Elementor (free) and a custom child theme**. The team can keep editing every section in Elementor.

## Live preview (no hosting needed)

Open this link. It starts a temporary WordPress site in your browser, installs Elementor and the theme, and loads the homepage:

**https://playground.wordpress.net/?blueprint-url=https://raw.githubusercontent.com/PriyanshO4/medical-GFE-trial/main/blueprint.json**

- The first load takes about 20–40 seconds.
- You are logged in as admin. To edit the page, go to **Pages → Home → Edit with Elementor**.
- Changes made in the preview are not saved. Each visit starts fresh.

## What's in the repo

| Path | What it is |
|---|---|
| `theme/medicalgfe/` | Child theme of Hello Elementor: design system CSS, Inter font, interactive scripts, SEO meta and schema |
| `elementor/homepage.json` | The homepage as an Elementor template |
| `elementor/pages/*.json` | Treatment pages: Injectables, IV therapy, GLP-1, Laser & med spa |
| `dist/medicalgfe.zip` | Ready-to-upload theme zip |
| `blueprint.json` | WordPress Playground setup used by the preview link |
| `tools/build.py` | Generates the template and theme zip |
| `tools/preview.py` | Generates `dist/preview.html`, a static preview for checking the design without WordPress |

## Install on a real WordPress site

1. **Appearance → Themes → Add New:** install **Hello Elementor**.
2. **Appearance → Themes → Upload:** upload `dist/medicalgfe.zip` and activate it.
3. **Plugins:** install and activate **Elementor**.
4. **Templates → Saved Templates → Import Templates:** import `elementor/homepage.json`.
5. Create a page, open it with Elementor, insert the template, set the page layout to **Elementor Canvas**, and publish.
6. **Settings → Reading:** set that page as the homepage.
7. Repeat steps 4–5 for each file in `elementor/pages/`, using these page slugs: `injectables-gfe`, `iv-therapy-gfe`, `glp-1-weight-loss-gfe`, `laser-med-spa-gfe`. **Settings → Permalinks:** choose "Post name".

## How it's built

- **Editable:** every heading, paragraph, button and card is a normal Elementor widget inside Elementor containers. Only the interactive parts (live certificate, try-it-yourself product demo, pricing calculator, contact form) are HTML widgets.
- **One design system:** colors, type, spacing and buttons come from `theme/medicalgfe/assets/css/main.css` through CSS classes (Elementor → Advanced → CSS Classes). Change a color once and it updates everywhere.
- **Interactive:** a try-it-yourself product demo (type a patient → answer the sample intake on a phone → see the signed record; nothing is sent, and the sample questions in `main.js` need clinical sign-off), pricing calculator, FAQ accordion and demo form, in `assets/js/main.js`. The page still reads correctly without JavaScript.
- **SEO:** keyword-focused title and H1, meta description, Open Graph tags and JSON-LD schema (Organization, Service with the $25 offer, FAQPage). Each treatment page has its own title, description and Service, FAQ and breadcrumb schema (stored in the `_mgfe_seo` page field). It steps aside automatically if Yoast or Rank Math is installed.
- **Talk to a GFE expert:** a floating button (desktop) and a Call / Text / Talk bar (phones) on every page, printed by `functions.php`, not Elementor. It opens a small panel (book a call, call, text, email) and hides while the contact section is on screen. Turn off texting with `'sms' => false` in `mgfe_facts()`, or the whole widget with `add_filter( 'mgfe_show_expert', '__return_false' );`.
- **Contact form:** the "Talk to a GFE expert" section asks only about the business (name, clinic, email, phone, treatments offered, GFEs per month). To receive submissions, set the form's `action` to a form plugin or CRM endpoint; until then it only shows the thank-you message.
- **Treatment pages:** the homepage treatment cards zoom on hover and open a page per treatment, each ending in the demo form.
- **Responsive:** tested at desktop (1440px) and mobile (390px).
- **Backend-ready:** "Log in" and "Get started" point to `#log-in` and `#get-started` placeholders. Later they link to the clinic portal app, such as `app.medicalgfe.com`, which keeps patient data out of WordPress. 

## Rebuild after changes

```bash
python3 tools/build.py     # regenerates elementor/homepage.json and dist/medicalgfe.zip
python3 tools/preview.py   # optional: regenerates dist/preview.html
```

Commit and push. The preview link always loads the latest version from the `main` branch.
