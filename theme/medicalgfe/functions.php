<?php
/**
 * MedicalGFE child theme (parent: Hello Elementor).
 *
 * - Loads the parent theme, Inter font, design system CSS and interactive JS.
 * - Adds homepage SEO: title, meta description, Open Graph and JSON-LD schema.
 *
 * Page content itself is built in Elementor (see /elementor/homepage.json).
 */

if ( ! defined( 'ABSPATH' ) ) {
	exit;
}

define( 'MGFE_VERSION', '1.6.0' );

/**
 * Shared site facts, used by the schema markup.
 * Keep in sync with the homepage copy.
 */
function mgfe_facts() {
	return array(
		'name'        => 'MedicalGFE',
		'description' => 'Virtual Good Faith Exams for California med spas and wellness clinics. $25 per completed exam, $0 monthly, no medical director retainer.',
		'price'       => '25',
		'currency'    => 'USD',
		'area'        => 'California',
		'email'       => 'info@medicalgfe.com',
		'phone'       => '+1-510-422-5558',
		'tagline'     => 'Good Faith Exams, Cleared',
		'sms'         => true, // Set to false if the phone number cannot receive text messages.
		'login_url'   => '#log-in', // Clinic portal login, once the app exists.
		'faqs'        => array(
			array( 'What is a Good Faith Exam?', 'A medical evaluation by a licensed clinician before a patient receives certain aesthetic, injectable or wellness treatments.' ),
			array( 'Who performs the exams?', 'Independent California-licensed MDs, NPs and PAs, via secure telehealth.' ),
			array( 'How quickly is the GFE signed?', 'Clinical review is typically completed within 24–48 hours after the patient finishes intake.' ),
			array( 'What does it cost?', '$25 per completed exam. No monthly subscription, no setup fee and no medical director retainer.' ),
			array( 'Do you sign a BAA?', 'Yes. A Business Associate Agreement is signed at onboarding.' ),
			array( 'Which states do you serve?', 'California. Practices in other states should review their own state’s requirements.' ),
		),
	);
}

/** Styles and scripts. */
add_action( 'wp_enqueue_scripts', function () {
	$dir = get_stylesheet_directory_uri();

	wp_enqueue_style( 'hello-elementor', get_template_directory_uri() . '/style.css', array(), null );
	wp_enqueue_style( 'mgfe-fonts', 'https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=Plus+Jakarta+Sans:wght@600;700;800&display=swap', array(), null );
	// Load after Elementor's own CSS so the design system wins.
	$deps = array( 'hello-elementor' );
	if ( wp_style_is( 'elementor-frontend', 'registered' ) ) {
		$deps[] = 'elementor-frontend';
	}
	wp_enqueue_style( 'mgfe-main', $dir . '/assets/css/main.css', $deps, MGFE_VERSION );
	wp_enqueue_script( 'mgfe-main', $dir . '/assets/js/main.js', array(), MGFE_VERSION, array( 'in_footer' => true, 'strategy' => 'defer' ) );
}, 20 );

/** Font preconnect for faster first paint. */
add_filter( 'wp_resource_hints', function ( $urls, $relation ) {
	if ( 'preconnect' === $relation ) {
		$urls[] = 'https://fonts.googleapis.com';
		$urls[] = array( 'href' => 'https://fonts.gstatic.com', 'crossorigin' );
	}
	return $urls;
}, 10, 2 );

/** Shield favicon when no Site Icon has been set in the Customizer. */
add_action( 'wp_head', function () {
	if ( ! has_site_icon() ) {
		printf( "<link rel=\"icon\" type=\"image/svg+xml\" href=\"%s\">\n", esc_url( get_stylesheet_directory_uri() . '/assets/img/logo-mark.svg' ) );
	}
}, 2 );

/**
 * SEO data for a treatment page, stored as post meta "_mgfe_seo" (JSON) when the page is created.
 * Keys: title, description, service, name, faqs [[question, answer], ...].
 */
function mgfe_page_seo() {
	if ( ! is_page() || is_front_page() ) {
		return null;
	}
	$raw = get_post_meta( get_queried_object_id(), '_mgfe_seo', true );
	$seo = $raw ? json_decode( $raw, true ) : null;
	return is_array( $seo ) ? $seo : null;
}

/** <title> for the homepage and treatment pages. */
add_filter( 'pre_get_document_title', function ( $title ) {
	if ( is_front_page() ) {
		return 'Virtual Good Faith Exams for California Med Spas | $25 per Exam | MedicalGFE';
	}
	$seo = mgfe_page_seo();
	if ( $seo && ! empty( $seo['title'] ) ) {
		return $seo['title'];
	}
	return $title;
} );

