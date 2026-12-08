/**
 * MedicalGFE homepage interactions.
 * Progressive enhancement: everything is readable without JavaScript.
 *  - Product tour tabs   [data-mg-tabs]
 *  - Pricing calculator  [data-mg-calc]
 *  - FAQ accordion       .mg-faq (Elementor containers)
 *  - Demo request form   [data-mg-form]
 *  - Flip cards          .mg-flip (tap / keyboard support; hover is pure CSS)
 */
(function () {
	'use strict';

	function ready(fn) {
		if (document.readyState !== 'loading') { fn(); } else { document.addEventListener('DOMContentLoaded', fn); }
	}

	/* ---------- Tabs (WAI-ARIA tabs pattern) ---------- */
	function initTabs(root) {
		var tabs = Array.prototype.slice.call(root.querySelectorAll('[role="tab"]'));
		function select(tab, focus) {
			tabs.forEach(function (t) {
				var on = t === tab;
				t.setAttribute('aria-selected', on ? 'true' : 'false');
				t.tabIndex = on ? 0 : -1;
				var panel = document.getElementById(t.getAttribute('aria-controls'));
				if (panel) { panel.hidden = !on; }
			});
			if (focus) { tab.focus(); }
		}
		tabs.forEach(function (tab, i) {
			tab.addEventListener('click', function () { select(tab, false); });
			tab.addEventListener('keydown', function (e) {
				var next = null;
				if (e.key === 'ArrowRight') { next = tabs[(i + 1) % tabs.length]; }
				if (e.key === 'ArrowLeft') { next = tabs[(i - 1 + tabs.length) % tabs.length]; }
				if (e.key === 'Home') { next = tabs[0]; }
				if (e.key === 'End') { next = tabs[tabs.length - 1]; }
				if (next) { e.preventDefault(); select(next, true); }
			});
		});
		var current = tabs.filter(function (t) { return t.getAttribute('aria-selected') === 'true'; })[0] || tabs[0];
		if (current) { select(current, false); }
	}

	/* ---------- Pricing calculator ---------- */
	function initCalc(root) {
		var price = parseFloat(root.getAttribute('data-price')) || 25;
		var total = root.querySelector('[data-mg-total]');
		var count = root.querySelector('[data-mg-count]');
		var opts = Array.prototype.slice.call(root.querySelectorAll('[data-volume]'));
		var fmt = new Intl.NumberFormat('en-US', { style: 'currency', currency: 'USD', maximumFractionDigits: 0 });
		function pick(btn) {
			var n = parseInt(btn.getAttribute('data-volume'), 10) || 0;
			opts.forEach(function (o) { o.setAttribute('aria-pressed', o === btn ? 'true' : 'false'); });
			if (total) { total.textContent = fmt.format(n * price); }
			if (count) { count.textContent = n + ' GFEs × ' + fmt.format(price); }
		}
		opts.forEach(function (o) { o.addEventListener('click', function () { pick(o); }); });
		var start = opts.filter(function (o) { return o.getAttribute('aria-pressed') === 'true'; })[0] || opts[0];
		if (start) { pick(start); }
	}

	/* ---------- FAQ accordion on Elementor containers ---------- */
	function initFaq() {
		var items = Array.prototype.slice.call(document.querySelectorAll('.mg-faq'));
		if (!items.length) { return; }
		var section = items[0].closest('.mg');
		if (section) { section.classList.add('js-faq'); }
		items.forEach(function (item, i) {
			var q = item.querySelector('.mg-faq-q .elementor-heading-title');
			var a = item.querySelector('.mg-faq-a');
			if (!q || !a) { return; }
			var id = 'mg-faq-a-' + i;
			a.id = id;
			q.setAttribute('role', 'button');
			q.setAttribute('tabindex', '0');
			q.setAttribute('aria-controls', id);
			function toggle() {
				var open = item.classList.toggle('is-open');
				q.setAttribute('aria-expanded', open ? 'true' : 'false');
			}
			q.setAttribute('aria-expanded', 'false');
			q.addEventListener('click', toggle);
			q.addEventListener('keydown', function (e) {
				if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
			});
		});
	}

	/* ---------- Demo form (trial: no backend yet) ---------- */
	function initForm(form) {
		form.addEventListener('submit', function (e) {
			e.preventDefault();
			if (!form.reportValidity()) { return; }
			var endpoint = form.getAttribute('action');
			var done = form.querySelector('.mg-form__done');
			var fields = form.querySelector('.mg-form__fields');
			function finish() {
				if (fields) { fields.hidden = true; }
				if (done) { done.hidden = false; done.focus({ preventScroll: true }); form.scrollIntoView({ behavior: 'smooth', block: 'center' }); }
				form.querySelector('button[type="submit"]').disabled = true;
			}
			// Real endpoint (e.g. Fluent Forms / CRM webhook) can be set in the form's action.
			if (endpoint && endpoint !== '#') {
				fetch(endpoint, { method: 'POST', body: new FormData(form) }).then(finish, finish);
			} else {
				finish();
			}
		});
	}

	/* ---------- Flip cards: keyboard + touch ---------- */
	function initFlips() {
		Array.prototype.forEach.call(document.querySelectorAll('.mg-flip'), function (card) {
			var title = card.querySelector('.mg-flip__front .elementor-heading-title');
			card.setAttribute('tabindex', '0');
			card.setAttribute('role', 'button');
			card.setAttribute('aria-pressed', 'false');
			if (title) { card.setAttribute('aria-label', title.textContent.trim() + ': show details'); }
			function toggle() {
				var on = card.classList.toggle('is-flipped');
				card.setAttribute('aria-pressed', on ? 'true' : 'false');
			}
			card.addEventListener('click', function (e) {
				if (e.target.closest('a')) { return; }
				toggle();
			});
			card.addEventListener('keydown', function (e) {
				if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); toggle(); }
			});
		});
	}

	/* ---------- Treatment cards: the whole card opens its page ---------- */
	function initCardLinks() {
		Array.prototype.forEach.call(document.querySelectorAll('.mg-card--link'), function (card) {
			var link = card.querySelector('a.mg-stretch');
			if (!link) { return; }
			card.addEventListener('click', function (e) {
				if (e.target.closest('a')) { return; }
				if (window.getSelection && String(window.getSelection())) { return; }
				if (e.metaKey || e.ctrlKey) { window.open(link.href, '_blank'); } else { window.location.href = link.href; }
			});
		});
	}

	/* Live certificate in the hero: steps 0-9 on a loop (1.1 s each).
	   Items with data-at="n" show from step n; data-until="n" hides them at step n.
	   Pauses off-screen and in background tabs; reduced motion shows the finished record. */
	function initLive(root) {
		var items = root.querySelectorAll('[data-at], [data-until]');
		var replay = root.querySelector('.mg-live__replay');
		var step = 0, timer = null, visible = true;
		var still = window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
		root.classList.add('is-js');

		function apply() {
			Array.prototype.forEach.call(items, function (el) {
				var at = el.hasAttribute('data-at') ? +el.getAttribute('data-at') : -1;
				var until = el.hasAttribute('data-until') ? +el.getAttribute('data-until') : 99;
				var on = step >= at && step < until;
				if (on !== el.classList.contains('is-on')) { el.classList.toggle('is-on', on); }
				if (el.tagName === 'LI' && el.parentNode.classList.contains('mg-live__rail')) {
					var last = el.hasAttribute('data-now') ? +el.getAttribute('data-now') : at;
					el.classList.toggle('is-now', step >= at && step <= last);
				}
			});
		}
		function tick() { step = step >= 9 ? 0 : step + 1; apply(); }
		function run() {
			clearInterval(timer); timer = null;
			if (!still && visible && !document.hidden) { timer = setInterval(tick, 1100); }
		}

		if (still) { step = 6; apply(); if (replay) { replay.hidden = true; } return; }
		apply();
		run();
		if (replay) { replay.addEventListener('click', function () { step = 0; apply(); run(); }); }
		document.addEventListener('visibilitychange', run);
		if ('IntersectionObserver' in window) {
			new IntersectionObserver(function (entries) { visible = entries[0].isIntersecting; run(); }).observe(root);
		}
	}

	/* "Talk to a GFE expert" floating button + panel (printed by functions.php).
	   Esc or a click outside closes it. It tucks away while the contact section is
	   on screen, and "Book a 15-min call" scrolls there when it is on this page. */
	function initExpert(root) {
		var panel = root.querySelector('.mg-expert__panel');
		var toggles = root.querySelectorAll('[data-mg-expert-toggle]');
		var fab = root.querySelector('.mg-expert__fab');
		function set(open) {
			panel.hidden = !open;
			root.classList.toggle('is-open', open);
			Array.prototype.forEach.call(toggles, function (b) { if (b.hasAttribute('aria-expanded')) { b.setAttribute('aria-expanded', open ? 'true' : 'false'); } });
			if (open) { var first = panel.querySelector('a'); if (first) { first.focus({ preventScroll: true }); } }
		}
		Array.prototype.forEach.call(toggles, function (b) {
			b.addEventListener('click', function () {
				var open = panel.hidden;
				set(open);
				if (!open && fab && getComputedStyle(fab).display !== 'none') { fab.focus(); }
			});
		});
		document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && !panel.hidden) { set(false); if (fab) { fab.focus(); } } });
		document.addEventListener('click', function (e) { if (!panel.hidden && !root.contains(e.target)) { set(false); } });
		root.addEventListener('click', function (e) { if (e.target === root) { set(false); } });

		var talk = document.getElementById('demo');
		var book = root.querySelector('[data-mg-expert-book]');
		if (talk && book) {
			book.addEventListener('click', function (e) {
				e.preventDefault();
				set(false);
				talk.scrollIntoView({ behavior: 'smooth', block: 'start' });
				var input = talk.querySelector('input');
				if (input) { setTimeout(function () { input.focus({ preventScroll: true }); }, 600); }
			});
		}
		if (talk && 'IntersectionObserver' in window) {
			new IntersectionObserver(function (entries) {
				root.classList.toggle('is-tucked', entries[0].isIntersecting);
			}, { threshold: 0.25 }).observe(talk);
		}
	}

	ready(function () {
		initFlips();
		initCardLinks();
		Array.prototype.forEach.call(document.querySelectorAll('[data-mg-tabs]'), initTabs);
		Array.prototype.forEach.call(document.querySelectorAll('[data-mg-calc]'), initCalc);
		Array.prototype.forEach.call(document.querySelectorAll('[data-mg-form]'), initForm);
		initFaq();
		Array.prototype.forEach.call(document.querySelectorAll('[data-mg-live]'), initLive);
		Array.prototype.forEach.call(document.querySelectorAll('[data-mg-expert]'), initExpert);
	});
})();
