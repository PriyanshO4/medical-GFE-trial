#!/usr/bin/env python3
"""
Builds the MedicalGFE homepage as an Elementor template and packages the theme.

Outputs:
  elementor/homepage.json   Elementor template (Templates > Import, or used by the Playground blueprint)
  dist/medicalgfe.zip       Child theme zip (Appearance > Themes > Add New > Upload)

Run:  python3 tools/build.py
Every section uses Elementor containers and core free widgets (Heading, Text Editor,
Button, HTML), styled by the classes in theme/medicalgfe/assets/css/main.css.
"""
import hashlib
import json
import pathlib
import zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
_seq = [0]


def _id():
    _seq[0] += 1
    return hashlib.md5(f"mgfe-{_seq[0]}".encode()).hexdigest()[:7]


# ---------- Element helpers ----------
def con(cls, *children, inner=True):
    return {
        "id": _id(), "elType": "container", "isInner": inner,
        # Containers use "css_classes"; widgets use "_css_classes".
        "settings": {"content_width": "full", "css_classes": cls},
        "elements": list(children),
    }


def section(cls, *children):
    """Top-level full-width section with a centered wrapper inside."""
    return con(f"mg {cls}", con("mg-wrap", *children), inner=False)


def widget(kind, settings, cls=""):
    s = dict(settings)
    if cls:
        s["_css_classes"] = cls
    return {"id": _id(), "elType": "widget", "widgetType": kind, "isInner": False,
            "settings": s, "elements": []}


def h(text, tag="h2", cls="", link=None):
    s = {"title": text, "header_size": tag}
    if link:
        s["link"] = {"url": link, "is_external": "", "nofollow": "", "custom_attributes": ""}
    return widget("heading", s, cls)


def t(html, cls=""):
    return widget("text-editor", {"editor": html}, cls)


def btn(text, url, cls="mg-btn mg-btn--primary"):
    return widget("button", {"text": text, "size": "sm",
                             "link": {"url": url, "is_external": "", "nofollow": "", "custom_attributes": ""}}, cls)


def raw(code, cls=""):
    return widget("html", {"html": code}, cls)


def ul(items):
    return "<ul>" + "".join(f"<li>{i}</li>" for i in items) + "</ul>"


def eyebrow(text):
    return t(f"<p>{text}</p>", "mg-eyebrow")


# ---------- Brand ----------
SIGNUP, LOGIN, DEMO = "#get-started", "#log-in", "#demo"
EMAIL, PHONE, PHONE_TEL = "info@medicalgfe.com", "+1 (510) 422-5558", "+15104225558"
SHIELD = ('<svg class="mg-mark" viewBox="0 0 100 117" aria-hidden="true" focusable="false">'
          '<path d="M14 0H86Q100 0 100 14V55C100 85 78 105 50 117C22 105 0 85 0 55V14Q0 0 14 0Z" fill="#18223F"/>'
          '<clipPath id="mg-shield-clip"><path d="M14 0H86Q100 0 100 14V55C100 85 78 105 50 117C22 105 0 85 0 55V14Q0 0 14 0Z"/></clipPath>'
          '<path d="M0 85L100 93V117H0Z" fill="#0BB6D6" clip-path="url(#mg-shield-clip)"/>'
          '<path d="M39 13H61V34H80.5V53H61V74H39V53H19.5V34H39Z" fill="#fff"/></svg>')


def logo(extra=""):
    return raw(f'<a class="mg-brand {extra}" href="/" aria-label="MedicalGFE home">{SHIELD}'
               '<span class="mg-wordmark">Medical<b>GFE</b></span></a>', "mg-logo-w")


# ---------- Content ----------

topbar = section("mg-topbar", t(
    '<p><span class="mg-topbar__tag">Good Faith Exams, cleared · $25 per completed GFE, $0 monthly</span>'
    f'<span class="mg-topbar__contact"><a class="mg-ic mg-ic--mail" href="mailto:{EMAIL}">{EMAIL}</a>'
    f'<a class="mg-ic mg-ic--phone" href="tel:{PHONE_TEL}">{PHONE}</a></span></p>'))

