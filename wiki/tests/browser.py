"""Run a browser against the local file and a temporary loopback server."""
import argparse
from contextlib import contextmanager
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
from pathlib import Path
import re
from threading import Thread
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright


WIKI = Path(__file__).resolve().parents[1]
NOTE = "geometry/38-erased-records.md"
PROOF = "Neo/Geometry/ErasedRecords.lean"


@contextmanager
def server():
    class Handler(SimpleHTTPRequestHandler):
        def log_message(self, *args):
            pass

    with ThreadingHTTPServer(("127.0.0.1", 0), partial(Handler, directory=str(WIKI.parent))) as http:
        t = Thread(target=http.serve_forever, daemon=True)
        t.start()
        try:
            yield f"http://127.0.0.1:{http.server_port}/wiki/index.html"
        finally:
            http.shutdown()
            t.join()


def visit(page, route):
    page.evaluate("""route => {
        history.replaceState(null, '', '#/' + route);
        window.dispatchEvent(new HashChangeEvent('hashchange'));
    }""", route)


def check_desktop(page):
    find = page.locator
    expect(find(".map-label").first).to_be_visible()
    expect(find("#inspect h2")).to_have_text("Finite geometry")
    find(".map-label", has_text="Fourier reconstruction").click()
    expect(find("#inspect h2")).to_have_text("Fourier reconstruction")
    find('[data-zoom="plus"]').click()
    expect(find('[data-zoom="fit"]')).to_have_text("140%")
    find('[data-zoom="fit"]').click()
    find('[data-expand]').click()
    expect(find('[data-expand]')).to_have_attribute("aria-pressed", "true")
    page.keyboard.press("Escape")
    expect(find('[data-expand]')).to_have_attribute("aria-pressed", "false")
    # Click an exposed point and check that it selects a real file in the inspector.
    point = page.evaluate("""() => {
        for(const p of document.querySelectorAll('[data-dot]')){
          const r=p.getBoundingClientRect(), x=r.x+r.width/2, y=r.y+r.height/2;
          if(document.elementFromPoint(x,y)===p)return {x,y};
        }
    }""")
    assert point
    page.mouse.move(**point)
    expect(find(".map-tip")).to_be_visible()
    page.mouse.click(**point)
    expect(find("#inspect .micro-links")).to_be_visible()
    find(".switch").get_by_text("Tree", exact=True).click()
    expect(find(".tree")).to_be_visible()
    find('[data-topic="@geometry"] > summary').click()
    expect(find('[data-topic="@erasure"] > summary')).to_be_visible()
    find('[data-topic="@erasure"] > summary').click()
    expect(find(f'.tree a[href*="{NOTE}"]').first).to_be_visible()
    find("#tree-expand").click()
    expect(find(".tree details[open]")).to_have_count(0)
    find("#tree-expand").click()
    expect(find(".tree details:not([open])")).to_have_count(0)
    assert find(".tree-file").count() == page.evaluate("""() => NEO_INDEX.graph.nodes.filter(n=>
      n.branch!=='@archive' && (n.digest || n.kind==='question')).length""")

    page.keyboard.press("/")
    expect(find("#query")).to_be_focused()
    find("#query").fill("random_erasure_score")
    find("#query").press("Enter")
    first = find(".result-main").first
    expect(first).to_be_focused()
    expect(first).to_have_attribute("href", re.compile(".*ErasedRecords.lean&at=L[0-9]+"))
    first.press("Enter")
    expect(find(".destination")).to_contain_text("random_erasure_score")
    find(".destination .cited").click()
    expect(find("#query")).to_have_value(re.compile(r"cites:.*random_erasure_score"))
    find(".result-main").first.click()
    expect(find(".symbol-ref.destination")).to_have_text("random_erasure_score")
    find(".symbol-ref.destination").click()
    expect(find(".code-line.destination")).to_contain_text("random_erasure_score")
    find(".reader-side").locator(f'a[href*="{NOTE}"]').first.click()
    expect(find("#page-title")).to_contain_text("38. From possible ambiguity")
    expect(find("#sec-evidence")).to_have_class(re.compile("destination"))
    find(".symbol-ref", has_text="random_erasure_score").first.click()
    expect(find(".destination")).to_contain_text("random_erasure_score")
    page.go_back()
    expect(find("#page-title")).to_contain_text("38. From possible ambiguity")

    find(".reader-top [data-save]").click()
    expect(find(".reader-top [data-save]")).to_have_attribute("aria-pressed", "true")
    page.reload()
    expect(find(".reader-top [data-save]")).to_have_attribute("aria-pressed", "true")
    find('#navigation a[href="#/saved"]').click()
    expect(find(".result-main")).to_have_count(1)
    find(".result-main").click()
    find(".reader-top").get_by_text("Connections", exact=False).click()
    page.get_by_text("Find a path", exact=True).click()
    find("#destination").fill("FINITE_SPECTRUM.md")
    find('#candidates a[href*="to=FINITE_SPECTRUM.md"]').click()
    expect(find(".link-route li").last).to_contain_text("FINITE_SPECTRUM.md")
    assert 2 <= find(".link-route li").count() <= 4
    find('[data-field="direct"]').check()
    expect(find('[data-field="direct"]')).to_be_checked()
    expect(find(".route-edge", has_text="editorial connection")).to_have_count(0)

    find("#guide").click()
    expect(find("#help")).to_be_visible()
    find("#help").get_by_text("in:geometry kind:note", exact=True).click()
    expect(find("#help")).to_be_hidden()
    expect(find("#query")).to_have_value("in:geometry kind:note")
    expect(find(".result-main").first).to_be_visible()
    find("#query").fill('kind:note "affine span"')
    expect(find(".result-count")).to_contain_text("affine span")
    find(".result-main").first.click()
    expect(find("#article mark").first).to_be_visible()
    find("#clear-search").click()
    expect(find("#article mark")).to_have_count(0)
    expect(find("#clear-search")).to_be_hidden()
    find("#query").fill("xyz-no-such-abc987654321")
    expect(find(".blank h2")).to_have_text("No matching sources")
    find("#query").press("Escape")
    expect(find("#article")).to_be_visible()
    visit(page, "archive")
    find(".tree-branch > summary").first.click()
    expect(find(".tree-branch[open] .tree-actions")).to_be_visible()
    find(".context-actions a").first.click()
    expect(find('[data-field="in"]')).to_have_value("@archive")
    expect(find(".result-main").first).to_be_visible()
    assert "archive/" in find(".result-main").first.get_attribute("href")
    visit(page, "questions")
    find(".tabs").get_by_text("Proposed", exact=False).click()
    expect(find(".result .status").first).to_have_text("Proposed")
    find(".result-main").first.click()
    expect(find(".question-sources a").first).to_be_visible()
    find(".question-sources a").first.click()
    expect(find("#article")).to_be_visible()
    visit(page, "read?id=renamed.md")
    expect(find(".blank h2")).to_contain_text("outside the index")


