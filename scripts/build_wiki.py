#!/usr/bin/env python3
from __future__ import annotations

import hashlib
import html
import json
import os
import re
import textwrap
from datetime import datetime, timezone
from pathlib import Path

from retro_content import handheld_picker, render_retro_body, retro_navigation
from site_content import icon, render_home_body, render_player_body, render_server_body, render_docs_body


SCRIPT_DIR = Path(__file__).resolve().parent
WEBSITE_DIR = SCRIPT_DIR.parent
PUBLIC_ROOT = WEBSITE_DIR / "public_html"
ASSET_DIR = PUBLIC_ROOT / "assets"
IMAGE_DIR = ASSET_DIR / "images"
DOC_CONTENT_DIR = WEBSITE_DIR / "docs" / "content"
SOURCE_DOC_DIR = WEBSITE_DIR / "docs" / "source"
SOURCE_CACHE_DIR = WEBSITE_DIR / ".cache" / "tater-tube-source"
GITHUB_REPO = "https://github.com/TaterTotterson/Tater-Tube-Retro"
LATEST_RELEASE = f"{GITHUB_REPO}/releases/latest"
RETRO_GUIDE = f"{GITHUB_REPO}/blob/main"
APPLE_TV_APP_STORE = "https://apps.apple.com/us/app/tater-tube-player/id6811687667"
GOOGLE_TV_GOOGLE_PLAY = "https://play.google.com/store/apps/details?id=com.tatertotterson.tatertubeplayer"
SERVER_GITHUB_REPO = "https://github.com/TaterTotterson/tater-tube-server"
SERVER_LATEST_RELEASE = f"{SERVER_GITHUB_REPO}/releases/latest"
PLAYER_GITHUB_REPO = "https://github.com/TaterTotterson/Tater-Tube-Player"
PLAYER_SUPPORT = f"{PLAYER_GITHUB_REPO}/issues"
GITHUB_ORG = "https://github.com/TaterTotterson"

NAV_ITEMS = [
    ("player", "Player", "player/index.html"),
    ("server", "Server", "server/index.html"),
    ("retro", "Retro", "retro/index.html"),
    ("docs", "Docs", "docs/index.html"),
]

DOC_SOURCES = [
    ("readme", "Project README", "README.md"),
    ("install", "Install Guide", "INSTALL.md"),
    ("building", "Build Guide", "BUILDING.md"),
]

MODULES = [
    {
        "title": "The Tube",
        "image": "usenet.png",
        "text": "Browse your movies and shows, continue where you left off, or tune into your server’s shared Tube TV channels.",
        "chips": ["Movies & TV", "Tube TV", "Continue Watching"],
    },
    {
        "title": "Over The Air",
        "image": "over-the-air.png",
        "text": "Direct HDHomeRun playback with no guide screen. Pick OTA and it tunes like an old TV, with up/down channel changes and a channel OSD.",
        "chips": ["HDHomeRun", "Live TV", "Old-TV OSD"],
    },
    {
        "title": "Public Access",
        "image": "public-access.png",
        "text": "Add YouTube playlists in Tater Tube Server or choose one from Playlist Shop. Open a video or use TV Mode for shuffled playlist channels.",
        "chips": ["YouTube playlists", "Playlist Shop", "TV Mode"],
    },
    {
        "title": "Tape Deck",
        "image": "tape-deck.png",
        "text": "Play albums from your server with the Mixtape player, live visuals, a queue, shuffle, and repeat. Supported handhelds can pulse their lights with music.",
        "chips": ["Server music", "Mixtape", "Audio visualizer"],
    },
    {
        "title": "Game Center",
        "image": "game-center.png",
        "text": "Browse games from your server, download supported ROMs and console games, and launch them from Retro. Compatible players can sync saves.",
        "chips": ["ROM library", "Xbox games", "Xbox 360 GoD", "Switch games"],
    },
    {
        "title": "Tater’s Picks",
        "image": "retro/tater-picks.webp",
        "text": "When Tater Core is linked to your server, browse illustrated Watch and Play suggestions. Supported players can hear Tater’s spoken picks.",
        "chips": ["Watch & Play", "Generated artwork", "Optional voice"],
    },
    {
        "title": "PC Link",
        "image": "pc-link.png",
        "text": "Pair with a computer running Sunshine through Moonlight and stream its games and apps to Retro.",
        "chips": ["Sunshine", "Moonlight", "Game Streaming"],
    },
]

IMAGE_DOWNLOADS = [
    {
        "key": "crt-ntsc",
        "title": "Pi 4 NTSC Composite",
        "summary": "For North American/Japanese CRTs using composite video through the Pi 4 AV jack.",
        "chips": ["Pi 4", "CRT", "NTSC"],
    },
    {
        "key": "crt-pal",
        "title": "Pi 4 PAL Composite",
        "summary": "For PAL CRTs. Same app defaults, with PAL composite output configured at boot.",
        "chips": ["Pi 4", "CRT", "PAL"],
    },
    {
        "key": "pi5-hdmi-auto",
        "title": "Pi 5 HDMI Auto",
        "summary": "For modern HDMI screens. The image uses the display's preferred EDID mode.",
        "chips": ["Pi 5", "HDMI", "Auto"],
    },
]

CONSOLE_DOWNLOADS = [
    {
        "key": "xbox",
        "title": "Original Xbox",
        "summary": "Copy the complete app folder to an Xbox apps drive and launch default.xbe. Add your own emulators to the named folders.",
        "chips": ["Homebrew Xbox", "XBE", "ZIP"],
        "eyebrow": "Console app",
        "download_label": "Download Xbox ZIP",
    },
    {
        "key": "xbox360",
        "title": "Xbox 360",
        "summary": "Copy the complete app folder to Hdd1:/Apps and launch default.xex from a homebrew dashboard. Keep the bundled companion folders together.",
        "chips": ["Homebrew Xbox 360", "XEX", "ZIP"],
        "eyebrow": "Console app",
        "download_label": "Download Xbox 360 ZIP",
    },
]

SWITCH_DOWNLOAD = {
    "key": "switch",
    "title": "Nintendo Switch",
    "summary": "Extract the complete ZIP to the SD card root, then launch Retro from the homebrew menu. Includes the app and selected RetroArch cores.",
    "chips": ["Original Switch / Lite / OLED", "Homebrew", "ZIP"],
    "eyebrow": "Switch app",
    "download_label": "Download Switch ZIP",
}

def escape(value: object) -> str:
    return html.escape(str(value), quote=True)


def asset_version(filename: str) -> str:
    return hashlib.sha256((ASSET_DIR / filename).read_bytes()).hexdigest()[:12]


def ensure_dirs() -> None:
    for path in [
        PUBLIC_ROOT,
        ASSET_DIR,
        IMAGE_DIR,
        PUBLIC_ROOT / "player",
        PUBLIC_ROOT / "retro",
        PUBLIC_ROOT / "modules",
        PUBLIC_ROOT / "images",
        PUBLIC_ROOT / "server",
        PUBLIC_ROOT / "setup",
        PUBLIC_ROOT / "api",
        PUBLIC_ROOT / "privacy",
        PUBLIC_ROOT / "wiki",
        PUBLIC_ROOT / "docs",
    ]:
        path.mkdir(parents=True, exist_ok=True)


def page_base(depth: int) -> str:
    return "../" * depth


def nav_html(base: str, active: str, *, retro_home: bool = False) -> str:
    links = []
    for key, label, href in NAV_ITEMS:
        class_name = "nav-link is-active" if key == active else "nav-link"
        current = ' aria-current="page"' if key == active and (key != "retro" or retro_home) else ''
        links.append(f'<a class="{class_name}" href="{base}{href}"{current}>{escape(label)}</a>')
    links.append(
        f'<a class="nav-link nav-link-github" href="{GITHUB_ORG}" target="_blank" rel="noreferrer">{icon("github")}GitHub</a>'
    )
    return "\n".join(links)