header = section(
    "mg-header",
    logo(),
    t('<p><a href="#product">Product</a> <a href="#how">How it works</a> <a href="#pricing">Pricing</a> '
      '<a href="#treatments">Treatments</a> <a href="#compliance">Compliance</a> <a href="#faq">FAQ</a></p>', "mg-nav"),
    con("mg-actions",
        btn("Log in", LOGIN, "mg-btn mg-btn--ghost mg-btn--sm"),
        btn("Book a demo", DEMO, "mg-btn mg-btn--secondary mg-btn--sm"),
        btn("Get started", SIGNUP, "mg-btn mg-btn--primary mg-btn--sm")),
)

PORTAL = """<div class="mg-portal" role="img" aria-label="Sample MedicalGFE clinic portal showing GFE requests and their status">
<div class="mg-portal__frame" aria-hidden="true">
<div class="mg-portal__side"><strong>MedicalGFE</strong><span class="is-active">GFE requests</span><span>Patients</span><span>Locations</span><span>Billing</span><span>Settings</span></div>
<div class="mg-portal__main">
<div class="mg-portal__bar">GFE requests <span>+ New GFE</span></div>
<table><thead><tr><th>Patient</th><th>Treatment</th><th>Status</th></tr></thead><tbody>
<tr><td>Patient A</td><td>Botox</td><td><span class="mg-pill mg-pill--signed">Cleared</span></td></tr>
<tr><td>Patient B</td><td>GLP-1</td><td><span class="mg-pill mg-pill--review">In review</span></td></tr>
<tr><td>Patient C</td><td>IV therapy</td><td><span class="mg-pill mg-pill--intake">Intake sent</span></td></tr>
<tr><td>Patient D</td><td>Dermal filler</td><td><span class="mg-pill mg-pill--signed">Cleared</span></td></tr>
<tr><td>Patient E</td><td>Laser</td><td><span class="mg-pill mg-pill--review">In review</span></td></tr>
</tbody></table></div></div>
<div class="mg-portal__toast" aria-hidden="true"><strong>Patient cleared</strong>Patient A · Botox · Signed by a CA-licensed clinician · PDF filed</div>
</div>"""

hero = section(
    "mg-hero",
    con("mg-row",
        con("mg-col",
            t("<p>Good Faith Exams, cleared</p>", "mg-chip"),
            h("Virtual Good Faith Exams for California med spas. $25 per exam, no retainer.", "h1"),
            t("<p>Start a GFE from your clinic portal. A California-licensed MD, NP or PA completes the telehealth "
              "exam, and the signed record is saved to your account.</p>", "mg-lead"),
            con("mg-actions",
                btn("Get started, $0 monthly", SIGNUP),
                btn("Book a 15-min demo", DEMO, "mg-btn mg-btn--secondary")),
            t(ul(["No subscription or setup fee", "BAA signed at onboarding", "CA-licensed MDs, NPs &amp; PAs"]),
              "mg-checks mg-checks--inline")),
        con("mg-col mg-col--wide", raw(PORTAL))),
)

facts = section("mg-facts", con("mg-grid", *[
    con("mg-fact", h(big, "div", "mg-fact-big"), t(f"<p>{small}</p>"))
    for big, small in [("$25", "per completed exam"), ("$0", "monthly subscription"),
                       ("24–48 hrs", "clinical review after intake"), ("MD · NP · PA", "California-licensed clinicians")]
]))