def check_comparison(page):
    find = page.locator
    visit(page, "coverage")
    find("#store-baseline").click()
    expect(find(".compared")).to_contain_text("0 notes")
    page.reload()
    expect(find("#store-baseline")).to_be_disabled()

    def upload(obj):
        find("#old-coverage").set_input_files({"name": "prior.json", "mimeType": "application/json",
                                             "buffer": json.dumps(obj).encode()})

    upload({"revision": 1234567891234567, "topics": {"@all": {}}})
    expect(find("#notice")).to_contain_text("Choose a coverage.json")
    expect(find("#store-baseline")).to_be_disabled()
    archive = page.evaluate("() => JSON.parse(JSON.stringify(NEO_INDEX.coverage))")
    all_row = archive["@all"]
    old = "<old-note>.md"
    all_row["noteIds"].append(old)
    all_row["files"] += 1
    all_row["notes"] += 1
    all_row["missing"]["lean"].extend([old, NOTE])
    all_row["missing"]["script"].append(old)
    all_row["missing"]["symbol"].append(old)
    all_row["leanLinked"] -= 1
    all_row["both"] -= 1
    all_row["questionStates"]["?nonuniform-recovery"] = "deferred"
    upload({"revision": "0123456789abcdef", "topics": archive})
    expect(find(".compared")).to_contain_text("Since 01234567")
    expect(find(".compared")).to_contain_text("-1 notes")
    expect(find(".compared")).to_contain_text("+1 Lean linked")
    find(".baseline summary", has_text="Removed notes").click()
    expect(find(".baseline details[open] code")).to_have_text(old)
    find(".baseline summary", has_text="Gained a Lean link").click()
    expect(find(".baseline a", has_text=NOTE)).to_be_visible()
    find(".baseline summary", has_text="Question changes").click()
    expect(find(".baseline")).to_contain_text("deferred → proposed")
    find("#clear-baseline").click()
    expect(find(".compared")).to_have_count(0)
    find('[data-cov="@geometry"]').click()
    expect(find('[data-child="@geometry"]').first).to_be_visible()
    find('[data-cov="@geometry"]').click()
    expect(find('[data-child="@geometry"]').first).to_be_hidden()
    find('[data-cov="@theory"]').click()
    find('[data-cov="@probes"]').click()
    expect(find('[data-child="@probes"]').first).to_be_visible()
    find('[data-cov="@theory"]').click()
    expect(find('[data-child="@probes"]').first).to_be_hidden()
    find('[data-cov="@theory"]').click()
    expect(find('[data-child="@probes"]').first).to_be_visible()
    count = page.evaluate("() => NEO_INDEX.coverage['@geometry'].missing.script.length")
    if count:
        find('tr:has([data-cov="@geometry"]) .missing[href*="missing%3Ascript"]').click()
        expect(find("#query")).to_have_value("missing:script")
        expect(find('[data-field="in"]')).to_have_value("@geometry")
        expect(find(".result-count")).to_contain_text(str(count)+" result")