/** Meta description, Open Graph and JSON-LD on treatment pages. */
add_action( 'wp_head', function () {
	$seo = mgfe_page_seo();
	if ( ! $seo || defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) ) {
		return;
	}
	$f    = mgfe_facts();
	$home = home_url( '/' );
	$url  = get_permalink();

	printf( "<meta name=\"description\" content=\"%s\">\n", esc_attr( $seo['description'] ) );
	printf( "<link rel=\"canonical\" href=\"%s\">\n", esc_url( $url ) );
	printf( "<meta property=\"og:type\" content=\"website\">\n<meta property=\"og:title\" content=\"%s\">\n<meta property=\"og:description\" content=\"%s\">\n<meta property=\"og:url\" content=\"%s\">\n",
		esc_attr( $seo['title'] ), esc_attr( $seo['description'] ), esc_url( $url ) );

	$faq = array();
	foreach ( (array) ( $seo['faqs'] ?? array() ) as $qa ) {
		$faq[] = array( '@type' => 'Question', 'name' => $qa[0], 'acceptedAnswer' => array( '@type' => 'Answer', 'text' => $qa[1] ) );
	}
	$graph = array(
		'@context' => 'https://schema.org',
		'@graph'   => array(
			array(
				'@type'       => 'Service',
				'name'        => $seo['service'],
				'serviceType' => 'Telehealth Good Faith Examination',
				'url'         => $url,
				'provider'    => array( '@type' => 'Organization', '@id' => $home . '#organization', 'name' => $f['name'], 'url' => $home ),
				'areaServed'  => array( '@type' => 'State', 'name' => $f['area'] ),
				'offers'      => array( '@type' => 'Offer', 'price' => $f['price'], 'priceCurrency' => $f['currency'], 'description' => 'Per completed exam. No subscription or setup fee.' ),
			),
			array(
				'@type'           => 'BreadcrumbList',
				'itemListElement' => array(
					array( '@type' => 'ListItem', 'position' => 1, 'name' => 'Home', 'item' => $home ),
					array( '@type' => 'ListItem', 'position' => 2, 'name' => 'Treatments', 'item' => $home . '#treatments' ),
					array( '@type' => 'ListItem', 'position' => 3, 'name' => $seo['name'], 'item' => $url ),
				),
			),
			array( '@type' => 'FAQPage', 'mainEntity' => $faq ),
		),
	);
	echo '<script type="application/ld+json">' . wp_json_encode( $graph, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) . "</script>\n";
}, 1 );

/** Meta description, Open Graph and JSON-LD on the homepage. */
add_action( 'wp_head', function () {
	if ( ! is_front_page() ) {
		return;
	}
	// Skip if an SEO plugin already prints these.
	if ( defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' ) ) {
		return;
	}

	$f    = mgfe_facts();
	$url  = home_url( '/' );
	$desc = $f['description'];

	printf( "<meta name=\"description\" content=\"%s\">\n", esc_attr( $desc ) );
	printf( "<link rel=\"canonical\" href=\"%s\">\n", esc_url( $url ) );
	printf( "<meta property=\"og:type\" content=\"website\">\n<meta property=\"og:title\" content=\"%s\">\n<meta property=\"og:description\" content=\"%s\">\n<meta property=\"og:url\" content=\"%s\">\n",
		esc_attr( 'MedicalGFE: Virtual Good Faith Exams for $25' ),
		esc_attr( $desc ),
		esc_url( $url )
	);

	$faq = array();
	foreach ( $f['faqs'] as $qa ) {
		$faq[] = array(
			'@type'          => 'Question',
			'name'           => $qa[0],
			'acceptedAnswer' => array( '@type' => 'Answer', 'text' => $qa[1] ),
		);
	}

	$graph = array(
		'@context' => 'https://schema.org',
		'@graph'   => array(
			array(
				'@type'       => 'Organization',
				'@id'         => $url . '#organization',
				'name'        => $f['name'],
				'slogan'      => $f['tagline'],
				'url'         => $url,
				'logo'        => get_stylesheet_directory_uri() . '/assets/img/logo-mark.svg',
				'email'       => $f['email'],
				'telephone'   => $f['phone'],
				'description' => $desc,
				'contactPoint' => array(
					'@type'       => 'ContactPoint',
					'contactType' => 'sales',
					'email'       => $f['email'],
					'telephone'   => $f['phone'],
					'areaServed'  => 'US-CA',
				),
			),
			array(
				'@type'       => 'Service',
				'name'        => 'Virtual Good Faith Exam (GFE)',
				'serviceType' => 'Telehealth Good Faith Examination',
				'provider'    => array( '@id' => $url . '#organization' ),
				'areaServed'  => array( '@type' => 'State', 'name' => $f['area'] ),
				'audience'    => array( '@type' => 'BusinessAudience', 'audienceType' => 'Med spas and wellness clinics' ),
				'offers'      => array(
					'@type'         => 'Offer',
					'price'         => $f['price'],
					'priceCurrency' => $f['currency'],
					'description'   => 'Per completed exam. No subscription or setup fee.',
				),
			),
			array(
				'@type'      => 'FAQPage',
				'mainEntity' => $faq,
			),
		),
	);

	echo '<script type="application/ld+json">' . wp_json_encode( $graph, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE ) . "</script>\n";
}, 1 );

