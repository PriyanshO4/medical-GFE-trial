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
    t('<p><a href="/#product">Product</a> <a href="/#how">How it works</a> <a href="/#pricing">Pricing</a> '
      '<a href="/#treatments">Treatments</a> <a href="/#compliance">Compliance</a> <a href="/#faq">FAQ</a></p>', "mg-nav"),
    con("mg-actions",
        btn("Log in", LOGIN, "mg-btn mg-btn--ghost mg-btn--sm"),
        btn("Book a demo", DEMO, "mg-btn mg-btn--secondary mg-btn--sm"),
        btn("Get started", SIGNUP, "mg-btn mg-btn--primary mg-btn--sm")),
)

LIVE_CERT = """<div class="mg-live" data-mg-live role="img" aria-label="Sample Good Faith Exam record: the intake is sent and completed, a California-licensed clinician reviews it, signs it, and the patient is cleared">
<ol class="mg-live__rail" aria-hidden="true">
<li data-at="1"><span class="mg-live__dot"></span>Intake sent</li>
<li data-at="2"><span class="mg-live__dot"></span>Intake done</li>
<li data-at="3" data-now="4"><span class="mg-live__dot"></span>Clinician review</li>
<li data-at="5"><span class="mg-live__dot"></span>Signed</li>
<li data-at="6"><span class="mg-live__dot"></span>Cleared</li>
</ol>
<div class="mg-live__card" aria-hidden="true">
<div class="mg-live__head"><strong>Good Faith Examination</strong><span>GFE-0214 · sample</span></div>
<div class="mg-live__row"><span>Treatment</span><b>Botox, glabella</b></div>
<div class="mg-live__row"><span>Patient</span><b class="mg-live__in" data-at="2">Patient A · intake complete</b><i class="mg-skel" data-until="2"></i></div>
<div class="mg-live__row"><span>Clinician</span><b class="mg-live__in" data-at="3">CA-licensed NP <em class="mg-live__badge mg-live__badge--review" data-at="3" data-until="5">Reviewing…</em><em class="mg-live__badge" data-at="5">Signed</em></b><i class="mg-skel mg-skel--short" data-until="3"></i></div>
<div class="mg-live__label">Clinician reviewed</div>
<div class="mg-live__checks">
<ul data-at="4"><li>Medications and allergies</li><li>Previous injections and reactions</li><li>Pregnancy or breastfeeding</li></ul>
<div class="mg-live__skels" data-until="4"><i class="mg-skel"></i><i class="mg-skel"></i><i class="mg-skel mg-skel--short"></i></div>
</div>
<div class="mg-live__sig"><svg class="mg-live__pen" data-at="5" viewBox="0 0 190 46" width="170" height="40"><path d="M4 34C14 10 22 8 24 22S20 42 30 30 44 6 50 18 46 40 58 30 70 14 78 22 82 36 94 26 108 12 116 20 118 34 132 28 150 18 186 22"/></svg></div>
<div class="mg-live__signline">Signed · PDF filed to your account</div>
<div class="mg-live__stamp" data-at="6"><span>✓</span>CLEARED</div>
</div>
<div class="mg-live__foot"><span>Sample record</span><button type="button" class="mg-live__replay">↻ Replay</button></div>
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
        con("mg-col mg-col--cert", raw(LIVE_CERT))),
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

TOUR = """<div class="mg-try" data-mg-try>
<div class="mg-try__top">
<div class="mg-try__steps" role="tablist" aria-label="Product demo steps">
<button type="button" role="tab" class="mg-try__step" data-go="1" aria-selected="true"><span class="mg-try__num">1</span>Clinic portal</button><span class="mg-try__arrow" aria-hidden="true">→</span>
<button type="button" role="tab" class="mg-try__step" data-go="2" aria-selected="false"><span class="mg-try__num">2</span>Patient intake</button><span class="mg-try__arrow" aria-hidden="true">→</span>
<button type="button" role="tab" class="mg-try__step" data-go="3" aria-selected="false"><span class="mg-try__num">3</span>Signed GFE record</button>
</div>
<span class="mg-try__badge"><i aria-hidden="true"></i>Try it yourself · demo only, nothing is sent</span>
</div>
<div class="mg-try__panel" role="tabpanel" aria-live="polite">
<div class="mg-try__copy">
<div data-step="1">
<h3>Request a GFE in seconds</h3>
<p>Go ahead, type a patient name and pick a treatment. This is the same form your front desk uses.</p>
<ul class="mg-try__checks"><li>Live status for every request</li><li>Filter by location, treatment or status</li><li>Signed records stored with each patient</li></ul>
</div>
<div data-step="2" hidden>
<h3>Your patient gets a text, not an app</h3>
<p>Now you’re <b data-bind="first">Maya</b>. Answer the sample questions for <b data-bind="treat">Botox / Dysport</b> on the phone. They change with the treatment you picked.</p>
<ul class="mg-try__checks"><li>Mobile-friendly, no download or login</li><li>Questions matched to the treatment</li><li>Telehealth exam with a CA-licensed clinician</li></ul>
</div>
<div data-step="3" hidden>
<h3>A signed record, ready for any audit</h3>
<p>A California-licensed clinician reviews the intake and signs the GFE. It’s saved to <b data-bind="first">Maya</b>’s profile in your portal as a PDF.</p>
<ul class="mg-try__checks"><li>Clinical review within 24–48 hours of intake</li><li>Treatment, clinician and date on every record</li><li>$25 per completed exam, nothing monthly</li></ul>
<p class="mg-try__cta"><a class="mg-try__go" href="#get-started">Get started, $0 monthly</a><button type="button" class="mg-try__again" data-restart>↻ Try another patient</button></p>
</div>
</div>