why = section(
    "mg-why",
    con("mg-intro",
        eyebrow("Why clinics switch"),
        h("Stop chasing providers to clear patients for treatment"),
        t("<p>The GFE is the first record a state board asks for. MedicalGFE makes it a routine step instead of a "
          "scheduling problem.</p>")),
    con("mg-grid mg-grid--3", *[
        con("mg-card", t(f"<p>{p}</p>", "mg-problem"), h(title, "h3"), t(f"<p>{d}</p>"))
        for p, title, d in [
            ("Provider availability", "Clinicians on demand, not on retainer",
             "Licensed clinicians complete exams through the platform, so you are not tied to one provider’s schedule."),
            ("Treatment delays", "Clear patients without the back-and-forth",
             "Send an intake link the moment a patient books, and track it until it is signed."),
            ("Scattered documentation", "Every signed GFE in one place",
             "Records are stored by patient and location, ready when you need them."),
        ]]),
)

FLIP_STEPS = [
    ("1", "Start a GFE", "Choose the patient and requested treatment in your portal.",
     "No phone tag", "A patient books a Botox touch-up for Friday? Start their GFE from the portal right away, while they are still at the front desk."),
    ("2", "Patient intake", "The patient completes a secure intake on their phone.",
     "No clipboards", "The patient gets a secure link and fills in their history and medications from their own phone, whenever it suits them. No app to download."),
    ("3", "Telehealth evaluation", "A California-licensed MD, NP or PA evaluates the patient.",
     "A real clinician", "An independent California-licensed MD, NP or PA reviews the history and evaluates the patient by telehealth, as Cal. B&amp;P §§ 2242 and 2290.5 require."),
    ("4", "Signed GFE report", "The signed record syncs to your portal, typically 24–48 hours after intake.",
     "Ready when it counts", "The signed, patient-specific GFE is filed by patient and location, and downloads as a PDF the moment a board or auditor asks."),
]


def flip_card(n, title, front, back_label, back):
    """Card that turns over on hover/focus/tap. Both faces are editable Elementor widgets."""
    return con("mg-flip",
               con("mg-flip__inner",
                   con("mg-flip__face mg-flip__front",
                       t(f"<p>{n}</p>", "mg-step"), h(title, "h3"), t(f"<p>{front}</p>"),
                       t("<p>Hover to see why it matters</p>", "mg-flip__hint")),
                   con("mg-flip__face mg-flip__back",
                       t(f"<p>Step {n} · {back_label}</p>", "mg-flip__label"),
                       h(title, "h3"),
                       t(f"<p>{back}</p>"))))


how = section(
    "mg-how mg-bg-soft",
    con("mg-intro mg-intro--center", eyebrow("How it works"), h("From request to signed GFE in four steps")),
    con("mg-grid mg-flips", *[flip_card(*x) for x in FLIP_STEPS]),
)