def check_mobile(page):
    page.set_viewport_size({"width": 390, "height": 840})
    visit(page, "map?root=%40geometry")
    page.locator("#open-nav").click()
    expect(page.locator("#open-nav")).to_have_attribute("aria-expanded", "true")
    page.locator('#navigation button[data-toggle-topic="@geometry"]').click()
    page.locator('#navigation .side-children a[href*="erasure"]').click()
    expect(page.locator(".lead h1")).to_have_text("Errors & erasures")
    expect(page.locator("#open-nav")).to_have_attribute("aria-expanded", "false")
    assert not page.locator("#workspace").evaluate("el=>el.inert")
    page.locator("#theme").click()
    expect(page.locator("html")).to_have_attribute("data-theme", "dark")
    visit(page, "read?id=" + NOTE)
    page.locator(".mobile-contents summary").click()
    page.locator('.mobile-contents [data-at="evidence"]').click()
    expect(page.locator(".destination")).to_contain_text("Evidence")
    line = page.evaluate("""() => NEO_INDEX.graph.nodes.find(n=>n.id==='Neo/Geometry/ErasedRecords.lean')
                         .symbols.find(s=>s.name.endsWith('.random_erasure_score')).line""")
    visit(page, "read?id=" + PROOF + "&at=L" + str(line))
    expect(page.locator(".destination")).to_be_visible()


def scan_articles(page):
    # WebKit throttles hundreds of rapid same-document navigations. Pace the
    # stress test on that engine, leaving the reader's routing untouched.
    webkit = page.context.browser.browser_type.name == "webkit"
    summary = page.evaluate("""async paced => {
      const errors=[], ids=new Map(NEO_INDEX.graph.nodes.map(n=>[n.id,n]));
      let total=0, equations=0, declarations=0;
      for(const [name,pg] of Object.entries(NEO_INDEX.pages)){
        if(!pg.html)continue;
        if(paced)await new Promise(resolve=>setTimeout(resolve,175));
        const hash='#/read?id='+encodeURIComponent(name);
        if(location.hash!==hash)await new Promise((resolve,reject)=>{
          const timeout=setTimeout(()=>reject(Error('Article navigation timed out '+hash)),2400);
          window.addEventListener('hashchange',()=>{clearTimeout(timeout);resolve();},{once:true});
          location.hash=hash;
        });
        const a=document.querySelector('#article');
        if(!a){errors.push([name,'no article']);continue;}
        total++;
        equations+=a.querySelectorAll('.latex').length;
        declarations+=a.querySelectorAll('.symbol-ref').length;
        if(a.querySelector('.katex-error,.latex:not(:has(.katex))'))errors.push([name,'math failed']);
        for(const m of a.querySelectorAll('msub,msup,msubsup,mfrac,munder,mover,munderover')){
          const expected=['msubsup','munderover'].includes(m.localName)?3:2;
          if(m.children.length!==expected)errors.push([name,'MathML operands',m.localName]);
        }
        if(document.body.scrollWidth>innerWidth || a.scrollWidth>a.clientWidth+4)errors.push([name,'overflow']);
        for(const t of a.querySelectorAll('a')){
          const url=t.getAttribute('href');
          if(!url){errors.push([name,'missing href',t.textContent]);continue;}
          if(!url.startsWith('#/read?'))continue;
          const params=new URLSearchParams(url.split('?')[1]);
          const node=ids.get(params.get('id')), at=params.get('at');
          if(!node)errors.push([name,'missing target',url]);
          if(t.classList.contains('symbol-ref') && !node?.symbols.some(s=>'L'+s.line===at))
            errors.push([name,'no such declaration',url]);
          if(node?.headings && at && !node.headings.some(h=>h.id===at))
            errors.push([name,'missing heading',url]);
        }
        for(const t of a.querySelectorAll('img'))if(!t.getAttribute('src'))errors.push([name,'missing image']);
      }
      return {total,equations,declarations,errors};
    }""", webkit)
    errors = summary.pop("errors")
    print("Rendered articles", summary, flush=True)
    assert not errors, errors[:10]
    assert min(summary.values()) > 0


