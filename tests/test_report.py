from pathlib import Path

from bckg.extract import extract
from bckg.questions import View
from bckg.report import render

FIXTURES = Path(__file__).parent / 'fixtures'


def test_report_answers_every_question_without_parameters():
    page = render(View(extract(FIXTURES / 'products.yaml')[0]), title='Fixture <graph>', graph_url='graph.json')
    assert page.startswith('<!doctype html>')
    assert '<title>Fixture &lt;graph&gt;</title>' in page  # titles are escaped
    assert 'id="q-id-collisions"' in page and '1 found' in page  # Alpha and Beta share table extension 50000
    assert 'id="q-contract-coverage"' in page
    assert 'id="q-feature-trace"' not in page  # needs a parameter, listed under "Questions with a parameter"
    assert 'feature_trace' in page
    assert 'href="graph.json"' in page
    assert '<script' not in page and 'http://' not in page  # self-contained


def test_report_intro_legend_and_product_cards():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    default = render(view)
    assert 'class="lead"' in default and 'How to read this page' in default
    assert 'id="products"' in default and '<article class="product"><h3>Alpha</h3>' in default
    assert 'app 50000-50099' in default and 'tests 60000-60099' in default  # the test app is folded into Alpha
    assert 'Tests in <i>Alpha Tests</i> (1 codeunit)' in default
    assert '<h3>Alpha Tests</h3>' not in default and '<b>Alpha Tests</b>' not in default
    assert '2 of 3 tested' in default
    custom = render(view, intro='<p class="lead">Custom intro</p>')
    assert 'Custom intro' in custom and 'built from the AL source of the apps below' not in custom


def test_report_overlap_matrix_and_outro():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    page = render(view, outro='<h2>Next</h2><a class="button" href="https://example.com">Go</a>')
    assert 'class="matrix"' in page and 'Alpha and Beta: 1 standard objects' in page
    assert '<section id="next" class="outro"><h2>Next</h2>' in page
    assert 'id="next"' not in render(view)


def test_report_extra_product_cards():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    page = render(view, extra_products='<article class="product private"><h3>Hidden</h3></article>')
    products = page[page.index('id="products"'):page.index('</section>', page.index('id="products"'))]
    assert products.index('<h3>Beta</h3>') < products.index('<h3>Hidden</h3>')  # after the generated cards


def test_report_outro_with_own_sections_feeds_the_contents():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    page = render(view, outro='<section id="about"><h2>About</h2></section><section id="contact"><h2>Contact</h2></section>')
    assert '<li><a href="#about">About</a></li>' in page and '<li><a href="#contact">Contact</a></li>' in page
    assert 'id="next"' not in page  # not wrapped again


def test_report_skips_questions():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    assert 'id="q-features-without-tests"' in render(view)
    page = render(view, skip=['features_without_tests'])
    assert 'id="q-features-without-tests"' not in page and 'Features without tests' not in page


def test_report_hide_coverage_and_legend_follows_findings():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    full = render(view)
    assert 'of 3 tested' in full and 'A check found something' in full  # Alpha and Beta collide in the fixtures
    portfolio = render(view, hide_coverage=True, skip=['id_collisions', 'field_collisions', 'features_without_tests',
                                                       'contract_coverage'])
    assert 'of 3 tested' not in portfolio and 'features tested' not in portfolio and 'No test app' not in portfolio and 'none documented' not in portfolio
    assert 'A check found something' not in portfolio  # no check on the page found anything
    assert '<dt>Tests</dt><dd>0</dd>' not in portfolio


def test_report_prelude_comes_before_the_products_and_leads_the_contents():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    page = render(view, prelude='<section id="about"><h2>About</h2></section>')
    assert page.index('id="about"') < page.index('id="products"')
    nav = page[page.index('<nav'):page.index('</nav>')]
    assert nav.index('href="#about"') < nav.index('href="#products"')


def test_report_hero_opens_the_page_and_the_prelude_follows_it():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    page = render(view, title='App graph', hero='<div class="pf-hero"><h1>A person</h1></div>',
                  prelude='<section id="projects"><h2>Projects</h2></section>', css='.pf-hero{color:red}',
                  page_title='A person - developer', description='CV and <apps>')
    assert page.index('pf-hero') < page.index('id="projects"') < page.index('<header class="hero">')
    assert '<h2 class="title">App graph</h2>' in page and '<h1>App graph</h1>' not in page  # one h1: the hero's
    assert '<title>A person - developer</title>' in page and 'content="A person - developer"' in page
    assert 'content="CV and &lt;apps&gt;"' in page and '.pf-hero{color:red}</style>' in page
    nav = page[page.index('<nav'):page.index('</nav>')]
    assert 'href="#projects"' not in nav  # the contents list only the graph under a hero
    plain = render(view, title='App graph')
    assert '<h1>App graph</h1>' in plain and '<title>App graph</title>' in plain
    assert 'og:image' not in plain
    shared = render(view, image='https://example.com/preview.png')
    assert '<meta property="og:image" content="https://example.com/preview.png">' in shared
    assert 'summary_large_image' in shared


def test_report_fragments_take_figures_from_the_graph():
    view = View(extract(FIXTURES / 'products.yaml')[0])
    page = render(view, hero='<p>{{product:Alpha:objects}} objects, {{product:Alpha:tests}} tests, '
                             '{{total:objects}} in all, {{found:id_collisions,field_collisions}} collisions, '
                             'axis to {{today:year}}</p>')
    assert '{{' not in page
    assert '<p>5 objects, 2 tests, 8 in all, 2 collisions, axis to 20' in page  # Alpha's test app counts as Alpha's
    try:
        render(view, hero='<p>{{product:Gamma:objects}}</p>')
    except ValueError as error:
        assert 'Gamma' in str(error)
    else:
        raise AssertionError('an unknown product must fail the build')