TOUR = """<div class="mg-tour" data-mg-tabs>
<div class="mg-tour__tabs" role="tablist" aria-label="Product views">
<button type="button" role="tab" id="mg-tab-portal" aria-controls="mg-panel-portal" aria-selected="true" class="mg-tour__tab">Clinic portal</button>
<button type="button" role="tab" id="mg-tab-intake" aria-controls="mg-panel-intake" aria-selected="false" class="mg-tour__tab">Patient intake</button>
<button type="button" role="tab" id="mg-tab-record" aria-controls="mg-panel-record" aria-selected="false" class="mg-tour__tab">Signed GFE record</button>
</div>
<div class="mg-tour__panel" role="tabpanel" id="mg-panel-portal" aria-labelledby="mg-tab-portal">
<div class="mg-tour__copy"><h3>Request a GFE in seconds</h3><p>Your staff picks the patient and treatment, and the rest is handled.</p>
<div class="mg-checks"><ul><li>Live status for every request</li><li>Filter by location, treatment or status</li><li>Signed records stored with each patient</li></ul></div></div>
<div class="mg-tour__visual"><div class="mg-mock-form" aria-hidden="true"><strong>New GFE request</strong><div class="mg-mock-field">Patient: search or add</div><div class="mg-mock-field">Treatment: Botox / Dysport</div><div class="mg-mock-field">Location: Main clinic</div><div class="mg-mock-btn">Send intake link</div></div></div>
</div>
<div class="mg-tour__panel" role="tabpanel" id="mg-panel-intake" aria-labelledby="mg-tab-intake" hidden>
<div class="mg-tour__copy"><h3>A mobile intake patients actually finish</h3><p>Patients receive a secure link and complete their history from their phone.</p>
<div class="mg-checks"><ul><li>No app download required</li><li>Encrypted from start to finish</li><li>Telehealth visit scheduled from the intake</li></ul></div></div>
<div class="mg-tour__visual"><div class="mg-phone" aria-hidden="true"><small>Step 2 of 4</small><div class="mg-phone__bar"><i></i></div><strong>Medical history</strong><span>Are you currently taking any medications?</span><div class="mg-phone__opt is-on">Yes</div><div class="mg-phone__opt">No</div><div class="mg-mock-btn">Continue</div></div></div>
</div>
<div class="mg-tour__panel" role="tabpanel" id="mg-panel-record" aria-labelledby="mg-tab-record" hidden>
<div class="mg-tour__copy"><h3>Documentation you can hand to an auditor</h3><p>Each exam produces a signed, patient-specific record in your portal.</p>
<div class="mg-checks"><ul><li>Clinician name, credential and signature</li><li>Treatment-specific determination</li><li>Downloadable PDF for your files</li></ul></div></div>
<div class="mg-tour__visual"><div class="mg-doc" aria-hidden="true"><header>Good Faith Examination <b>SIGNED</b></header><hr><span>Patient: Patient A</span><span>Requested treatment: Neurotoxin</span><span>Clinical assessment: [summary]</span><span>Determination: [cleared / not cleared]</span><hr><span>Clinician: [Name, credential, CA license #]</span><span>Date &amp; signature: [timestamp]</span></div></div>
</div>
</div>"""

product = section(
    "mg-product",
    con("mg-intro", eyebrow("The platform"), h("Built for your front desk, your patients and your auditors")),
    raw(TOUR),
)
product["elements"][0]["settings"]["_element_id"] = "product"

treatments = section(
    "mg-treatments mg-bg-soft",
    h("GFEs for the treatments you offer"),
    con("mg-grid", *[
        con("mg-card", h(n, "h3"), t(f"<p>{d}</p>"), t('<p><a href="#demo">Learn more →</a></p>', "mg-more"))
        for n, d in [("Injectables", "Botox, Dysport, Xeomin and dermal fillers."),
                     ("IV therapy", "Hydration, vitamin and wellness infusions."),
                     ("GLP-1 weight management", "Semaglutide and tirzepatide programs."),
                     ("Laser &amp; med spa", "Laser, peels and energy-based treatments.")]]),
)

CALC = """<div class="mg-calc" data-mg-calc data-price="25">
<h3>Estimate your monthly cost</h3>
<span class="mg-calc__label" id="mg-calc-label">GFEs per month</span>
<div class="mg-calc__opts" role="group" aria-labelledby="mg-calc-label">
<button type="button" class="mg-calc__opt" data-volume="10" aria-pressed="false">10</button>
<button type="button" class="mg-calc__opt" data-volume="25" aria-pressed="false">25</button>
<button type="button" class="mg-calc__opt" data-volume="50" aria-pressed="true">50</button>
<button type="button" class="mg-calc__opt" data-volume="100" aria-pressed="false">100</button>
<button type="button" class="mg-calc__opt" data-volume="200" aria-pressed="false">200</button>
</div>
<div class="mg-calc__result" aria-live="polite">
<div><div class="mg-calc__label">Estimated monthly total</div><div class="mg-calc__total" data-mg-total>$1,250</div></div>
<div class="mg-calc__meta"><span data-mg-count>50 GFEs × $25</span><br>Subscription: $0 · Setup: $0</div>
</div>
<span class="mg-calc__note">Billed per completed exam. Estimate only.</span>
</div>"""