<div class="mg-try__stage">
<form class="mg-try__portal" data-step="1" novalidate>
<div class="mg-try__chrome" aria-hidden="true"><span><i></i><i></i><i></i></span><span>MedicalGFE · Clinic portal</span><b>Your Med Spa</b></div>
<div class="mg-try__fields">
<strong class="mg-try__full">New GFE request</strong>
<label class="mg-try__full">Patient name<input type="text" name="demo_name" placeholder="Type any name, e.g. Maya Lopez" autocomplete="off"></label>
<label>Treatment<select name="demo_treatment"><option value="inj">Botox / Dysport</option><option value="filler">Dermal filler</option><option value="iv">IV therapy</option><option value="glp">GLP-1 weight loss</option><option value="laser">Laser hair removal</option></select></label>
<label>Location<select name="demo_location"><option>Main clinic</option><option>Downtown</option><option>Walnut Creek</option></select></label>
<div class="mg-try__full"><span class="mg-try__label" id="mg-try-by">Send intake by</span><div class="mg-try__seg" role="group" aria-labelledby="mg-try-by"><button type="button" data-channel="Text" aria-pressed="true">Text</button><button type="button" data-channel="Email" aria-pressed="false">Email</button></div></div>
<button type="submit" class="mg-try__primary mg-try__full">Send intake link →</button>
</div>
<div class="mg-try__table" aria-hidden="true">
<div class="mg-try__tr mg-try__th"><span>Patient</span><span>Treatment</span><span>Status</span></div>
<div class="mg-try__tr"><b>Patient B</b><span>GLP-1</span><span><em class="mg-pill mg-pill--review">In review</em></span></div>
<div class="mg-try__tr"><b>Patient A</b><span>Botox</span><span><em class="mg-pill mg-pill--signed">Cleared</em></span></div>
</div>
</form>

<div class="mg-try__phone" data-step="2" hidden>
<div class="mg-try__screen">
<div class="mg-try__status" aria-hidden="true"><span>9:41</span><i></i><span>●●●</span></div>
<div class="mg-try__sms" data-phase="sms">
<div class="mg-try__smshead"><b>MedicalGFE</b><small>Text message · now</small></div>
<div class="mg-try__thread"><p class="mg-try__bubble">Hi <span data-bind="first">Maya</span>, Your Med Spa asked you to complete a quick health intake before your <span data-bind="short">Botox</span> appointment. It takes about 3 minutes: <u>gfe.link/k3x9</u></p></div>
<button type="button" class="mg-try__primary" data-open-intake>Tap the link →</button>
</div>
<div class="mg-try__intake" data-phase="form" hidden>
<div class="mg-try__ihead"><svg viewBox="0 0 100 117" width="16" height="19" aria-hidden="true"><path d="M14 0H86Q100 0 100 14V55C100 85 78 105 50 117C22 105 0 85 0 55V14Q0 0 14 0Z" fill="#18223F"/><path d="M39 13H61V34H80.5V53H61V74H39V53H19.5V34H39Z" fill="#fff"/></svg>Health intake</div>
<small class="mg-try__isub">Your Med Spa · <span data-bind="treat">Botox / Dysport</span> · <em>sample questions</em></small>
<div class="mg-try__bar"><i data-progress></i></div>
<div class="mg-try__qs" data-questions></div>
<label class="mg-try__consent"><input type="checkbox" data-consent> I consent to a telehealth exam with a California-licensed clinician.</label>
<button type="button" class="mg-try__primary" data-submit-intake disabled>Answer all and consent to continue</button>
</div>
</div>
</div>

