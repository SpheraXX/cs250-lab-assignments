"""Record a silent demo of the "Local (Hugging Face)" verifier in the running app.

Needs: backend on :8000 (two indexed videos), frontend on :5173, installed Google Chrome.
Usage: python record_demo.py OUT_DIR
"""
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

APP = "http://localhost:5173"
OUT = Path(sys.argv[1])
OUT.mkdir(parents=True, exist_ok=True)
W, H = 1440, 900

CAPTION_JS = """
(text) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div');
    el.id = 'demo-caption';
    Object.assign(el.style, {
      position: 'fixed', left: '50%', bottom: '96px', transform: 'translateX(-50%)',
      maxWidth: '980px', padding: '14px 22px', borderRadius: '12px', zIndex: 2147483647,
      background: 'rgba(181,80,26,0.96)', color: '#fff', font: '600 22px/1.35 Segoe UI, Arial',
      boxShadow: '0 6px 24px rgba(0,0,0,.35)', textAlign: 'center', pointerEvents: 'none',
    });
    document.body.appendChild(el);
  }
  el.innerHTML = text;
  el.style.display = text ? 'block' : 'none';
}
"""

TITLE_JS = """
(html) => {
  let el = document.getElementById('demo-title');
  if (!el) {
    el = document.createElement('div');
    el.id = 'demo-title';
    Object.assign(el.style, {
      position: 'fixed', inset: '0', zIndex: 2147483647, display: 'flex', alignItems: 'center',
      justifyContent: 'center', background: '#14213D', color: '#F6F4EE', textAlign: 'center',
      font: '400 26px/1.5 Segoe UI, Arial',
    });
    document.body.appendChild(el);
  }
  el.innerHTML = html;
  el.style.display = html ? 'flex' : 'none';
}
"""


def caption(page, text, hold=0.0):
    page.evaluate(CAPTION_JS, text)
    if hold:
        time.sleep(hold)


def title(page, html, hold=0.0):
    page.evaluate(TITLE_JS, html)
    if hold:
        time.sleep(hold)


def choose_model(page, value, label):
    caption(page, f"Settings → AI model → <b>{label}</b>")
    page.get_by_role("button", name="Settings & Preferences").click()
    time.sleep(1.2)
    page.get_by_label("AI model").select_option(value)
    time.sleep(2.5)
    page.get_by_role("button", name="Save Changes").click()
    time.sleep(0.8)


def search(page, query, hold):
    box = page.get_by_placeholder("How do I prove a statement?")
    box.click()
    box.fill("")
    box.type(query, delay=35)
    with page.expect_response(lambda r: "/api/v1/search" in r.url and r.request.method == "POST",
                              timeout=120000):
        page.get_by_role("button", name="Search", exact=True).click()
    page.wait_for_timeout(1500)   # let the results render
    time.sleep(hold)


def result_count(page):
    import re
    m = re.search(r"(\d+)\s+RESULTS", page.inner_text("main"))
    return int(m.group(1)) if m else 0


with sync_playwright() as p:
    browser = p.chromium.launch(channel="chrome", headless=True)
    ctx = browser.new_context(viewport={"width": W, "height": H},
                              record_video_dir=str(OUT), record_video_size={"width": W, "height": H})
    page = ctx.new_page()
    page.goto(APP)
    page.wait_for_load_state("networkidle")

    title(page, "<div><div style='font:700 44px Segoe UI'>Local (Hugging Face) verifier</div>"
                "<div style='margin-top:14px'>Lab 08 · Group project feature · Nguyen Duc Huy (25125014)</div>"
                "<div style='margin-top:26px;color:#C9D3E6;max-width:900px'>A free cross-encoder from the "
                "Hugging Face Hub re-checks search results on the server's CPU: no API key, no paid API.</div></div>",
          hold=5)
    title(page, "")

    page.get_by_role("button", name="Explore demo corpus in preview mode").click()
    caption(page, "Two lectures are indexed: a 3Blue1Brown neural-network video and a microbiology lecture", hold=4)

    # 1. Before: word-counting check
    choose_model(page, "none", "None (word counting, the old free option)")
    caption(page, "Before: a question the lectures do <b>not</b> cover, with the old word-counting check")
    search(page, "linear regression line of best fit", hold=1)
    n = result_count(page)
    print("none: results for the out-of-domain query =", n)
    caption(page, f"The old check still returns {n} slide{'s' if n != 1 else ''} that "
                  f"{'have' if n != 1 else 'has'} nothing to do with linear regression" if n
            else "The old check returns nothing here too", hold=5)

    # 2. After: Hugging Face cross-encoder
    choose_model(page, "hf_local", "Local (Hugging Face)")
    caption(page, "After: the same question with the Hugging Face cross-encoder")
    search(page, "linear regression line of best fit", hold=1)
    n = result_count(page)
    print("hf_local: results for the out-of-domain query =", n)
    caption(page, "Correct: “No matching moments found”, instead of a wrong slide" if n == 0
            else f"{n} result(s) returned", hold=5)

    caption(page, "A question asked in other words than the slide (no shared keywords)")
    search(page, "making a neuron only light up when the sum is bigger than ten", hold=1)
    caption(page, "Top result: the slide about the bias (−10), with the model's relevance and reason", hold=6)
    page.mouse.wheel(0, 350)
    caption(page, "Lower relevance moments are kept but ranked lower", hold=4)
    page.mouse.wheel(0, -350)

    caption(page, "Jump to the moment in the lecture")
    page.get_by_role("button", name="Jump to 10:49").first.click()
    time.sleep(6)

    caption(page, "")
    title(page, "<div style='max-width:1000px'><div style='font:700 34px Segoe UI;margin-bottom:18px'>"
                "Measured on 19 labelled queries</div>"
                "<table style='margin:auto;font-size:24px;border-collapse:collapse'>"
                "<tr><th style='padding:6px 18px'></th><th style='padding:6px 18px'>Hit@1</th>"
                "<th style='padding:6px 18px'>MRR</th><th style='padding:6px 18px'>Correct “not found”</th></tr>"
                "<tr><td style='padding:6px 18px;text-align:left'>None (word counting)</td><td>0.75</td><td>0.844</td><td>0.67</td></tr>"
                "<tr><td style='padding:6px 18px;text-align:left'><b>Local (Hugging Face)</b></td><td><b>0.81</b></td>"
                "<td><b>0.865</b></td><td><b>1.00</b></td></tr></table>"
                "<div style='margin-top:22px;color:#C9D3E6'>About 0.15 s more per search on a CPU · "
                "threshold 0.01 chosen by a sweep</div></div>", hold=7)

    video = page.video
    ctx.close()
    browser.close()
    print(video.path())