/** Let Elementor use the theme's font and colors instead of its defaults. */
add_action( 'after_switch_theme', function () {
	update_option( 'elementor_disable_color_schemes', 'yes' );
	update_option( 'elementor_disable_typography_schemes', 'yes' );
} );

/**
 * "Talk to a GFE expert": a floating button with a small panel on desktop and a
 * Call / Text / Talk bar on phones. Printed on every page. To turn it off:
 * add_filter( 'mgfe_show_expert', '__return_false' );
 */
function mgfe_show_expert() {
	return ! is_admin() && apply_filters( 'mgfe_show_expert', true );
}

add_filter( 'body_class', function ( $classes ) {
	if ( mgfe_show_expert() ) {
		$classes[] = 'mg-has-expert';
	}
	return $classes;
} );

add_action( 'wp_footer', function () {
	if ( ! mgfe_show_expert() || ( class_exists( '\\Elementor\\Plugin' ) && isset( \Elementor\Plugin::$instance->preview ) && \Elementor\Plugin::$instance->preview->is_preview_mode() ) ) {
		return;
	}
	$f     = mgfe_facts();
	$tel   = 'tel:' . preg_replace( '/[^0-9+]/', '', $f['phone'] );
	$sms   = 'sms:' . preg_replace( '/[^0-9+]/', '', $f['phone'] );
	$phone = '+1 (510) 422-5558';
	$book  = home_url( '/#demo' );
	?>
<div class="mg-expert" data-mg-expert>
	<div class="mg-expert__panel" id="mg-expert-panel" role="dialog" aria-labelledby="mg-expert-title" hidden>
		<div class="mg-expert__top">
			<strong id="mg-expert-title">Talk to a GFE expert</strong>
			<span>Questions about pricing, treatments or compliance? Pick what works for you.</span>
		</div>
		<div class="mg-expert__list">
			<a class="mg-expert__item" href="<?php echo esc_url( $book ); ?>" data-mg-expert-book><span class="mg-expert__badge"><span class="mg-expert__ic mg-expert__ic--chat"></span></span><span><b>Book a 15-min call</b><small>Short form, we call you back</small></span></a>
			<a class="mg-expert__item" href="<?php echo esc_attr( $tel ); ?>"><span class="mg-expert__badge mg-expert__badge--cyan"><span class="mg-expert__ic mg-expert__ic--phone"></span></span><span><b>Call us</b><small><?php echo esc_html( $phone ); ?></small></span></a>
			<?php if ( $f['sms'] ) : ?>
			<a class="mg-expert__item" href="<?php echo esc_attr( $sms ); ?>"><span class="mg-expert__badge mg-expert__badge--cyan"><span class="mg-expert__ic mg-expert__ic--sms"></span></span><span><b>Send us a text</b><small><?php echo esc_html( $phone ); ?></small></span></a>
			<?php endif; ?>
			<a class="mg-expert__item" href="mailto:<?php echo esc_attr( $f['email'] ); ?>"><span class="mg-expert__badge mg-expert__badge--grey"><span class="mg-expert__ic mg-expert__ic--mail"></span></span><span><b>Email us</b><small><?php echo esc_html( $f['email'] ); ?></small></span></a>
			<div class="mg-expert__client">Already a client? <a href="<?php echo esc_url( $f['login_url'] ); ?>">Log in →</a></div>
		</div>
		<button type="button" class="mg-expert__mclose" data-mg-expert-toggle>Close</button>
	</div>
	<button type="button" class="mg-expert__fab" data-mg-expert-toggle aria-expanded="false" aria-controls="mg-expert-panel"><span class="mg-expert__ic mg-expert__ic--chat"></span><span class="mg-expert__open">Talk to a GFE expert</span><span class="mg-expert__close">Close</span></button>
	<div class="mg-expert__bar">
		<a class="mg-expert__sq" href="<?php echo esc_attr( $tel ); ?>" aria-label="Call us"><span class="mg-expert__ic mg-expert__ic--phone"></span></a>
		<?php if ( $f['sms'] ) : ?>
		<a class="mg-expert__sq" href="<?php echo esc_attr( $sms ); ?>" aria-label="Send us a text"><span class="mg-expert__ic mg-expert__ic--sms"></span></a>
		<?php endif; ?>
		<button type="button" class="mg-expert__talk" data-mg-expert-toggle aria-expanded="false" aria-controls="mg-expert-panel"><span class="mg-expert__ic mg-expert__ic--chat"></span>Talk to a GFE expert</button>
	</div>
</div>
	<?php
} );