<div class="mg-try__record" data-step="3" hidden>
<div class="mg-try__rhead"><strong>Good Faith Examination</strong><span>GFE-0219 · demo</span></div>
<div class="mg-try__row"><span>Patient</span><b data-bind="name">Maya Lopez</b></div>
<div class="mg-try__row"><span>Treatment</span><b data-bind="treat">Botox / Dysport</b></div>
<div class="mg-try__row"><span>Clinic</span><b>Your Med Spa · <span data-bind="loc">Main clinic</span></b></div>
<div class="mg-try__row"><span>Clinician</span><b><span class="mg-try__reviewing" data-reviewing><i></i>Reviewing intake…</span><span data-signed hidden>CA-licensed NP · signed</span></b></div>
<div class="mg-try__label">Clinician reviewed</div>
<ul class="mg-try__reviewed" data-reviewed></ul>
<div class="mg-try__sigwrap"><span data-signed hidden><svg class="mg-try__sig" viewBox="0 0 190 46" width="170" height="40" aria-hidden="true"><path d="M4 34C14 10 22 8 24 22S20 42 30 30 44 6 50 18 46 40 58 30 70 14 78 22 82 36 94 26 108 12 116 20 118 34 132 28 150 18 186 22"/></svg></span></div>
<div class="mg-try__signline">Signed · PDF saved to patient profile</div>
<div class="mg-try__stamp" data-signed hidden><span>✓</span>CLEARED</div>
<p class="mg-try__note">Demo outcome. Real decisions are made by the reviewing clinician.</p>
</div>
</div>
</div>
</div>"""

product = section(
    "mg-product",
    con("mg-intro", eyebrow("The platform"), h("Built for your front desk, your patients and your auditors")),
    raw(TOUR),
)
product["elements"][0]["settings"]["_element_id"] = "product"

TREATMENT_LINKS = [
    ("Injectables", "Botox, Dysport, Xeomin and dermal fillers.", "/injectables-gfe/"),
    ("IV therapy", "Hydration, vitamin and wellness infusions.", "/iv-therapy-gfe/"),
    ("GLP-1 weight management", "Semaglutide and tirzepatide programs.", "/glp-1-weight-loss-gfe/"),
    ("Laser &amp; med spa", "Laser, IPL and energy-based treatments.", "/laser-med-spa-gfe/"),
]


def treatment_card(name, desc, url):
    """Card that lifts and zooms on hover; the 'Learn more' link stretches over the whole card."""
    return con("mg-card mg-card--link", h(name, "h3"), t(f"<p>{desc}</p>"),
               t(f'<p><a class="mg-stretch" href="{url}">Learn more →</a></p>', "mg-more"))


treatments = section(
    "mg-treatments mg-bg-soft",
    con("mg-intro", eyebrow("Treatments"), h("GFEs for the treatments you offer"),
        t("<p>Pick your treatment to see what the exam covers and how it works for your clinic.</p>")),
    con("mg-grid", *[treatment_card(*x) for x in TREATMENT_LINKS]),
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

FORM = """<form class="mg-form mg-form--talk" data-mg-form action="#" method="post">
<div class="mg-form__fields">
<div class="mg-form__head"><strong>Speak to a GFE expert</strong><span>Takes about a minute.</span></div>
<label>First name<input type="text" name="first_name" autocomplete="given-name" required></label>
<label>Last name<input type="text" name="last_name" autocomplete="family-name" required></label>
<label class="mg-form__full">Clinic or business name<input type="text" name="clinic" autocomplete="organization" required></label>
<label>Work email<input type="email" name="email" autocomplete="email" required></label>
<label>Phone<input type="tel" name="phone" autocomplete="tel"></label>
<fieldset class="mg-form__full mg-form__chips"><legend>Treatments you offer</legend>
<label><input type="checkbox" name="treatments[]" value="Injectables"><span>Injectables</span></label>
<label><input type="checkbox" name="treatments[]" value="IV therapy"><span>IV therapy</span></label>
<label><input type="checkbox" name="treatments[]" value="GLP-1"><span>GLP-1</span></label>
<label><input type="checkbox" name="treatments[]" value="Laser"><span>Laser</span></label>
<label><input type="checkbox" name="treatments[]" value="Other"><span>Other</span></label>
</fieldset>
<label class="mg-form__full">GFEs per month<select name="volume"><option value="">Choose one</option><option>Under 20</option><option>20 to 50</option><option>50 to 150</option><option>More than 150</option></select></label>
<label class="mg-form__full"><span>Anything else we should know? <small>(optional)</small></span><textarea name="message" rows="3"></textarea></label>
<button type="submit" class="mg-form__submit"><span class="mg-chat-ic" aria-hidden="true"></span>Talk to a GFE expert</button>
<p class="mg-form__note mg-form__full">We only ask about your business. Please don’t include patient information here.</p>
</div>
<div class="mg-form__done" tabindex="-1" hidden>
<span class="mg-form__seal" aria-hidden="true">✓</span>
<strong>Thanks, we’ve got it.</strong>
<p>A GFE specialist will reach out to book your 15-minute call. Need us sooner? Call <a href="tel:+15104225558">+1 (510) 422-5558</a>.</p>
</div>
</form>"""

TALK_STEPS = ("<ol><li>We reach out to book a 15-minute call.</li>"
              "<li>We show you the portal, the patient intake and a sample signed GFE.</li>"
              "<li>Sign the BAA and start. $0 monthly, $25 per completed exam.</li></ol>")

demo = section(
    "mg-demo",
    con("mg-row mg-cta mg-talk",
        con("mg-col",
            t("<p>Talk to a GFE expert</p>", "mg-chip mg-chip--talk"),
            h("Questions about GFEs? Talk to someone who does them every day."),
            t("<p>Whether you’re opening a new spa, adding IV or GLP-1, or tired of chasing a provider for exams, "
              "tell us a little about your clinic and we’ll set up a 15-minute call.</p>"),
            t(TALK_STEPS, "mg-talk-steps"),
            t(f'<p><a class="mg-ic mg-ic--phone" href="tel:{PHONE_TEL}">{PHONE}</a>'
              f'<a class="mg-ic mg-ic--mail" href="mailto:{EMAIL}">{EMAIL}</a></p>', "mg-contact mg-contact--pills"),
            t(f'<p><span><b>Already a client?</b>Need help with your account or a GFE request?</span>'
              f'<a href="{LOGIN}">Log in to your portal →</a></p>', "mg-client-box")),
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
        fcol("Product", [("How it works", "/#how"), ("Pricing", "/#pricing"), ("Clinic portal", "/#product"), ("For groups", "#demo")]),
        fcol("Treatments", [("Injectables", "/injectables-gfe/"), ("IV therapy", "/iv-therapy-gfe/"), ("GLP-1", "/glp-1-weight-loss-gfe/"), ("Laser &amp; med spa", "/laser-med-spa-gfe/")]),
        fcol("Company", [("About us", "#"), ("Clinical team", "#"), ("Contact", "#demo"), ("Log in", LOGIN)]),
        fcol("Legal", [("Privacy policy", "#"), ("Terms of service", "#"), ("HIPAA notice", "#"), ("BAA", "#")])),
    t("<p>MedicalGFE is a scheduling platform that connects clinics with independent licensed clinicians. MedicalGFE "
      "does not practice medicine or provide legal advice. © 2026 MedicalGFE. All rights reserved.</p>", "mg-legal"),
)

# Anchor ids on the section wrappers used by the nav.
for sec, anchor in [(how, "how"), (treatments, "treatments"), (pricing, "pricing"), (compliance, "compliance")]:
    sec["elements"][0]["settings"]["_element_id"] = anchor

CONTENT = [topbar, header, hero, facts, why, how, product, treatments, pricing, compliance, groups, faq, demo, footer]


# =====================================================================
# Treatment pages
# =====================================================================
import copy


def fresh(el):
    """Deep copy of a shared section (header, footer, demo) with new Elementor ids."""
    el = copy.deepcopy(el)

    def walk(e):
        e["id"] = _id()
        for c in e.get("elements", []):
            walk(c)
    walk(el)
    return el


LAW = "Cal. Bus. &amp; Prof. Code § 2242"

TREATMENT_PAGES = [
    {
        "slug": "injectables-gfe",
        "short": "injectables patients",
        "name": "Injectables",
        "seo_title": "Good Faith Exams for Botox & Filler in California | $25 | MedicalGFE",
        "seo_desc": "Virtual Good Faith Exams for Botox, Dysport, Xeomin and dermal filler patients in California. CA-licensed MD, NP or PA. $25 per exam, $0 monthly.",
        "service": "Good Faith Exam for cosmetic injectables",
        "h1": "Good Faith Exams for Botox, Dysport and filler patients in California",
        "lead": "Neurotoxins and dermal fillers are prescription products, so a licensed clinician has to evaluate each patient before your injector treats them. MedicalGFE handles that exam by telehealth for $25.",
        "covered": [("Botox, Dysport, Xeomin, Daxxify", "Neurotoxins"),
                    ("Hyaluronic acid fillers", "Lips, cheeks, under-eyes, jawline"),
                    ("Sculptra and Radiesse", "Biostimulators"),
                    ("Kybella", "Submental fat")],
        "why_title": "Why injectables need a Good Faith Exam",
        "why": [f"Neurotoxins such as Botox are prescription drugs. Under {LAW}, prescribing or furnishing them without an appropriate prior examination and a medical indication is unprofessional conduct.",
                "Dermal fillers and biostimulators are prescription devices, and the same standard of care applies: a licensed clinician evaluates the patient before treatment.",
                "California allows that exam to happen by telehealth, which is how MedicalGFE works."],
        "reviews": ["Medical history and current medications", "Allergies, including to lidocaine or prior products",
                    "Previous injections and any reactions", "Pregnancy or breastfeeding",
                    "Neuromuscular conditions and bleeding risk", "The areas and products requested"],
        "steps": [("1", "Start a GFE", "Pick the patient and the injectables they are considering.",
                   "Ask for everything", "Booking Botox now and filler next month? Request both when you start the GFE so the clinician can evaluate each one."),
                  ("2", "Patient intake", "The patient completes a secure intake on their phone.",
                   "Before they arrive", "Send the intake link when the appointment is booked, so the review is done before your injector picks up a syringe."),
                  ("3", "Telehealth evaluation", "A California-licensed MD, NP or PA evaluates the patient.",
                   "Medical judgment", "The clinician reviews history, medications and the requested areas, and decides whether treatment is appropriate."),
                  ("4", "Signed GFE report", "The signed record is filed in your portal, typically 24–48 hours after intake.",
                   "Filed by patient", "Each signed GFE is stored with the patient and location, ready for your chart and for any board review.")],
        "faqs": [("Does every new injectables patient need a GFE?", "Yes. A licensed clinician should evaluate a patient before prescription injectables are administered. Your medical director’s protocols set how often it is repeated."),
                 ("Can one exam cover both Botox and filler?", "Request every treatment the patient is considering when you start the GFE, so the clinician can evaluate each one."),
                 ("Who performs the exam?", "An independent California-licensed MD, NP or PA, by secure telehealth."),
                 ("What does it cost?", "$25 per completed exam. No monthly subscription and no setup fee.")],
    },
    {
        "slug": "iv-therapy-gfe",
        "short": "IV therapy patients",
        "name": "IV therapy",
        "seo_title": "Good Faith Exams for IV Therapy Clinics in California | $25 | MedicalGFE",
        "seo_desc": "Virtual Good Faith Exams for IV hydration, vitamin drips and NAD+ in California. CA-licensed MD, NP or PA. $25 per exam, $0 monthly.",
        "service": "Good Faith Exam for IV therapy",
        "h1": "Good Faith Exams for IV therapy and hydration clinics in California",
        "lead": "IV fluids and the vitamins and medications added to them are prescription products. A licensed clinician needs to evaluate the patient before a nurse starts the drip. MedicalGFE does that by telehealth for $25.",
        "covered": [("Hydration drips", "Saline and lactated Ringer’s"),
                    ("Vitamin and mineral blends", "Including Myers’-style cocktails"),
                    ("NAD+ and glutathione", "Specialty infusions"),
                    ("Vitamin injections", "Such as B12 shots")],
        "why_title": "Why IV therapy needs a Good Faith Exam",
        "why": ["IV fluids and additives are prescription drugs, and starting an IV is a medical treatment, not a spa service.",
                f"Under {LAW}, furnishing prescription drugs without an appropriate prior examination and a medical indication is unprofessional conduct.",
                "Because California allows the exam by telehealth, it fits walk-in lounges, mobile IV teams and in-home services alike."],
        "reviews": ["Heart, kidney and blood pressure history", "Current medications and supplements",
                    "Allergies to ingredients or additives", "Recent illness, dehydration or fainting",
                    "Pregnancy or breastfeeding", "The drip or additives requested"],
        "steps": [("1", "Start a GFE", "Pick the patient and the drip or injection requested.",
                   "Book, then clear", "A customer books a Saturday recovery drip? Start the GFE right away so they are cleared before the weekend."),
                  ("2", "Patient intake", "The patient completes a secure intake on their phone.",
                   "Works for mobile IV", "Patients fill in their history from wherever they are. They need to be in California at the time of the exam."),
                  ("3", "Telehealth evaluation", "A California-licensed MD, NP or PA evaluates the patient.",
                   "Safety first", "The clinician checks for conditions that make fluids or certain additives unsafe before anyone places a line."),
                  ("4", "Signed GFE report", "The signed record is filed in your portal, typically 24–48 hours after intake.",
                   "Plan ahead", "Since review takes 24–48 hours, send the intake when the visit is booked, not when the patient walks in.")],
        "faqs": [("Do IV hydration patients really need a GFE?", "Yes. IV fluids and additives are prescription products, so a licensed clinician needs to evaluate the patient first."),
                 ("Does this work for mobile IV services?", "Yes. The exam is by telehealth, so it works wherever the patient is, as long as they are in California at the time."),
                 ("How far ahead should we send the intake?", "As soon as the visit is booked. Clinical review is typically completed within 24–48 hours after intake."),
                 ("What does it cost?", "$25 per completed exam. No monthly subscription and no setup fee.")],
    },
    {
        "slug": "glp-1-weight-loss-gfe",
        "short": "GLP-1 patients",
        "name": "GLP-1 weight management",
        "seo_title": "Good Faith Exams for GLP-1 Weight Loss Programs in California | MedicalGFE",
        "seo_desc": "Virtual Good Faith Exams for semaglutide and tirzepatide weight management programs in California. CA-licensed MD, NP or PA. $25 per exam.",
        "service": "Good Faith Exam for GLP-1 weight management",
        "h1": "Good Faith Exams for GLP-1 weight management programs in California",
        "lead": "Semaglutide and tirzepatide are prescription medications. Before a patient joins your program, a licensed clinician needs to evaluate them. MedicalGFE handles that exam by telehealth for $25.",
        "covered": [("Semaglutide programs", "GLP-1 weight management"),
                    ("Tirzepatide programs", "GIP/GLP-1 weight management"),
                    ("New program enrollments", "First evaluation"),
                    ("Re-evaluations", "When your protocol calls for one")],
        "why_title": "Why GLP-1 programs need a Good Faith Exam",
        "why": [f"GLP-1 medications are prescription drugs. Under {LAW}, prescribing or furnishing them without an appropriate prior examination and a medical indication is unprofessional conduct.",
                "The exam documents the clinician’s evaluation of whether the program is appropriate for that patient.",
                "Prescribing and dosing follow your medical director’s protocols. The GFE is the evaluation that comes first."],
        "reviews": ["Weight history and goals", "Personal or family history of thyroid cancer",
                    "History of pancreatitis or gallbladder disease", "Diabetes and current medications",
                    "Pregnancy or plans to become pregnant", "Prior GLP-1 use and side effects"],
        "steps": [("1", "Start a GFE", "Pick the patient and the program they want to join.",
                   "Enroll faster", "Interested patients don’t have to wait for a provider’s schedule. Start their GFE the day they sign up."),
                  ("2", "Patient intake", "The patient completes a secure intake on their phone.",
                   "Honest answers", "Patients share history and medications privately on their own phone, which helps the clinician spot risks."),
                  ("3", "Telehealth evaluation", "A California-licensed MD, NP or PA evaluates the patient.",
                   "Screened properly", "The clinician checks for history that makes a GLP-1 program inappropriate before anyone prescribes."),
                  ("4", "Signed GFE report", "The signed record is filed in your portal, typically 24–48 hours after intake.",
                   "Program-ready", "The signed GFE sits in the patient’s file, so your medical director can move ahead under your protocols.")],
        "faqs": [("Does the GFE include a prescription?", "No. The GFE documents the clinician’s evaluation. Prescribing and dosing follow your medical director’s protocols."),
                 ("How often should GLP-1 patients be re-evaluated?", "Your medical director’s protocols set the schedule, and patients should be re-evaluated when their health or medications change."),
                 ("Who performs the exam?", "An independent California-licensed MD, NP or PA, by secure telehealth."),
                 ("What does it cost?", "$25 per completed exam. No monthly subscription and no setup fee.")],
    },
    {
        "slug": "laser-med-spa-gfe",
        "short": "laser and med spa patients",
        "name": "Laser & med spa",
        "seo_title": "Good Faith Exams for Laser & IPL Treatments in California | MedicalGFE",
        "seo_desc": "Virtual Good Faith Exams for laser hair removal, IPL and energy-based med spa treatments in California. CA-licensed MD, NP or PA. $25 per exam.",
        "service": "Good Faith Exam for laser and med spa treatments",
        "h1": "Good Faith Exams for laser, IPL and med spa treatments in California",
        "lead": "In California, cosmetic laser and IPL treatments are medical procedures, so a licensed clinician should evaluate the patient first. MedicalGFE handles that exam by telehealth for $25.",
        "covered": [("Laser hair removal", "All body areas"),
                    ("IPL photofacials", "Sun damage and redness"),
                    ("Laser resurfacing", "Texture and tone"),
                    ("RF microneedling", "Energy-based devices")],
        "why_title": "Why laser treatments need a Good Faith Exam",
        "why": ["The Medical Board of California treats cosmetic laser and IPL treatments as the practice of medicine, so they need a licensed clinician’s involvement, starting with an evaluation of the patient.",
                "The exam catches things that change how, or whether, a laser can be used safely, such as photosensitizing medications or a history of keloids.",
                "Other energy-based and prescription-strength treatments often fall under the same rules. Check them with your medical director."],
        "reviews": ["Skin type and treatment area", "Photosensitizing medications, such as isotretinoin",
                    "Recent sun exposure or tanning", "History of keloids, scarring or cold sores",
                    "Pregnancy", "Previous laser treatments and reactions"],
        "steps": [("1", "Start a GFE", "Pick the patient and the laser or device treatment.",
                   "Package-friendly", "Selling a six-session laser package? Start the GFE at purchase so session one starts on time."),
                  ("2", "Patient intake", "The patient completes a secure intake on their phone.",
                   "Medication check", "The intake asks about photosensitizing medications and sun exposure, which matter most for lasers."),
                  ("3", "Telehealth evaluation", "A California-licensed MD, NP or PA evaluates the patient.",
                   "Right patient, right device", "The clinician reviews skin history and risks before your technician turns the device on."),
                  ("4", "Signed GFE report", "The signed record is filed in your portal, typically 24–48 hours after intake.",
                   "Proof on file", "The signed GFE is stored with the patient and location, ready for your records or a board review.")],
        "faqs": [("Do laser hair removal patients need a GFE in California?", "California treats cosmetic laser use as the practice of medicine, so a licensed clinician should evaluate the patient before treatment. Your medical director sets your protocol."),
                 ("Does one exam cover a series of sessions?", "Request the full treatment plan when you start the GFE. Your protocols set when the patient is re-evaluated."),
                 ("Who performs the exam?", "An independent California-licensed MD, NP or PA, by secure telehealth."),
                 ("What does it cost?", "$25 per completed exam. No monthly subscription and no setup fee.")],
    },
]


def treatment_page(p):
    crumbs = (f'<p><a href="/">Home</a> <span aria-hidden="true">/</span> <a href="/#treatments">Treatments</a> '
              f'<span aria-hidden="true">/</span> <span aria-current="page">{p["name"]}</span></p>')
    covered = "".join(f"<li><strong>{a}</strong><span>{b}</span></li>" for a, b in p["covered"])
    hero = section(
        "mg-hero mg-hero--sub",
        con("mg-row",
            con("mg-col",
                t(crumbs, "mg-crumbs"),
                t("<p>Good Faith Exams, cleared</p>", "mg-chip"),
                h(p["h1"], "h1"),
                t(f"<p>{p['lead']}</p>", "mg-lead"),
                con("mg-actions",
                    btn("Book a 15-min demo", DEMO),
                    btn("Get started, $0 monthly", SIGNUP, "mg-btn mg-btn--secondary")),
                t(ul(["CA-licensed MDs, NPs &amp; PAs", "BAA signed at onboarding", "24–48 hr clinical review"]),
                  "mg-checks mg-checks--inline")),
            con("mg-col mg-col--wide mg-covered",
                t("<p>Covered by a MedicalGFE exam</p>", "mg-covered__label"),
                t(f"<ul>{covered}</ul>", "mg-covered__list"),
                t("<p><strong>$25</strong> per completed exam · <strong>$0</strong> monthly</p>", "mg-covered__foot"))),
    )
    facts_s = section("mg-facts", con("mg-grid", *[
        con("mg-fact", h(big, "div", "mg-fact-big"), t(f"<p>{small}</p>"))
        for big, small in [("$25", "per completed exam"), ("$0", "monthly subscription"),
                           ("24–48 hrs", "clinical review after intake"), ("MD · NP · PA", "California-licensed clinicians")]]))
    why_s = section(
        "mg-why",
        con("mg-row mg-row--top",
            con("mg-col",
                eyebrow("Why it’s required"),
                h(p["why_title"]),
                t("".join(f"<p>{x}</p>" for x in p["why"]))),
            con("mg-col mg-col--wide mg-card mg-reviewcard",
                h("What the clinician reviews", "h3"),
                t(ul(p["reviews"]), "mg-checks"),
                t("<p>The clinician decides whether treatment is appropriate and documents it in a signed GFE.</p>", "mg-small"))),
    )
    how_s = section(
        "mg-how mg-bg-soft",
        con("mg-intro mg-intro--center", eyebrow("How it works"), h(f"How a GFE works for {p['short']}")),
        con("mg-grid mg-flips", *[flip_card(*x) for x in p["steps"]]),
    )
    faq_s = section(
        "mg-faqs",
        con("mg-row mg-row--top",
            con("mg-col",
                h("Questions clinics ask"),
                t('<p>Can’t find an answer? <a href="#demo">Talk to our team</a>.</p>')),
            con("mg-col mg-col--wide mg-faqlist", *[
                con("mg-faq", h(q, "h3", "mg-faq-q"), t(f"<p>{a}</p>", "mg-faq-a")) for q, a in p["faqs"]])),
    )
    faq_s["elements"][0]["settings"]["_element_id"] = "faq"
    others = [x for x in TREATMENT_LINKS if x[2].strip("/") != p["slug"]]
    more_s = section(
        "mg-treatments mg-bg-soft",
        con("mg-intro", eyebrow("Other treatments"), h("GFEs for the rest of your menu")),
        con("mg-grid mg-grid--3", *[treatment_card(*x) for x in others]),
    )
    return [fresh(topbar), fresh(header), hero, facts_s, why_s, how_s, faq_s, more_s, fresh(demo), fresh(footer)]


def build_pages(out):
    pages_dir = out / "pages"
    pages_dir.mkdir(exist_ok=True)
    manifest = []
    for p in TREATMENT_PAGES:
        data = {
            "version": "0.4",
            "title": f"{p['name'].replace('&amp;', '&')} GFE",
            "type": "page",
            "page_settings": {"template": "elementor_canvas"},
            "content": treatment_page(p),
            "mgfe": {
                "slug": p["slug"],
                "title": p["seo_title"],
                "description": p["seo_desc"],
                "service": p["service"],
                "name": p["name"].replace("&amp;", "&"),
                "faqs": [[q, a] for q, a in p["faqs"]],
            },
        }
        (pages_dir / f"{p['slug']}.json").write_text(json.dumps(data, ensure_ascii=False, indent=1))
        manifest.append(p["slug"])
    (out / "pages.json").write_text(json.dumps(manifest))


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
    build_pages(out)

    dist = ROOT / "dist"
    dist.mkdir(exist_ok=True)
    theme = ROOT / "theme" / "medicalgfe"
    with zipfile.ZipFile(dist / "medicalgfe.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(theme.rglob("*")):
            if f.is_file():
                z.write(f, pathlib.Path("medicalgfe") / f.relative_to(theme))
    print("Built elementor/homepage.json, elementor/pages/*.json and dist/medicalgfe.zip")


if __name__ == "__main__":
    build()