pricing = section(
    "mg-pricing",
    con("mg-intro mg-intro--center",
        eyebrow("Pricing"),
        h("One simple price. Pay only for completed exams."),
        t("<p>No subscription, no setup fee, no medical director retainer.</p>")),
    con("mg-row",
        con("mg-col mg-pricecard",
            t("<p>Per exam</p>"),
            h("$25", "div", "mg-price"),
            t("<p>per completed GFE</p>"),
            t(ul(["Licensed clinician exam via telehealth", "Secure patient intake", "Signed GFE record in your portal",
                  "BAA signed at onboarding", "No monthly or setup fees"]), "mg-checks"),
            btn("Get started", SIGNUP, "mg-btn mg-btn--primary mg-btn--block")),
        con("mg-col mg-col--wide", raw(CALC))),
)

compliance = section(
    "mg-compliance mg-bg-dark",
    con("mg-row",
        con("mg-col",
            eyebrow("Compliance &amp; security"),
            h("Designed around California telehealth rules"),
            t("<p>Every exam is performed by an independent California-licensed clinician and documented in a signed, "
              "patient-specific record.</p>"),
            t('<p><a href="https://www.mbc.ca.gov/" target="_blank" rel="noopener">Medical Board of California →</a></p>')),
        con("mg-col mg-col--wide mg-grid mg-grid--2", *[
            con("mg-card mg-card--tight", h(a, "h3"), t(f"<p>{b}</p>"))
            for a, b in [("BAA at onboarding", "A Business Associate Agreement is signed before your first exam."),
                         ("HIPAA-aligned workflows", "Encrypted intake, records and messaging."),
                         ("Licensed clinicians", "Independent California-licensed MDs, NPs and PAs."),
                         ("Telehealth requirements", "Aligned with Cal. Bus. &amp; Prof. Code §§ 2242 and 2290.5.")]])),
)

groups = section(
    "mg-groups",
    con("mg-row",
        con("mg-col",
            eyebrow("Multi-location groups"),
            h("Run every location from one account"),
            t("<p>Role-based access, standardized protocols, and centralized billing and reporting across all your "
              "clinics.</p>"),
            t('<p><a href="#demo">Talk to us about groups →</a></p>')),
        con("mg-col mg-col--wide mg-grid mg-grid--2", *[
            con("mg-card mg-card--tight", h(a, "h3"), t(f"<p>{b}</p>"))
            for a, b in [("Role-based access", "Front desk, managers and owners"),
                         ("Standard protocols", "Same process at every clinic"),
                         ("Centralized billing", "One invoice for all locations"),
                         ("Reporting", "Exams by clinic and status")]])),
)

FAQS = [
    ("What is a Good Faith Exam?", "A medical evaluation by a licensed clinician before a patient receives certain aesthetic, injectable or wellness treatments."),
    ("Who performs the exams?", "Independent California-licensed MDs, NPs and PAs, via secure telehealth."),
    ("How quickly is the GFE signed?", "Clinical review is typically completed within 24–48 hours after the patient finishes intake."),
    ("What does it cost?", "$25 per completed exam. No monthly subscription, no setup fee and no medical director retainer."),
    ("Do you sign a BAA?", "Yes. A Business Associate Agreement is signed at onboarding."),
    ("Which states do you serve?", "California. Practices in other states should review their own state’s requirements."),
]
faq = section(
    "mg-faqs mg-bg-soft",
    con("mg-row",
        con("mg-col",
            h("Frequently asked questions"),
            t('<p>Can’t find an answer? <a href="#demo">Talk to our team</a>.</p>')),
        con("mg-col mg-col--wide mg-faqlist", *[
            con("mg-faq", h(q, "h3", "mg-faq-q"), t(f"<p>{a}</p>", "mg-faq-a")) for q, a in FAQS])),
)
faq["elements"][0]["settings"]["_element_id"] = "faq"