def page_template(
    title: str,
    description: str,
    body: str,
    *,
    nav_key: str,
    depth: int = 0,
    theme: str = "retro",
    retro_section: str | None = None,
) -> str:
    base = page_base(depth)
    css_version = asset_version("site.css")
    refresh_version = asset_version("refresh.css")
    js_version = asset_version("site.js")
    retro_home = nav_key == "retro" and title.startswith("Tater Tube Retro |")
    is_retro = theme == "retro"
    style = f'<link rel="stylesheet" href="{base}assets/retro.css?v={asset_version("retro.css")}">' if is_retro else ""
    social_image = "retro/boot.webp" if is_retro else "og-modern.png"
    theme_color = "#15101a" if is_retro else "#17191b"
    section_nav = retro_navigation(retro_section) if retro_section is not None else ""
    breadcrumb = ""
    if not retro_home and nav_key not in {"home", "player", "server", "docs"}:
        breadcrumb_href, breadcrumb_name = ("retro/index.html", "Tater Tube Retro") if is_retro else ("docs/index.html", "Tater Tube docs")
        breadcrumb = (
            f'<div class="docs-breadcrumb"><a href="{base}{breadcrumb_href}">{breadcrumb_name}</a>'
            f'<span aria-hidden="true">/</span><span>{escape(title.split("|")[0].strip())}</span></div>'
        )
    return textwrap.dedent(f"""\
        <!DOCTYPE html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <meta name="description" content="{escape(description)}">
          <meta name="theme-color" content="{theme_color}">
          <meta property="og:type" content="website">
          <meta property="og:title" content="{escape(title)}">
          <meta property="og:description" content="{escape(description)}">
          <meta property="og:image" content="https://tatertube.tv/assets/images/{social_image}">
          <meta name="twitter:card" content="summary_large_image">
          <title>{escape(title)}</title>
          <link rel="icon" type="image/png" href="{base}assets/images/player-mascot.png">
          <link rel="preload" href="{base}assets/fonts/nunito-latin-variable.woff2" as="font" type="font/woff2" crossorigin>
          <link rel="stylesheet" href="{base}assets/site.css?v={css_version}">
          <link rel="stylesheet" href="{base}assets/refresh.css?v={refresh_version}">{style}
          <script src="{base}assets/site.js?v={js_version}" defer></script>
        </head>
        <body class="{escape(theme)}-page redesigned-page" data-page="{escape(nav_key)}">
          <a class="skip-link" href="#main-content">Skip to content</a>
          <header class="site-header">
            <a class="brand" href="{base}index.html" aria-label="Tater Tube home"><img src="{base}assets/images/tater-tube-logo-modern.png" alt="Tater Tube" width="1413" height="783"></a>
            <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu <span aria-hidden="true">☰</span></button>
            <nav class="site-nav" id="site-nav" aria-label="Main navigation">{nav_html(base, nav_key, retro_home=retro_home)}</nav>
          </header>
          <main id="main-content" tabindex="-1">{section_nav}{breadcrumb}{body}</main>
          <footer class="site-footer">
            <div class="footer-main"><div class="footer-brand"><a href="{base}index.html" aria-label="Tater Tube home"><img src="{base}assets/images/tater-tube-logo-modern.png" alt="Tater Tube" width="1413" height="783" loading="lazy"></a><p>Homegrown media.<br>Extra personality.</p></div><div class="footer-column"><h2>Get comfortable</h2><a href="{base}server/index.html">Get the server</a><a href="{base}player/index.html">Get the player</a><a href="{base}retro/index.html">Tater Tube Retro</a></div><div class="footer-column"><h2>A little guidance</h2><a href="{base}docs/index.html">All guides</a><a href="{base}server/guide.html">Server setup</a><a href="{base}setup/index.html">Retro setup</a></div><div class="footer-column"><h2>Say hello</h2><a href="{PLAYER_GITHUB_REPO}">Player on GitHub</a><a href="{SERVER_GITHUB_REPO}">Server on GitHub</a><a href="{PLAYER_SUPPORT}">Ideas &amp; issues</a><a href="https://taterassistant.com">Meet Tater Assistant</a></div></div>
            <div class="footer-bottom"><p>Your media. Your kind of TV.</p><a href="{base}privacy/index.html">Player privacy</a><a href="#">Back to top</a></div>
          </footer>
        </body>
        </html>
    """)


