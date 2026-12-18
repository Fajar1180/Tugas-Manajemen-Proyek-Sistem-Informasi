# -*- coding: utf-8 -*-
"""Capture key SIPERPUS UI screenshots for README."""
import os
from playwright.sync_api import sync_playwright

BASE = "http://127.0.0.1:8084"
OUT = os.path.join(os.path.dirname(__file__), "img")
os.makedirs(OUT, exist_ok=True)
CREDS = {"admin": ("admin@siperpus.test", "admin123"), "member": ("member@siperpus.test", "member123")}


def shoot(page, fname, path):
    page.goto(BASE + path, wait_until="networkidle")
    page.wait_for_timeout(400)
    page.screenshot(path=os.path.join(OUT, fname), full_page=False)
    print("OK", fname, page.url)


with sync_playwright() as p:
    browser = p.chromium.launch(headless=True)

    ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
    page = ctx.new_page()
    shoot(page, "01-home.png", "/")
    shoot(page, "02-catalog.png", "/opac?search=")
    ctx.close()

    for role, shots in (("admin", [("03-admin-dashboard.png", "/admin/dashboard"), ("04-admin-books.png", "/admin/books")]),
                        ("member", [("05-member-dashboard.png", "/member/dashboard")])):
        em, pw = CREDS[role]
        ctx = browser.new_context(viewport={"width": 1440, "height": 900}, device_scale_factor=2)
        page = ctx.new_page()
        page.goto(BASE + "/login", wait_until="networkidle")
        page.fill("input[type=email]", em)
        page.fill("input[type=password]", pw)
        page.click("button[type=submit], input[type=submit]")
        page.wait_for_load_state("networkidle")
        assert "login" not in page.url, "login failed for " + role
        for fname, path in shots:
            shoot(page, fname, path)
        ctx.close()
    browser.close()