FORM = """<form class="mg-form" data-mg-form action="#" method="post" novalidate>
<label>Full name<input type="text" name="name" autocomplete="name" required></label>
<label>Work email<input type="email" name="email" autocomplete="email" required></label>
<label>Clinic name<input type="text" name="clinic" autocomplete="organization" required></label>
<label>GFEs per month<select name="volume"><option>Under 25</option><option>25–100</option><option>100+</option></select></label>
<button type="submit">Request demo</button>
<p class="mg-form__done" tabindex="-1" hidden>Thanks! We’ll be in touch within one business day to schedule your demo.</p>
</form>"""

demo = section(
    "mg-demo",
    con("mg-row mg-cta",
        con("mg-col",
            h("See MedicalGFE in 15 minutes"),
            t("<p>We’ll show you the clinic portal, the patient intake, and a sample signed GFE.</p>"),
            t(f'<p><a class="mg-ic mg-ic--mail" href="mailto:{EMAIL}">{EMAIL}</a>'
              f'<a class="mg-ic mg-ic--phone" href="tel:{PHONE_TEL}">{PHONE}</a></p>', "mg-contact")),
        con("mg-col mg-col--wide", raw(FORM))),
)
demo["elements"][0]["settings"]["_element_id"] = "demo"


def fcol(title, links):
    return con("mg-fcol", h(title, "h4"),
               t("<ul>" + "".join(f'<li><a href="{u}">{n}</a></li>' for n, u in links) + "</ul>", "mg-links"))


footer = section(
    "mg-footer",
    con("mg-grid",
        con("mg-fcol mg-fcol--brand", logo("mg-brand--light"),
            t("<p>Good Faith Exams, cleared. Virtual GFEs for California med spas and wellness clinics.</p>"),
            t(f'<p><a class="mg-ic mg-ic--mail" href="mailto:{EMAIL}">{EMAIL}</a></p>'
              f'<p><a class="mg-ic mg-ic--phone" href="tel:{PHONE_TEL}">{PHONE}</a></p>', "mg-contact mg-contact--stack")),
        fcol("Product", [("How it works", "#how"), ("Pricing", "#pricing"), ("Clinic portal", "#product"), ("For groups", "#demo")]),
        fcol("Treatments", [("Injectables", "#treatments"), ("IV therapy", "#treatments"), ("GLP-1", "#treatments"), ("Laser &amp; med spa", "#treatments")]),
        fcol("Company", [("About us", "#"), ("Clinical team", "#"), ("Contact", "#demo"), ("Log in", LOGIN)]),
        fcol("Legal", [("Privacy policy", "#"), ("Terms of service", "#"), ("HIPAA notice", "#"), ("BAA", "#")])),
    t("<p>MedicalGFE is a scheduling platform that connects clinics with independent licensed clinicians. MedicalGFE "
      "does not practice medicine or provide legal advice. © 2026 MedicalGFE. All rights reserved.</p>", "mg-legal"),
)

# Anchor ids on the section wrappers used by the nav.
for sec, anchor in [(how, "how"), (treatments, "treatments"), (pricing, "pricing"), (compliance, "compliance")]:
    sec["elements"][0]["settings"]["_element_id"] = anchor

CONTENT = [topbar, header, hero, facts, why, how, product, treatments, pricing, compliance, groups, faq, demo, footer]


def build():
    out = ROOT / "elementor"
    out.mkdir(exist_ok=True)
    template = {
        "version": "0.4",
        "title": "MedicalGFE Homepage",
        "type": "page",
        "page_settings": {"template": "elementor_canvas"},
        "content": CONTENT,
    }
    (out / "homepage.json").write_text(json.dumps(template, ensure_ascii=False, indent=1))

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    theme = ROOT / "theme" / "medicalgfe"
    with zipfile.ZipFile(dist / "medicalgfe.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(theme.rglob("*")):
            if f.is_file():
                z.write(f, pathlib.Path("medicalgfe") / f.relative_to(theme))
    print("Built elementor/homepage.json and dist/medicalgfe.zip")


if __name__ == "__main__":
    build()