def write_page(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")


def chip(label: str) -> str:
    return f'<span class="chip">{escape(label)}</span>'


def action_link(label: str, href: str, *, secondary: bool = False) -> str:
    class_name = "button button-secondary" if secondary else "button"
    return f'<a class="{class_name}" href="{escape(href)}">{escape(label)}</a>'


def apple_tv_store_button(label: str = "Get it for Apple TV") -> str:
    return (
        f'<a class="button button-app-store" href="{APPLE_TV_APP_STORE}" target="_blank" rel="noreferrer">'
        '<span class="app-store-button-brand" aria-hidden="true">App Store</span>'
        f'<span>{escape(label)}</span>'
        "</a>"
    )


def google_tv_store_button(label: str = "Get it for Google TV") -> str:
    return (
        f'<a class="button button-google-play" href="{GOOGLE_TV_GOOGLE_PLAY}" target="_blank" rel="noreferrer">'
        '<span class="google-play-button-brand" aria-hidden="true">Google Play</span>'
        f'<span>{escape(label)}</span>'
        "</a>"
    )


def command_box(command: str, label: str = "Terminal") -> str:
    return (
        '<div class="command-box">\n'
        '  <div class="command-head">\n'
        f"    <span>{escape(label)}</span>\n"
        '    <button type="button" data-copy-code>Copy</button>\n'
        "  </div>\n"
        f"  <pre><code>{escape(command.strip())}</code></pre>\n"
        "</div>\n"
    )


def simple_card(title: str, text: str, chips: list[str] | None = None) -> str:
    chip_html = f'<div class="chip-row">{"".join(chip(item) for item in chips or [])}</div>' if chips else ""
    return textwrap.dedent(
        f"""\
        <article class="info-card">
          <h3>{escape(title)}</h3>
          <p>{escape(text)}</p>
          {chip_html}
        </article>
        """
    )


def module_card(module: dict[str, object], base: str = "") -> str:
    chips = "".join(chip(item) for item in module.get("chips", []))
    return textwrap.dedent(
        f"""\
        <article class="module-card">
          <img src="{base}assets/images/{escape(module["image"])}" alt="">
          <h3>{escape(module["title"])}</h3>
          <p>{escape(module["text"])}</p>
          <div class="chip-row">{chips}</div>
        </article>
        """
    )


def retro_download_card(image: dict[str, object]) -> str:
    chips = "".join(chip(item) for item in image.get("chips", []))
    return textwrap.dedent(
        f"""\
        <article class="download-card" data-release-card data-release-asset="{escape(image["key"])}" data-download-label="{escape(image.get("download_label", "Download image"))}">
          <div>
            <span class="eyebrow">{escape(image.get("eyebrow", "Ready image"))}</span>
            <h3>{escape(image["title"])}</h3>
            <p>{escape(image["summary"])}</p>
            <div class="chip-row">{chips}</div>
          </div>
          <dl class="download-meta">
            <div>
              <dt>Version</dt>
              <dd data-release-version>Latest</dd>
            </div>
            <div>
              <dt>File</dt>
              <dd data-release-file>Checking latest release...</dd>
            </div>
            <div>
              <dt>Size</dt>
              <dd data-release-size>--</dd>
            </div>
          </dl>
          <div class="release-actions">
            <a class="button" href="{LATEST_RELEASE}" target="_blank" rel="noreferrer" data-download-link>Open latest release</a>
            <a class="button button-secondary" href="{LATEST_RELEASE}" target="_blank" rel="noreferrer" data-release-card-link>Release notes</a>
          </div>
        </article>
        """
    )


def product_links() -> dict[str, str]:
    return {
        "server": SERVER_GITHUB_REPO,
        "server_release": SERVER_LATEST_RELEASE,
        "player": PLAYER_GITHUB_REPO,
        "player_release": f"{PLAYER_GITHUB_REPO}/releases/latest",
        "apple": APPLE_TV_APP_STORE,
        "google": GOOGLE_TV_GOOGLE_PLAY,
    }


def render_home_page() -> str:
    return page_template(
        "Tater Tube | Your media. Your kind of TV.",
        "Meet Tater Tube: your self-hosted media server and friendly player for movies, shows, and your own TV channels.",
        render_home_body(product_links()), nav_key="home", theme="modern",
    )


def render_player_page() -> str:
    return page_template(
        "Player | Tater Tube",
        "Get Tater Tube Player for Apple TV, Google TV, Android TV, or Linux. Pair with your own Tater Tube Server and settle in with your favorites.",
        render_player_body(product_links()), nav_key="player", depth=1, theme="modern",
    )


def render_server_page() -> str:
    return page_template(
        "Server | Tater Tube",
        "A home for your movies, shows, music, and channels. Set up Tater Tube Server on your Mac, Linux server, or NAS.",
        render_server_body(product_links()), nav_key="server", depth=1, theme="modern",
    )


def render_docs_page() -> str:
    return page_template(
        "Docs | Tater Tube",
        "Find setup guides for Tater Tube Server, Player, Raspberry Pi Retro, and more.",
        render_docs_body(), nav_key="docs", depth=1, theme="modern",
    )

def render_privacy_page() -> str:
    body = f"""
    <section class="section privacy-hero">
      <div class="privacy-hero-copy">
        <span class="eyebrow">Privacy at Tater Tube</span>
        <h1>Your media stays <strong class="title-accent">yours.</strong></h1>
        <p>Tater Tube Player connects to the Tater Tube Server you choose. Tater Totterson AI LLC does not receive your media library, viewing activity, or pairing credential.</p>
        <div class="privacy-principles" aria-label="Privacy summary">
          <span>No Tater account</span>
          <span>No advertising</span>
          <span>No analytics or tracking</span>
        </div>
      </div>
      <aside class="privacy-summary" aria-labelledby="privacy-summary-title">
        <span class="privacy-date">Effective September 13, 2026</span>
        <h2 id="privacy-summary-title">The short version</h2>
        <ul class="privacy-checklist">
          <li>Your player talks directly to your server.</li>
          <li>Settings and artwork caches remain on your device.</li>
          <li>Optional services are chosen and configured by the server owner.</li>
          <li>Tater Tube Player does not sell personal information.</li>
        </ul>
      </aside>
    </section>

    <section class="section privacy-layout">
      <nav class="privacy-nav" aria-label="Privacy policy sections">
        <strong>On this page</strong>
        <a href="#scope">Scope</a>
        <a href="#local-data">Data on your device</a>
        <a href="#server">Your server</a>
        <a href="#optional-services">Optional services</a>
        <a href="#media">Your media</a>
        <a href="#platforms">Platform services</a>
        <a href="#choices">Your choices</a>
        <a href="#contact">Questions</a>
      </nav>

      <article class="privacy-policy">
        <section id="scope">
          <span class="privacy-section-number">01</span>
          <h2>Scope</h2>
          <p>This policy describes how Tater Tube Player handles information on supported platforms, including Linux, Apple TV, and Google TV. Tater Tube Player is a client for a Tater Tube Server selected and operated by the user.</p>
          <p>The Player does not require a Tater account and does not include advertising, behavioral analytics, or tracking technology. Tater Totterson AI LLC does not collect personal information through the Player.</p>
        </section>

        <section id="local-data">
          <span class="privacy-section-number">02</span>
          <h2>Data kept on your device</h2>
          <p>To remain paired and load quickly, the Player stores the server address, player name, server-issued pairing credential, artwork, catalog responses, and viewing state on the device.</p>
          <p>Apple TV pairing credentials are stored in the system Keychain. Other supported platforms use operating-system-protected application settings. These records are not sent to Tater Totterson AI LLC.</p>
        </section>

        <section id="server">
          <span class="privacy-section-number">03</span>
          <h2>Communication with your server</h2>
          <p>The Player sends its pairing credential, playback capabilities, catalog requests, playback requests, and viewing progress directly to the Tater Tube Server selected by the user. That server may record normal network and playback logs under the server owner's control.</p>
          <p>Authenticated requests are not forwarded to a different host or port during a redirect. Private-network servers may use local HTTP; servers outside the local network must use HTTPS.</p>
        </section>

        <section id="optional-services">
          <span class="privacy-section-number">04</span>
          <h2>Optional services</h2>
          <p>Features such as Discover, metadata matching, and Tater Picks appear only when the server owner configures their related services. Requests for those features are handled by the user's Tater Tube Server according to the settings chosen by its owner.</p>
          <p>Tater Picks may use a local AI model or an external AI provider configured by the server owner. The Player communicates with the user's server, not directly with an AI provider. Any independently configured provider is governed by its own privacy policy.</p>
        </section>

        <section id="media">
          <span class="privacy-section-number">05</span>
          <h2>Your media</h2>
          <p>Tater Tube Player does not upload, host, or redistribute the user's media. Video, audio, artwork, metadata, and live-channel information are requested from the user's Tater Tube Server. The server owner controls that server, its media, its logs, and any services connected to it.</p>
        </section>

        <section id="platforms">
          <span class="privacy-section-number">06</span>
          <h2>Platform services</h2>
          <p>Apple, Google, and other distribution platforms may independently process account, installation, device, purchase, or usage information under their own privacy policies. Tater Tube Player does not use platform account information for advertising or analytics.</p>
        </section>

        <section id="choices">
          <span class="privacy-section-number">07</span>
          <h2>Your choices and local data</h2>
          <p>Choose Disconnect or Forget Server in the Player to remove its saved pairing information and cached content. Uninstalling the app removes its remaining application data according to the platform's normal behavior.</p>
          <p>Information retained by the user's server or an optional service must be managed by the server owner or through that service.</p>
        </section>

        <section id="changes">
          <span class="privacy-section-number">08</span>
          <h2>Changes to this policy</h2>
          <p>If Tater Tube Player's privacy practices change, this page will be updated and the effective date above will be revised. App-store privacy disclosures will also be updated when required.</p>
        </section>

        <section id="contact" class="privacy-contact">
          <span class="privacy-section-number">09</span>
          <h2>Questions</h2>
          <p>For privacy or support questions, contact Tater Totterson AI LLC through the Tater Tube Player issue tracker.</p>
          <a class="button button-secondary" href="{PLAYER_SUPPORT}" target="_blank" rel="noreferrer">Open the support tracker</a>
        </section>
      </article>
    </section>
    """
    return page_template(
        "Privacy | Tater Tube Player",
        "Learn how Tater Tube Player handles pairing information, local caches, playback activity, and connections to your own Tater Tube Server.",
        body,
        nav_key="privacy",
        depth=1,
        theme="modern",
    )


def render_retro_page() -> str:
    return page_template(
        "Tater Tube Retro | Watch, listen and play",
        "A pixel-art player for movies, Tube TV, music, and games on Raspberry Pi, handhelds, Steam Deck, Linux, original Xbox, Xbox 360, and Nintendo Switch.",
        render_retro_body(),
        nav_key="retro",
        depth=1,
    )


def render_modules_page() -> str:
    cards = "\n".join(module_card(module, "../") for module in MODULES)
    body = f"""
    <section class="section">
      <div class="section-head">
        <h1>Retro modules</h1>
        <p>Choose a section from the home screen. One server pairing brings your movies, shows, music, games and YouTube playlists together. Over The Air and PC Link connect directly to your tuner and computer.</p>
      </div>
      <div class="grid module-grid">
        {cards}
      </div>
    </section>

    <section class="section">
      <div class="section-head"><h2>Find something to watch or play</h2></div>
      <div class="grid grid-3">
        {simple_card("Tube TV", "Tune into a shared schedule from Tater Tube Server. Surf channels with Up and Down, open TaterText on channel 100, or tune to channel 999 for the scrolling Tater Guide.")}
        {simple_card("Public Access TV Mode", "Turn playlists shared by the server into shuffled channels. Add playlists under Library → YouTube in the server dashboard.")}
        {simple_card("Tater’s Picks", "Link optional Tater Core to the server for illustrated Watch and Play suggestions based on your viewing and game history. Voice narration is available on supported players.")}
      </div>
    </section>
    <section class="section" id="offline">
      <div class="section-head">
        <h2>Take movies, episodes, and games offline</h2>
        <p>Open Settings → Sync Offline to choose items, then press Y to download or install them with progress. Offline Library shows only videos and games already on that device, grouped under The Tube and Game Center.</p>
      </div>
      <p>When the server returns, Retro sends saved watch progress and play history. Clearing offline data removes downloaded videos and selections; it keeps installed games and saves.</p>
      <a class="text-link" href="../setup/index.html#offline">Set up offline sync →</a>
    </section>
    <section class="section">
      <div class="section-head"><h2>Set up your controller</h2>
        <p>Test and remap controls under Settings → Gamepad → Controller Setup. In Game Center, select a system or game and press the button beside Controls to change how the D-pad and stick work.</p>
      </div>
      <a class="text-link" href="{RETRO_GUIDE}/README.md#everyday-controls">See the controls guide</a>
    </section>
    """
    return page_template(
        "Retro modules | Tater Tube",
        "Explore the current Tater Tube Retro modules for movies, television, music, games, YouTube, and PC streaming.",
        body,
        nav_key="retro",
        depth=1,
        retro_section="modules",
    )


def render_images_page() -> str:
    cards = "\n".join(retro_download_card(image) for image in IMAGE_DOWNLOADS)
    console_cards = "\n".join(retro_download_card(image) for image in CONSOLE_DOWNLOADS)
    switch_card = retro_download_card(SWITCH_DOWNLOAD)
    handhelds = handheld_picker(LATEST_RELEASE, f"{RETRO_GUIDE}/HANDHELDS.md#install-and-update")
    body = f"""
    <section class="section">
      <div class="section-head">
        <h1>Get Tater Tube Retro</h1>
        <p>Choose an image for Raspberry Pi or handheld, an installer for Steam Deck or Linux, or an app ZIP for Xbox or Switch.</p>
      </div>
      <div class="latest-release-panel" data-latest-release>
        <div>
          <span class="release-label">Latest published Retro release</span>
          <strong data-release-tag>GitHub releases</strong>
          <span data-release-status>Download links update when the release is published.</span>
        </div>
        <a class="button button-secondary" href="{LATEST_RELEASE}" data-release-link>Open release &amp; notes</a>
      </div>
    </section>

    <section class="section" id="pi-images">
      <div class="section-head">
        <h2>Raspberry Pi</h2>
        <p>Choose the image for your display. Back up the SD card before writing it with Raspberry Pi Imager or balenaEtcher.</p>
      </div>
      <div class="grid download-grid">{cards}</div>
    </section>

    <section class="section" id="handhelds">
      <div class="section-head">
        <h2>Anbernic and TrimUI handhelds</h2>
        <p>Choose the exact model. On handhelds with two card slots, boot the image from TF1/INT. On the first boot, Retro prepares the card and restarts.</p>
      </div>
      {handhelds}
    </section>

    <section class="section" id="steam-linux">
      <div class="section-head">
        <h2>Steam Deck and Linux</h2>
        <p>Keep at least 4 GB free for installation. On Steam Deck, switch to Desktop Mode first.</p>
      </div>
      <div class="retro-device-grid retro-installers">
        <article class="retro-download-panel">
          <h3>Steam Deck</h3>
          <p>Download and open <code>Install-Tater-Tube.desktop</code>. Then find Tater Tube in Library → Non-Steam in Gaming Mode.</p>
          <a class="button" href="{LATEST_RELEASE}/download/Install-Tater-Tube.desktop">Download Steam Deck installer</a>
        </article>
        <article class="retro-download-panel">
          <h3>Linux PC (x86-64)</h3>
          <p>Download the shell installer and run it in your regular account. Add <code>--no-add-to-steam</code> for an applications-menu entry.</p>
          <a class="button" href="{LATEST_RELEASE}/download/install-steam-deck.sh">Download Linux installer</a>
        </article>
      </div>
      <p><a class="text-link" href="{RETRO_GUIDE}/docs/STEAM-DECK-INSTALL.md">Steam Deck and Linux installation guide</a></p>
    </section>

    <section class="section" id="xbox-consoles">
      <div class="section-head">
        <h2>Original Xbox and Xbox 360</h2>
        <p>These apps run on homebrew-enabled consoles. Download the complete ZIP for your console and pair Retro with your Tater Tube Server.</p>
      </div>
      <div class="grid download-grid retro-installers">{console_cards}</div>
      <p>Bring your own games, ROMs, and any required BIOS files. The Xbox ZIP includes empty folders for your emulators. The Xbox 360 ZIP includes Salvia for ROMs and MoonX360 for PC Link.</p>
      <div class="action-row">
        <a class="text-link" href="{RETRO_GUIDE}/platforms/xbox/README.md">Original Xbox setup guide</a>
        <a class="text-link" href="{RETRO_GUIDE}/platforms/xbox360/README.md">Xbox 360 setup guide</a>
      </div>
    </section>

    <section class="section" id="nintendo-switch">
      <div class="section-head">
        <h2>Nintendo Switch</h2>
        <p>For a homebrew-enabled original Switch, Switch Lite, or Switch OLED. Download the complete ZIP and extract it to the root of the SD card.</p>
      </div>
      <div class="grid download-grid retro-installers">{switch_card}</div>
      <p>Launch Retro from the homebrew menu, then pair your server. Switch games and classic ROMs use Game Center; selected RetroArch cores are included. Games, ROMs, and BIOS files come from your own collection.</p>
      <a class="text-link" href="{RETRO_GUIDE}/platforms/switch/README.md#get-started">Nintendo Switch setup guide →</a>
    </section>

    <section class="section">
      <h2>Already installed?</h2>
      <p>On Pi, handhelds, Steam Deck, and Linux, open Settings → System → Check For Updates. On Xbox, Xbox 360, and Switch, open Settings → Software Update. Read the <a href="{RETRO_GUIDE}/README.md#upgrading-to-20">Retro 2.0 upgrade guide</a> if you’re coming from 1.x.</p>
      {action_link("Go to setup", "../setup/index.html")}
    </section>
    """
    return page_template(
        "Retro Downloads | Tater Tube",
        "Download Tater Tube Retro for Raspberry Pi, handhelds, Steam Deck, Linux, original Xbox, Xbox 360, and Nintendo Switch.",
        body, nav_key="retro", depth=1, retro_section="downloads",
    )


def render_server_guide_page() -> str:
    docker_compose = """services:
  tater-tube-server:
    image: ghcr.io/tatertotterson/tater-tube-server:latest
    container_name: tater-tube-server
    ports:
      - "8080:8080"
    volumes:
      - /mnt/user/appdata/tater-tube-server/config:/config
      - /mnt/user/media/movies:/media/movies:ro
      - /mnt/user/media/tv:/media/tv:ro
    restart: unless-stopped"""
    nvidia_compose = """services:
  tater-tube-server:
    image: ghcr.io/tatertotterson/tater-tube-server:latest
    gpus: all
    environment:
      NVIDIA_DRIVER_CAPABILITIES: all
    volumes:
      - /path/to/tater-tube-server/config:/config"""
    linux_gpu_compose = """services:
  tater-tube-server:
    image: ghcr.io/tatertotterson/tater-tube-server:latest
    devices:
      - /dev/dri:/dev/dri
    volumes:
      - /path/to/tater-tube-server/config:/config"""
    body = f"""
    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Your self-hosted media foundation</span>
        <h1>Tater Tube Server</h1>
        <p>Bring your movies, shows, music, discovery feeds, and personal live channels into one server. Every paired Tater Tube Player gets the same library, watch progress, Tube TV lineup, and playback options.</p>
        <div class="latest-release-panel" data-latest-release data-release-repo="TaterTotterson/tater-tube-server">
          <div>
            <span class="release-label">Latest server release</span>
            <strong data-release-tag>Checking...</strong>
            <span data-release-status>Server release information loads from GitHub.</span>
          </div>
          <a class="button button-secondary" href="{SERVER_LATEST_RELEASE}" target="_blank" rel="noreferrer" data-release-link>Open release</a>
        </div>
      </div>
      <div class="grid grid-3">
        {simple_card("Tube TV", "Build automatic and custom channels from local media, then tune the same scheduled lineup from every paired Tater Tube player.", ["Shared Schedule", "Guide", "TaterText"])}
        {simple_card("Stream + Local", "Use Newznab Stream for releases and Local Media for movies, series, music, resume playback, and category browsing.", ["Newznab", "Local Media", "Music"])}
        {simple_card("Pair Players", "Create short-lived PINs in the web UI, give players friendly names, and revoke or rename them later.", ["PIN", "Rename", "Dashboard"])}
      </div>
    </section>

    <section class="section split-section" id="macos-server">
      <div class="split-copy">
        <span class="eyebrow">Native macOS app</span>
        <h2>Run the server from your Mac's menu bar.</h2>
        <p>On an Apple Silicon Mac with macOS 14 or newer, download the DMG, drag Tater Tube Server to Applications, and open it. The app starts the server, opens the dashboard the first time, and keeps everyday controls in its own menu bar icon—no Docker or Terminal setup required.</p>
        <div class="chip-row">
          {chip("Apple Silicon")}
          {chip("macOS 14+")}
          {chip("VideoToolbox")}
          {chip("Automatic Updates")}
        </div>
        <div class="action-row">
          {action_link("Download the macOS app", SERVER_LATEST_RELEASE)}
          {action_link("Compare install options", "#server-downloads", secondary=True)}
        </div>
        {command_box("~/Library/Application Support/Tater Tube Server", "Persistent server data")}
      </div>
      <figure class="mac-server-panel">
        <img src="../assets/images/server-mascot-modern-v6.png" alt="Tater mascot beside a home media server representing the native Tater Tube Server Mac app">
        <figcaption>The app bundles the dashboard, FFmpeg, ffprobe, and Apple VideoToolbox hardware encoding.</figcaption>
      </figure>
    </section>

    <section class="section split-section" id="docker-setup">
      <div class="split-copy">
        <span class="eyebrow">Docker + Unraid</span>
        <h2>Prefer a container? Start with the latest image.</h2>
        <p>Docker remains the recommended path for Linux servers and NAS systems. The web UI runs on port 8080, and login is disabled by default so setup is quick on a trusted home network.</p>
        {command_box("docker pull ghcr.io/tatertotterson/tater-tube-server:latest", "Docker pull")}
        {command_box(docker_compose, "docker-compose.yml")}
        <div class="action-row">
          {action_link("Configure GPU access", "#hardware-acceleration", secondary=True)}
        </div>
      </div>
      <figure class="image-panel">
        <img src="../assets/images/tater-tube-logo.png" alt="Tater Tube logo">
        <figcaption>Open <code>http://SERVER-IP:8080</code> after the container starts.</figcaption>
      </figure>
    </section>

    <section class="section split-section">
      <div class="split-copy">
        <span class="eyebrow">Tube TV</span>
        <h2>A shared, scheduled channel lineup built from your library.</h2>
        <p>The server plans the timeline ahead so every paired player sees the same program or commercial at the same moment. Automatic channels use library metadata for genres, decades, movies, and series; custom channels can include movies, entire series, seasons, or individual episodes and can claim a specific VCR-style channel number.</p>
        <div class="chip-row">
          {chip("Automatic channels")}
          {chip("Editable custom channels")}
          {chip("Assigned channel numbers")}
          {chip("Shared timeline")}
        </div>
      </div>
      <figure class="image-panel">
        <img src="../assets/images/usenet.png" alt="Tater mascot for The Tube">
        <figcaption>Tube TV appears above Stream and Local when enabled on the server.</figcaption>
      </figure>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Station details</span>
        <h2>Commercial breaks, channel logos, a guide, and TaterText are part of the schedule.</h2>
      </div>
      <div class="grid grid-3">
        {simple_card("Commercial Library", "Upload local commercial videos into server categories. Tube TV selects only enabled categories, avoids repeats until the pool is exhausted, and keeps logos off during breaks.", ["Local Uploads", "Categories", "No Repeat"])}
        {simple_card("Channel Logos", "Choose a logo and its screen corner for each custom channel. Automatic channels can select fitting station marks from the bundled TV logo catalog.", ["Watermark", "Four Corners", "Per Channel"])}
        {simple_card("Guide + TaterText", "Channel 999 is a time-synced scrolling guide. High channel pages provide authentic blocky TaterText screens for status, now playing, server information, and controls.", ["CH 999", "Pages 100-888", "VCR Style"])}
      </div>
    </section>

    <section class="section" id="server-downloads">
      <div class="section-head">
        <span class="eyebrow">Downloads</span>
        <h2>Choose the native Mac app or Docker.</h2>
        <p>Both editions run the same Tater Tube Server and dashboard. Pick the DMG for a guided Mac experience or the multi-architecture container for Linux, Unraid, and other NAS systems.</p>
      </div>
      <div class="grid download-grid">
        <article class="download-card">
          <div>
            <span class="eyebrow">Recommended on Mac</span>
            <h3>macOS App</h3>
            <p>A signed and notarized menu-bar app with the server, FFmpeg, VideoToolbox hardware encoding, and built-in updates included.</p>
            <div class="chip-row">{chip("Apple Silicon")}{chip("macOS 14+")}{chip("DMG")}</div>
          </div>
          <div class="release-actions">
            <a class="button" href="{SERVER_LATEST_RELEASE}" target="_blank" rel="noreferrer">Download from latest release</a>
            <a class="button button-secondary" href="#macos-server">Setup details</a>
          </div>
        </article>
        <article class="download-card">
          <div>
            <span class="eyebrow">Linux + NAS</span>
            <h3>Docker Image</h3>
            <p>Multi-architecture container image for amd64 and arm64 hosts.</p>
            <div class="chip-row">{chip("Docker")}{chip("amd64")}{chip("arm64")}</div>
          </div>
          {command_box("docker pull ghcr.io/tatertotterson/tater-tube-server:latest", "Pull latest")}
          <div class="release-actions">
            <a class="button" href="https://github.com/users/TaterTotterson/packages/container/package/tater-tube-server" target="_blank" rel="noreferrer">Open package</a>
          </div>
        </article>
        <article class="download-card">
          <div>
            <span class="eyebrow">Persistent data</span>
            <h3>Your Server Data Stays Put</h3>
            <p>Settings, player tokens, metadata, playback history, Tube TV schedules, commercial uploads, and working cache remain outside the app or container.</p>
            <dl class="download-meta">
              <div><dt>macOS</dt><dd><code>~/Library/Application Support/Tater Tube Server</code></dd></div>
              <div><dt>Docker</dt><dd>Map a host folder to <code>/config</code></dd></div>
            </dl>
          </div>
          <div class="release-actions">
            <a class="button button-secondary" href="{SERVER_GITHUB_REPO}" target="_blank" rel="noreferrer">Server GitHub</a>
          </div>
        </article>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Local Media</span>
        <h2>Add your media folders, then scan from the dashboard.</h2>
        <p>On macOS, add native paths such as <code>/Users/you/Movies</code>. With Docker, mount host folders into the container and use paths like <code>/media/movies</code>. Scanned metadata powers library browsing, Continue Watching, Tape Deck music, automatic channels, and the custom channel builder.</p>
      </div>
      <div class="grid grid-3">
        {simple_card("Movies", "Scans titles, dates, genres, duration, and artwork into a browsable movie library.", ["Movies", "Metadata", "Resume"])}
        {simple_card("TV Shows", "Browses by series, season, and episode while tracking the next episode and current resume point.", ["Series", "Seasons", "Continue Watching"])}
        {simple_card("Music + Folders", "Provides server albums to Tape Deck and can also preserve a source folder's directory structure.", ["Music", "Tape Deck", "Folders"])}
      </div>
      <p>Automatic scans check new movies, shows, and albums for missing artwork and fill older gaps in small batches. Add a TMDB API key under <strong>Artwork &amp; metadata</strong> for movie and TV lookups. Give the server write access to media folders if you want it to save artwork beside the files.</p>
    </section>

    <section class="section" id="game-library">
      <div class="section-head">
        <h2>Share games with Retro</h2>
        <p>In <strong>Library → Game library</strong>, select a ROM folder and optional BIOS folder, then choose <strong>Save and scan</strong>. Match the system folder once, including when each game has its own subfolder.</p>
        <p>Under <strong>Scanning &amp; covers</strong>, turn on Libretro lookup and download missing covers to save box art in each system’s Tater Tube folder. That folder needs to be writable. Retro downloads games and can sync compatible saves through the server.</p>
        <p>Game Library also recognizes original Xbox ISO, XISO, CSO, and CCI files, plus Xbox 360 Games on Demand and Arcade packages. Console players can download supported games from the server. TaterPak can package complete Xbox 360 GoD sets; eligible ISOs are converted to GoD before packing when the converter is available.</p>
      </div>
      {action_link("Game Library guide", f"{SERVER_GITHUB_REPO}/blob/main/docs/GAME-LIBRARY.md", secondary=True)}
    </section>

    <section class="section" id="youtube">
      <div class="section-head">
        <h2>Share YouTube playlists with Retro</h2>
        <p>Under <strong>Library → YouTube</strong>, paste a public or unlisted playlist link, or add <strong>Public Access Starter</strong> from Playlist Shop. Paired Retro players see those playlists in Public Access and can tune into shuffled playlist channels.</p>
      </div>
      {action_link("YouTube setup guide", f"{SERVER_GITHUB_REPO}#youtube", secondary=True)}
    </section>

    <section class="section" id="tracking">
      <div class="section-head">
        <span class="eyebrow">Dashboard + Activity</span>
        <h2>See what every player is doing.</h2>
        <p>The dashboard shows paired players, active streams, and recent game activity. Queue → Playback activity keeps video and game history together. Video rows show watch progress and conversion details; game rows show the player and time played.</p>
      </div>
      <div class="grid grid-3">
        {simple_card("Named Players", "Name each paired box for its room, then rename or revoke it from the server.", ["PIN Pairing", "Friendly Names"])}
        {simple_card("Active Streams", "See each player’s title and current progress. When a seek preview is available, it updates along with playback.", ["Now Playing", "Seek Previews"])}
        {simple_card("Playback Activity", "Review local, Tube TV, Newznab, and game sessions in one history view. Filter Games to see play time instead of video progress.", ["Videos", "Games", "Play time"])}
      </div>
    </section>

    <section class="section hardware-setup-section" id="hardware-acceleration">
      <div class="section-head">
        <span class="eyebrow">Hardware acceleration</span>
        <h2>Give Docker the GPU access it needs.</h2>
        <p>Direct-play titles do not need transcoding, but incompatible media, Tube TV, and AI processing depend on the server seeing the correct hardware. Recreate the container after changing these settings.</p>
        <p>For original Xbox and Xbox 360, the server prepares Xvid video for console playback. It also converts detected HDR movies, episodes, and Tube TV segments to SDR. Keep FFmpeg available to the server; see the <a href="{SERVER_GITHUB_REPO}/blob/main/docs/SERVER-GUIDE.md#console-hdr-playback">console video guide</a>.</p>
      </div>
      <div class="grid grid-2 hardware-platform-grid">
        <article class="hardware-platform-card">
          <span class="platform-badge is-first">NVIDIA</span>
          <h3>NVENC plus local AI processing</h3>
          <p>Install the NVIDIA driver and Container Toolkit on the host—or the NVIDIA Driver plugin on Unraid—then expose the GPU and its complete video and graphics capabilities.</p>
          {command_box(nvidia_compose, "Docker Compose")}
          <div class="hardware-platform-notes">
            <p><strong>Unraid:</strong> set <b>Extra Parameters</b> to <code>--gpus all</code> and add <code>NVIDIA_DRIVER_CAPABILITIES=all</code> as a variable.</p>
            <p><code>--runtime=nvidia</code> is optional compatibility support for older setups; current NVIDIA Container Toolkit installations normally need only <code>--gpus all</code>.</p>
            <p>The image automatically selects NVIDIA's headless EGL Vulkan path when the injected GLX path cannot initialize AI processing.</p>
          </div>
        </article>
        <article class="hardware-platform-card">
          <span class="platform-badge">Intel + AMD</span>
          <h3>Quick Sync, VAAPI, and Vulkan</h3>
          <p>Expose the host's DRM devices so the server can reach Intel or AMD hardware encoding and compatible Vulkan processing paths.</p>
          {command_box(linux_gpu_compose, "Docker Compose")}
          <div class="hardware-platform-notes">
            <p><strong>Unraid:</strong> add a Device with <code>/dev/dri</code> as both the host and container path.</p>
            <p>Leave Hardware Device blank unless a specific render node such as <code>/dev/dri/renderD129</code> is required.</p>
          </div>
        </article>
      </div>
      <div class="grid grid-3 hardware-step-grid">
        {simple_card("1. Recreate", "Apply the updated Compose or Unraid settings by recreating the container, not only restarting the old one.", ["Container", "GPU Access"])}
        {simple_card("2. Detect Transcoding", "Open Hardware Transcoding, run Auto Detect, confirm the encoder says Ready, and save the selection.", ["NVENC", "VAAPI", "QSV"])}
        {simple_card("3. Detect Upscaling", "Open Upscaling and run Auto Detect separately to test Standard scaling, Vulkan, and every bundled AI model.", ["Vulkan", "AI Models", "Fallbacks"])}
      </div>
    </section>

    <section class="section ai-upscaling-section" id="ai-upscaling">
      <div class="ai-upscaling-copy">
        <span class="eyebrow">Experimental · Local processing</span>
        <h2>Give lower-resolution video a sharper path to the big screen.</h2>
        <p>When the connected TV has more pixels than the source, Tater Tube Server can enhance compatible video with optional GPU-accelerated AI upscaling. Everything runs on your server, so paired players benefit without an app update or sending your media anywhere else.</p>
        <div class="chip-row">
          {chip("Runs locally")}
          {chip("Auto Detect")}
          {chip("Movies + animation")}
          {chip("Safe fallbacks")}
        </div>
        <div class="ai-upscaling-flow" aria-label="AI upscaling process">
          <div>
            <strong><span>01</span> Check</strong>
            <p>Auto Detect tests Standard scaling, the GPU path, and every bundled AI model.</p>
          </div>
          <div>
            <strong><span>02</span> Match</strong>
            <p>Choose FSRCNNX for general video or Anime4K and ArtCNN for animated detail.</p>
          </div>
          <div>
            <strong><span>03</span> Keep playing</strong>
            <p>If AI is unavailable, the server steps down through compatible models to Standard.</p>
          </div>
        </div>
        <p class="ai-upscaling-note"><strong>Built for choice, not guesswork.</strong> AI upscaling is optional and experimental. Compatibility and real-time speed depend on the GPU, drivers, source resolution, and current server load.</p>
      </div>
      <figure class="ai-upscaling-panel">
        <img src="../assets/images/ai-upscaling-mascot.webp" alt="Tater mascot transforming a blocky low-resolution video into a crisp high-resolution picture with local AI processing">
        <figcaption>Compatible SDR video can be enhanced locally at up to 2× while automatic fallbacks protect playback.</figcaption>
      </figure>
    </section>
    """
    return page_template(
        "Server setup guide | Tater Tube",
        "Tater Tube Server setup for the native macOS app, Docker, Tube TV, local libraries, Newznab Stream, player pairing, activity, hardware transcoding, and optional AI upscaling.",
        body,
        nav_key="server",
        depth=1,
        theme="modern",
    )


def render_setup_page() -> str:
    body = f"""
    <section class="section">
      <div class="section-head">
        <h1>Set up Tater Tube Retro</h1>
        <p>Install Retro for your device, connect it to your network, then pair it with the server that hosts your library.</p>
      </div>
      <div class="retro-device-grid">
        <a href="../images/index.html#pi-images"><h3>Raspberry Pi</h3><p>Flash the image for your display. Choose NTSC or PAL on composite Pi 4, or HDMI Auto on Pi 5.</p><span>Pi downloads →</span></a>
        <a href="../images/index.html#handhelds"><h3>Handhelds</h3><p>Use the image for your exact model. Follow first-boot setup and connect to Wi-Fi.</p><span>Handheld downloads →</span></a>
        <a href="../images/index.html#steam-linux"><h3>Steam Deck &amp; Linux</h3><p>Use the installer for Steam Deck or x86-64 Linux. On Steam Deck, install in Desktop Mode.</p><span>Desktop installers →</span></a>
        <a href="../images/index.html#xbox-consoles"><h3>Original Xbox</h3><p>Copy the app to an Xbox apps drive, then launch default.xbe.</p><span>Xbox download →</span></a>
        <a href="../images/index.html#xbox-consoles"><h3>Xbox 360</h3><p>Copy the complete app to Hdd1:/Apps and launch it from a homebrew dashboard.</p><span>Xbox 360 download →</span></a>
        <a href="../images/index.html#nintendo-switch"><h3>Nintendo Switch</h3><p>Extract the ZIP to the SD card and start Retro from the homebrew menu.</p><span>Switch download →</span></a>
      </div>
    </section>

    <section class="section" id="nintendo-switch">
      <div class="section-head">
        <h2>Set up Retro on Nintendo Switch</h2>
        <p>Use a homebrew-enabled original Switch, Switch Lite, or Switch OLED.</p>
      </div>
      <ol class="setup-steps">
        <li>Download the complete Switch ZIP and extract it to the root of your SD card. It includes Retro and selected RetroArch cores.</li>
        <li>Open <code>sdmc:/switch/tater-tube-retro/tater-tube-retro-switch.nro</code> from the homebrew menu and pair your server.</li>
        <li>Use Game Center for your own Switch games and ROMs. In Settings, you can optionally turn on Game Activity, Boot Logo, or Boot to Retro.</li>
      </ol>
      <p><strong>Boot to Retro</strong> replaces the Switch HOME menu only when you enable it. To return to the normal HOME menu, turn Boot to Retro Off in Retro’s Settings and fully restart the Switch.</p>
      <a class="text-link" href="{RETRO_GUIDE}/platforms/switch/README.md#get-started">Read the full Switch guide →</a>
    </section>

    <section class="section" id="xbox-consoles">
      <div class="section-head">
        <h2>Set up Retro on Xbox</h2>
        <p>Download the complete ZIP for your console. Keep the folders and files beside the launcher when copying or updating Retro.</p>
      </div>
      <div class="retro-device-grid retro-installers">
        <article class="retro-download-panel">
          <h3>Original Xbox</h3>
          <p>Copy <code>Tater-Tube-Retro-Xbox</code> to <code>E:\\apps</code> or an apps folder on F: or G:, then launch <code>default.xbe</code>. Add your own emulators to the empty, named folders in the app. The ZIP also includes the Sunshine PC Link client.</p>
          <a class="text-link" href="{RETRO_GUIDE}/platforms/xbox/README.md">Xbox installation and emulator guide →</a>
        </article>
        <article class="retro-download-panel">
          <h3>Xbox 360</h3>
          <p>Copy <code>Tater-Tube-Retro-Xbox360</code> to <code>Hdd1:/Apps</code>, then launch <code>default.xex</code> from a homebrew dashboard. Keep the bundled Salvia and MoonX360 folders beside Retro. Tater Guide is optional in Settings.</p>
          <a class="text-link" href="{RETRO_GUIDE}/platforms/xbox360/README.md">Xbox 360 installation and games guide →</a>
        </article>
      </div>
      <p>After first launch, enter your server address and pair with a six-digit code. Game Center can download supported games and ROMs from your server. Xbox 360 also lists installed Games on Demand, Arcade, and Indie titles. On both Xbox consoles, Settings → Install Drive lets you choose where new native games go; Automatic remains the default.</p>
    </section>

    <section class="section" id="offline">
      <div class="section-head">
        <h2>Sync for offline use</h2>
        <p>Offline Library and Sync Offline are in Settings on every Retro device.</p>
      </div>
      <ol class="setup-steps">
        <li>While connected to your server, open <strong>Settings → Sync Offline</strong>. Select the movies, individual episodes, games, or ROMs you want to keep.</li>
        <li>Press <strong>Y → Sync selected</strong>. Retro shows progress while the server prepares videos and the device downloads or installs each item.</li>
        <li>Open <strong>Settings → Offline Library</strong> when you are away from the server. The Tube shows downloaded movies and episodes; Game Center shows installed games. Empty systems, shows, and seasons stay hidden.</li>
      </ol>
      <p>Watch progress and game play history saved offline are sent when the server reconnects. On the main Sync Offline screen, press <strong>X → Clear offline data</strong> to remove downloaded videos and clear selections after confirmation. Installed games and saves stay on the device. Retro’s usual game cleanup may remove its oldest played installs later if space is needed.</p>
      <a class="text-link" href="{RETRO_GUIDE}/README.md#games-and-storage">Read the full Offline Library guide →</a>
    </section>

    <section class="section" id="pair">
      <div class="section-head">
        <h2>Connect your server</h2>
        <p>Install Tater Tube Server on your Mac, computer or NAS.</p>
      </div>
      <ol class="setup-steps">
        <li>Add your movies, shows and music in <strong>Library → Media libraries</strong>. Use <strong>Game library</strong> for ROMs and BIOS files and <strong>YouTube</strong> for playlists.</li>
        <li>In the server dashboard, open <strong>Players → Pair player → Create code</strong>.</li>
        <li>On Retro, enter the server address and six-digit code. If you skipped setup, open <strong>Settings → Tater Tube Server</strong> from the home screen.</li>
      </ol>
      <p>On Raspberry Pi, you can also open <code>http://YOUR-PI-IP:24024/setup</code> from a phone or computer on the same network.</p>
      <div class="action-row">
        {action_link("Server setup guide", "../server/guide.html")}
        {action_link("Full Retro setup guide", f"{RETRO_GUIDE}/README.md#connect-your-media", secondary=True)}
      </div>
    </section>

    <section class="section retro-pairing">
      <div class="section-intro">
        <h2>Update from inside Retro</h2>
        <p>Open <strong>Settings → System → Check For Updates</strong> on Pi, handhelds, Steam Deck, or Linux. On Xbox, Xbox 360, or Switch, use <strong>Settings → Software Update</strong>. Retro checks for GitHub updates in the background and shows an update notice by the clock.</p>
        <p>For the first console install, copy the complete ZIP. On Switch, GitHub updates refresh Retro and any optional support you have enabled. On Xbox and Xbox 360, companion app folders may need to be copied from a newer ZIP separately.</p>
        <p>If you’re upgrading from 1.x, add those libraries and playlists to the server first. Local and RetroNAS saves stay in their original locations. See the upgrade guide for the new Steam installer and save details.</p>
        <a class="text-link" href="{RETRO_GUIDE}/README.md#upgrading-to-20">Read the Retro 2.0 upgrade guide</a>
      </div>
      <img src="../assets/images/retro/boot.webp" alt="Tater Tube Retro's pixel-art boot logo on a black background" width="1050" height="591" loading="lazy">
    </section>
    """
    return page_template(
        "Retro Setup | Tater Tube",
        "Install, pair and update Tater Tube Retro on Pi, handhelds, Steam Deck, Linux, original Xbox, Xbox 360, and Nintendo Switch.",
        body, nav_key="retro", depth=1, retro_section="setup",
    )


def render_api_page() -> str:
    endpoints = """GET  /api/v1/status
POST /api/v1/player/play-pause
POST /api/v1/player/pause
POST /api/v1/player/resume
POST /api/v1/player/stop
POST /api/v1/player/seek          {"position_ms": 60000}
POST /api/v1/player/skip-forward  {"offset_ms": 30000}
POST /api/v1/player/skip-back     {"offset_ms": -10000}
POST /api/v1/player/volume-up
POST /api/v1/player/volume-down
POST /api/v1/player/mute
POST /api/v1/player/key           {"key": "LEFT", "repeat": 1}
POST /api/v1/library/search       {"query": "batman", "types": ["movie", "show", "game"], "limit": 10}
POST /api/v1/library/launch       {"id": "ITEM_ID_FROM_SEARCH"}"""
    server_endpoints = """GET  /api/tater/server
POST /api/tater/players/pair
GET  /api/tater/tv/lineup
GET  /api/tater/streams/active"""
    body = f"""
    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Tater Tube Retro</span>
        <h1>Retro API</h1>
        <p>The Pi image exposes a small local HTTP API on port 24024. It is meant for companion apps, remote controls, and future voice-assistant bridges.</p>
      </div>
      {command_box("curl http://tatertube.local:24024/api/v1/status", "Status check")}
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Useful endpoints</span>
        <h2>Player, key, search, and launch calls.</h2>
      </div>
      {command_box(endpoints, "API surface")}
      <p>Set <code>TATER_TUBE_API_TOKEN</code> to require <code>Authorization: Bearer &lt;token&gt;</code> or <code>X-TaterTube-Token: &lt;token&gt;</code>.</p>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Server API</span>
        <h2>Tater Tube Server exposes player-facing endpoints on port 8080.</h2>
        <p>The player uses the server API for pairing, The Tube catalog, Tube TV lineup and guide data, Newznab discovery, local libraries, resume state, playback activity, stream launch, and local playback URLs.</p>
      </div>
      {command_box(server_endpoints, "Player-facing server API")}
      <div class="grid grid-3">
        {simple_card("Tube TV", "Players request the shared lineup and guide, then tune the scheduled item at its current timeline position.", ["Lineup", "Guide", "Tune"])}
        {simple_card("Library State", "The server supplies local metadata, durations, Continue Watching, next episodes, and playback progress.", ["Local", "Resume", "Duration"])}
        {simple_card("Authorized Players", "Pairing exchanges a short-lived PIN for a revocable player token used by later server requests.", ["PIN", "Token", "Revoke"])}
      </div>
      <div class="action-row">
        {action_link("Server setup", "../server/index.html")}
        {action_link("Server GitHub", SERVER_GITHUB_REPO, secondary=True)}
      </div>
    </section>
    """
    return page_template(
        "Retro API | Tater Tube",
        "Tater Tube player and server APIs for controls, pairing, Tube TV, library state, search, and media launch.",
        body,
        nav_key="retro",
        depth=1,
        retro_section="api",
    )


def slugify(text: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return slug or "section"


def convert_inline(text: str, current_depth: int) -> str:
    placeholders: list[str] = []

    def save_code(match: re.Match[str]) -> str:
        placeholders.append(f"<code>{escape(match.group(1))}</code>")
        return f"\u0000{len(placeholders) - 1}\u0000"

    text = re.sub(r"`([^`]+)`", save_code, text)
    escaped = escape(text)

    def link_replace(match: re.Match[str]) -> str:
        label = match.group(1)
        href = match.group(2)
        wiki_map = {
            "README.md": "readme.html",
            "INSTALL.md": "install.html",
            "BUILDING.md": "building.html",
            "LICENSE": f"{GITHUB_REPO}/blob/main/LICENSE",
        }
        clean_href = href.split("#", 1)[0]
        if clean_href in wiki_map:
            href = wiki_map[clean_href] + (("#" + href.split("#", 1)[1]) if "#" in href else "")
        return f'<a href="{escape(href)}">{label}</a>'

    escaped = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", link_replace, escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", escaped)
    for index, value in enumerate(placeholders):
        escaped = escaped.replace(f"\u0000{index}\u0000", value)
    return escaped


def markdown_to_html(markdown: str, *, depth: int = 1) -> str:
    lines = markdown.splitlines()
    output: list[str] = []
    paragraph: list[str] = []
    in_list = False
    in_code = False
    code_lines: list[str] = []
    table_lines: list[str] = []

    def flush_paragraph() -> None:
        nonlocal paragraph
        if paragraph:
            output.append(f"<p>{convert_inline(' '.join(paragraph), depth)}</p>")
            paragraph = []

    def flush_list() -> None:
        nonlocal in_list
        if in_list:
            output.append("</ul>")
            in_list = False

    def flush_table() -> None:
        nonlocal table_lines
        if not table_lines:
            return
        rows = []
        for raw in table_lines:
            if re.match(r"^\s*\|?\s*:?-{3,}:?\s*(\|\s*:?-{3,}:?\s*)+\|?\s*$", raw):
                continue
            cells = [cell.strip() for cell in raw.strip().strip("|").split("|")]
            rows.append(cells)
        if rows:
            head = rows[0]
            body = rows[1:]
            output.append("<table><thead><tr>" + "".join(f"<th>{convert_inline(cell, depth)}</th>" for cell in head) + "</tr></thead>")
            output.append("<tbody>")
            for row in body:
                output.append("<tr>" + "".join(f"<td>{convert_inline(cell, depth)}</td>" for cell in row) + "</tr>")
            output.append("</tbody></table>")
        table_lines = []

    for line in lines:
        if line.startswith("```"):
            if in_code:
                output.append(f"<pre><code>{escape(chr(10).join(code_lines))}</code></pre>")
                code_lines = []
                in_code = False
            else:
                flush_paragraph()
                flush_list()
                flush_table()
                in_code = True
            continue
        if in_code:
            code_lines.append(line)
            continue

        if line.strip().startswith("|") and "|" in line.strip()[1:]:
            flush_paragraph()
            flush_list()
            table_lines.append(line)
            continue
        elif table_lines:
            flush_table()

        if not line.strip():
            flush_paragraph()
            flush_list()
            continue

        heading = re.match(r"^(#{1,4})\s+(.+)$", line)
        if heading:
            flush_paragraph()
            flush_list()
            level = min(len(heading.group(1)) + 1, 4)
            title = heading.group(2).strip()
            output.append(f'<h{level} id="{slugify(title)}">{convert_inline(title, depth)}</h{level}>')
            continue

        item = re.match(r"^\s*[-*]\s+(.+)$", line)
        if item:
            flush_paragraph()
            if not in_list:
                output.append("<ul>")
                in_list = True
            output.append(f"<li>{convert_inline(item.group(1), depth)}</li>")
            continue

        paragraph.append(line.strip())

    if in_code:
        output.append(f"<pre><code>{escape(chr(10).join(code_lines))}</code></pre>")
    flush_paragraph()
    flush_list()
    flush_table()
    return "\n".join(output)


def doc_path(name: str) -> Path:
    content = DOC_CONTENT_DIR / name
    if content.exists():
        return content
    source = SOURCE_DOC_DIR / name
    if source.exists():
        return source
    source_dir = Path(os.getenv("TATER_TUBE_SOURCE_DIR", SOURCE_CACHE_DIR))
    return source_dir / name


def render_wiki_index() -> str:
    cards = "\n".join(
        f"""
        <article class="doc-card">
          <h3>{escape(title)}</h3>
          <a class="button button-secondary" href="{escape(slug)}.html">Open doc</a>
        </article>
        """
        for slug, title, source in DOC_SOURCES
    )
    body = f"""
    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Tater Tube Retro</span>
        <h1>Retro Docs</h1>
        <p>Installation, controls, and build notes for Tater Tube Retro.</p>
      </div>
      <div class="grid grid-3">
        {cards}
      </div>
    </section>
    """
    return page_template(
        "Retro Docs | Tater Tube",
        "Generated Tater Tube documentation wiki.",
        body,
        nav_key="retro",
        depth=1,
        retro_section="docs",
    )


def render_doc_page(slug: str, title: str, source_name: str) -> str:
    source = doc_path(source_name)
    markdown = source.read_text(encoding="utf-8") if source.exists() else f"# {title}\n\nSource file not found: `{source_name}`"
    article = markdown_to_html(markdown, depth=1)
    links = "\n".join(
        f'<a class="{"is-active" if item_slug == slug else ""}" href="{escape(item_slug)}.html">{escape(item_title)}</a>'
        for item_slug, item_title, _ in DOC_SOURCES
    )
    body = f"""
    <section class="section wiki-body">
      <article class="article">
        {article}
      </article>
      <nav class="doc-nav" aria-label="Docs">
        <a href="index.html">Docs home</a>
        {links}
      </nav>
    </section>
    """
    return page_template(
        f"{title} | Tater Tube Docs",
        f"Generated Tater Tube documentation page for {title}.",
        body,
        nav_key="retro",
        depth=1,
        retro_section="article",
    )


def build_site_manifest() -> None:
    manifest = {
        "name": "Tater Tube Website",
        "generated_at": datetime.now(timezone.utc).replace(microsecond=0).isoformat(),
        "repo": GITHUB_REPO,
        "pages": [
            "index.html",
            "player/index.html",
            "server/index.html",
            "server/guide.html",
            "docs/index.html",
            "retro/index.html",
            "modules/index.html",
            "images/index.html",
            "setup/index.html",
            "api/index.html",
            "privacy/index.html",
            "wiki/index.html",
        ],
        "docs": [f"wiki/{slug}.html" for slug, _, _ in DOC_SOURCES],
    }
    write_page(PUBLIC_ROOT / "site-manifest.json", json.dumps(manifest, indent=2) + "\n")


def main() -> None:
    ensure_dirs()
    write_page(PUBLIC_ROOT / "index.html", render_home_page())
    write_page(PUBLIC_ROOT / "player" / "index.html", render_player_page())
    write_page(PUBLIC_ROOT / "retro" / "index.html", render_retro_page())
    write_page(PUBLIC_ROOT / "modules" / "index.html", render_modules_page())
    write_page(PUBLIC_ROOT / "images" / "index.html", render_images_page())
    write_page(PUBLIC_ROOT / "server" / "index.html", render_server_page())
    write_page(PUBLIC_ROOT / "server" / "guide.html", render_server_guide_page())
    write_page(PUBLIC_ROOT / "docs" / "index.html", render_docs_page())
    write_page(PUBLIC_ROOT / "setup" / "index.html", render_setup_page())
    write_page(PUBLIC_ROOT / "api" / "index.html", render_api_page())
    write_page(PUBLIC_ROOT / "privacy" / "index.html", render_privacy_page())
    write_page(PUBLIC_ROOT / "wiki" / "index.html", render_wiki_index())
    for slug, title, source in DOC_SOURCES:
        write_page(PUBLIC_ROOT / "wiki" / f"{slug}.html", render_doc_page(slug, title, source))
    build_site_manifest()
    print(f"Built Tater Tube website at {PUBLIC_ROOT}")


if __name__ == "__main__":
    main()