def scan_layout(page):
    webkit = page.context.browser.browser_type.name == "webkit"
    routes = ["map","map?root=%40geometry","map?root=%40theory","map?root=%40fourier",
              "map?root=%40features","map?root=%40studies","map?root=%40collisions",
              "map?root=%40probes","map?root=%40spectral","questions","tree","archive",
              "tree?id=%40erasure","coverage","search?q=affine+span","search?q=random_erasure_score",
              "read?id=" + NOTE,"read?id=" + PROOF,"links?id=" + NOTE + "&to=FINITE_SPECTRUM.md",
              "read?id=theory/README.md","about","saved"]
    errors = []
    widths = [320,360,390,480,600,735,768,900,921,1024,1180,1366,1600]
    for width in widths:
        page.set_viewport_size({"width": width, "height": 875})
        errors.extend(page.evaluate("""async ([routes,paced])=>{
          const errors=[];
          await document.fonts.ready;
          for(const route of routes){
            if(paced)await new Promise(resolve=>setTimeout(resolve,175));
            if(location.hash!=='#/'+route)await new Promise((resolve,reject)=>{
              const timeout=setTimeout(()=>reject(Error('Navigation timed out '+innerWidth+' '+route)),2400);
              window.addEventListener('hashchange',()=>{clearTimeout(timeout);resolve();},{once:true});
              location.hash='#/'+route;
            });
            if(document.body.scrollWidth>innerWidth+1)errors.push([innerWidth,route,'horizontal overflow']);
            if(route==='coverage'){
              for(const bar of document.querySelectorAll('.meter-wrap')){
                if(!bar.offsetWidth)continue;
                if(bar.offsetWidth<65 || bar.scrollWidth>bar.offsetWidth+1)
                  errors.push([innerWidth,route,'meter width',bar.offsetWidth,bar.scrollWidth]);
              }
            }
            if(!route.startsWith('map'))continue;
            const field=document.querySelector('.map-field').getBoundingClientRect();
            const rects=Array.from(document.querySelectorAll('.map-label,.zoom,.map-expand,.map-legend'))
              .map(el=>[el.innerText || el.className,el.getBoundingClientRect()]);
            for(const [i,[name,r]] of rects.entries()){
              if(r.left<field.left-1 || r.top<field.top-1 || r.right>field.right+1 || r.bottom>field.bottom+1)
                errors.push([innerWidth,route,name,'outside map']);
              for(const [other,s] of rects.slice(i+1)){
                if(r.right>s.left+1 && r.left<s.right-1 && r.top<s.bottom-1 && r.bottom>s.top+1)
                  errors.push([innerWidth,route,name,'overlaps',other]);
              }
            }
          }
          return errors;
        }""", [routes, webkit]))
    print("Layout checks",len(routes)*len(widths),"views",len(errors),"errors",flush=True)
    assert not errors, errors[:20]


def exercise(browser, url, all_views=False):
    page = browser.new_page(viewport={"width": 1350, "height": 900}, color_scheme="light")
    page.set_default_timeout(5000)
    errors = []

    def local_request(route):
        target = urlsplit(route.request.url)
        if target.scheme in ("file", "data") or target.netloc == urlsplit(url).netloc:
            route.continue_()
        else:
            errors.append(("non-local request", route.request.url))
            route.abort()

    page.route("**/*", local_request)
    page.on("pageerror", lambda error: errors.append(str(error)))
    page.on("console", lambda msg: errors.append(msg.text) if msg.type == "error" else None)
    page.on("response", lambda r: errors.append([r.url,r.status]) if r.status >= 400 else None)
    try:
        page.goto(url)
        page.evaluate("document.fonts.ready")
        check_desktop(page)
        check_comparison(page)
        if all_views:
            scan_articles(page)
            scan_layout(page)
        check_mobile(page)
        assert not errors, errors[:10]
        print(urlsplit(url).scheme, "navigation, live search, coverage and backlinks passed", flush=True)
    except Exception:
        print("Current URL",page.url,"browser errors",errors[:5])
        raise
    finally:
        page.close()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--engine", choices=["chromium", "firefox", "webkit"], default="chromium")
    parser.add_argument("--quick", action="store_true", help="Skip the article and viewport sweeps.")
    args = parser.parse_args()
    with sync_playwright() as playwright:
        browser = getattr(playwright, args.engine).launch()
        try:
            exercise(browser, (WIKI / "index.html").as_uri(), all_views=not args.quick)
            with server() as url:
                exercise(browser, url)
        finally:
            browser.close()
