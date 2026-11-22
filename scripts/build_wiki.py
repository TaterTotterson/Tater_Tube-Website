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

from site_content import icon, render_home_body, render_player_body, render_server_body, render_docs_body


SCRIPT_DIR = Path(__file__).resolve().parent
WEBSITE_DIR = SCRIPT_DIR.parent
PUBLIC_ROOT = WEBSITE_DIR / "public_html"
ASSET_DIR = PUBLIC_ROOT / "assets"
IMAGE_DIR = ASSET_DIR / "images"
DOC_CONTENT_DIR = WEBSITE_DIR / "docs" / "content"
SOURCE_DOC_DIR = WEBSITE_DIR / "docs" / "source"
SOURCE_CACHE_DIR = WEBSITE_DIR / ".cache" / "tater-tube-source"
GITHUB_REPO = "https://github.com/TaterTotterson/Tater-Tube"
LATEST_RELEASE = f"{GITHUB_REPO}/releases/latest"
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
        "text": "Connect to Tater Tube Server for Tube TV channels, Discovery, local movie and TV libraries, music, resume history, and server-side transcoding.",
        "chips": ["Tube TV", "Discovery + Local", "Server"],
    },
    {
        "title": "Over The Air",
        "image": "over-the-air.png",
        "text": "Direct HDHomeRun playback with no guide screen. Pick OTA and it tunes like an old TV, with up/down channel changes and a channel OSD.",
        "chips": ["HDHomeRun", "Live TV", "Old-TV OSD"],
    },
    {
        "title": "Video on Demand",
        "image": "video-on-demand.png",
        "text": "Browse Emby, Jellyfin, or Plex libraries from a VCR-style interface with resume playback, TV Mode, editable custom channels, no-repeat local commercials, and optional mid-roll breaks.",
        "chips": ["Emby/Jellyfin", "Mid-Roll", "Custom Channels"],
    },
    {
        "title": "Public Access",
        "image": "public-access.png",
        "text": "Save public YouTube playlists, browse videos from the couch, and run TV Mode with shuffled playlist channels and no-repeat local commercial categories.",
        "chips": ["YouTube Playlists", "yt-dlp", "Commercials"],
    },
    {
        "title": "Tape Deck",
        "image": "tape-deck.png",
        "text": "A cassette-deck music player for Tater Tube Server, Emby/Jellyfin, or Plex albums, complete with album-as-tape browsing, audio-reactive VU visuals, and tape-style fast-forward.",
        "chips": ["Server Music", "Albums", "VU Meter"],
    },
    {
        "title": "Game Center",
        "image": "game-center.png",
        "text": "Browse RetroNAS/MiSTer ROM shares and launch supported systems straight into RetroArch without exposing the RetroArch menu.",
        "chips": ["RetroNAS", "RetroArch", "Controllers"],
    },
    {
        "title": "PC Link",
        "image": "pc-link.png",
        "text": "Pair with Sunshine through Moonlight, list host apps, and stream a stable Pi profile from a PC or Mac into the Tater Tube appliance.",
        "chips": ["Sunshine", "Moonlight", "Game Streaming"],
    },
    {
        "title": "Local Files",
        "image": "local-files.png",
        "text": "Browse local folders on the Pi and play common video files or playlists with loop and shuffle options.",
        "chips": ["Local Video", "M3U", "Shuffle"],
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


def nav_html(base: str, active: str) -> str:
    links = []
    for key, label, href in NAV_ITEMS:
        class_name = "nav-link is-active" if key == active else "nav-link"
        current = ' aria-current="page"' if key == active else ''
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
) -> str:
    base = page_base(depth)
    css_version = asset_version("site.css")
    refresh_version = asset_version("refresh.css")
    js_version = asset_version("site.js")
    breadcrumb = "" if nav_key in {"home", "player", "server", "docs"} else f'<div class="docs-breadcrumb"><a href="{base}docs/index.html">Tater Tube docs</a><span aria-hidden="true">/</span><span>{escape(title.split("|")[0].strip())}</span></div>'
    return textwrap.dedent(f"""\
        <!DOCTYPE html>
        <html lang="en">
        <head>
          <meta charset="utf-8">
          <meta name="viewport" content="width=device-width, initial-scale=1">
          <meta name="description" content="{escape(description)}">
          <meta name="theme-color" content="#17191b">
          <meta property="og:type" content="website">
          <meta property="og:title" content="{escape(title)}">
          <meta property="og:description" content="{escape(description)}">
          <meta property="og:image" content="https://tatertube.tv/assets/images/og-modern.png">
          <meta name="twitter:card" content="summary_large_image">
          <title>{escape(title)}</title>
          <link rel="icon" type="image/png" href="{base}assets/images/player-mascot.png">
          <link rel="preload" href="{base}assets/fonts/nunito-latin-variable.woff2" as="font" type="font/woff2" crossorigin>
          <link rel="stylesheet" href="{base}assets/site.css?v={css_version}">
          <link rel="stylesheet" href="{base}assets/refresh.css?v={refresh_version}">
          <script src="{base}assets/site.js?v={js_version}" defer></script>
        </head>
        <body class="{escape(theme)}-page redesigned-page" data-page="{escape(nav_key)}">
          <a class="skip-link" href="#main-content">Skip to content</a>
          <header class="site-header">
            <a class="brand" href="{base}index.html" aria-label="Tater Tube home"><img src="{base}assets/images/tater-tube-logo-modern.png" alt="Tater Tube" width="1413" height="783"></a>
            <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu <span aria-hidden="true">☰</span></button>
            <nav class="site-nav" id="site-nav" aria-label="Main navigation">{nav_html(base, nav_key)}</nav>
          </header>
          <main id="main-content" tabindex="-1">{breadcrumb}{body}</main>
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


def image_download_card(image: dict[str, object]) -> str:
    chips = "".join(chip(item) for item in image.get("chips", []))
    return textwrap.dedent(
        f"""\
        <article class="download-card" data-release-card data-release-asset="{escape(image["key"])}">
          <div>
            <span class="eyebrow">Ready image</span>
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
    cards = "\n".join(
        [
            simple_card(
                "Your favorite CRT",
                "Turn a Raspberry Pi 4 and a composite CRT into a dedicated VCR-style media box.",
                ["Pi 4", "NTSC + PAL", "Composite"],
            ),
            simple_card(
                "Raspberry Pi Appliance",
                "Flash the Pi 4 CRT image or Pi 5 HDMI image to an SD card and boot directly into the VCR-style interface.",
                ["Pi 4 CRT", "Pi 5 HDMI", "Ready-to-flash"],
            ),
            simple_card(
                "Tater Tube Server",
                "Run the native macOS app or Docker server for shared Tube TV channels, Discovery, local libraries, player pairing, playback history, and optional transcoding.",
                ["Tube TV", "Mac + Docker", "Transcoding"],
            ),
        ]
    )
    featured = "\n".join(module_card(module, "../") for module in MODULES[:4])
    body = f"""
    <section class="hero">
      <img class="hero-bg" src="../assets/images/tater-tube-boot.png" alt="" aria-hidden="true">
      <div class="hero-copy">
        <span class="eyebrow">The VCR-style 240-MP interface</span>
        <h1>Tater Tube Retro</h1>
        <p>A VCR-style frontend for CRT or HDMI Raspberry Pi builds, led by The Tube: shared server-built TV channels, local libraries, and Discovery alongside Video on Demand, OTA, Public Access, Tape Deck, Game Center, PC Link, and local files.</p>
        <div class="hero-actions">
          {action_link("Retro downloads", "../images/index.html")}
          {action_link("Setup guide", "../setup/index.html", secondary=True)}
          {action_link("View modules", "../modules/index.html", secondary=True)}
        </div>
        <div class="hero-facts" aria-label="Tater Tube highlights">
          <span>Raspberry Pi appliance</span>
          <span>Pi 4 CRT composite</span>
          <span>Pi 5 HDMI auto</span>
        </div>
      </div>
    </section>

    <nav class="retro-subnav" aria-label="Tater Tube Retro sections">
      <a href="../modules/index.html">Modules</a>
      <a href="../images/index.html">Downloads</a>
      <a href="../setup/index.html">Setup</a>
      <a href="../api/index.html">API</a>
      <a href="../wiki/index.html">Docs</a>
    </nav>

    <section class="section split-section">
      <div class="split-copy">
        <span class="eyebrow">The Tube + Tube TV</span>
        <h2>Build the station once, then tune it from every Tater Tube box.</h2>
        <p>Tater Tube Server scans local movies, series, and music; builds a shared TV schedule; and serves the same channel timeline to every paired player. Automatic genre and decade channels sit beside custom channels made from movies, series, seasons, or individual episodes.</p>
        <div class="chip-row">
          {chip("Shared schedule")}
          {chip("Custom channels")}
          {chip("Commercial breaks")}
          {chip("Channel logos")}
          {chip("TaterText")}
          {chip("Guide CH 999")}
        </div>
        <div class="action-row">
          {action_link("Explore Tater Tube Server", "../server/index.html")}
        </div>
      </div>
      <figure class="image-panel">
        <img src="../assets/images/usenet.png" alt="Tater mascot for The Tube">
        <figcaption>The Tube is the first module in the Tater Tube menu.</figcaption>
      </figure>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">What it is</span>
        <h2>A small media station that feels like an old TV.</h2>
        <p>Tater Tube turns a Raspberry Pi into a focused appliance. It hides the desktop, starts the app at boot, supports remotes and controllers, and keeps the interface tuned for repeat couch use.</p>
      </div>
      <div class="grid grid-3">
        {cards}
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Modules</span>
        <h2>Everything lives behind the same VCR-style menu.</h2>
        <p>Each module is designed to launch cleanly from the main menu and return without showing the Linux desktop. Web Setup handles long-form configuration from a phone or computer.</p>
      </div>
      <div class="grid module-grid">
        {featured}
      </div>
      <div class="action-row">
        {action_link("See every module", "../modules/index.html")}
      </div>
    </section>
    """
    return page_template(
        "Tater Tube Retro | VCR-style media frontend",
        "Tater Tube is a VCR-style media frontend for Raspberry Pi CRT composite and Pi 5 HDMI builds.",
        body,
        nav_key="retro",
        depth=1,
    )


def render_modules_page() -> str:
    cards = "\n".join(module_card(module, "../") for module in MODULES)
    body = f"""
    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Tater Tube Retro</span>
        <h1>Retro Modules</h1>
        <p>Tater Tube keeps media, games, PC streaming, and local playback in separate focused modules. The main menu can show a matching Tater mascot for each one.</p>
      </div>
      <div class="grid module-grid">
        {cards}
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">TV Mode</span>
        <h2>Three ways to turn a library into channels.</h2>
        <p>Each TV Mode keeps the same channel-up, channel-down, VCR overlay, and commercial-break feel while using the source that best fits the module.</p>
      </div>
      <div class="grid grid-3">
        {simple_card("Tube TV", "Tater Tube Server plans one shared timeline for every paired player. It creates category channels, honors custom channel numbers, inserts server-hosted commercials, and keeps every box tuned to the same point in the schedule.", ["Server Scheduled", "Shared Channels", "Guide CH 999"])}
        {simple_card("VoD TV Mode", "Turn Plex, Emby, or Jellyfin movies and series into automatic or custom channels. Playback stays local to that Tater Tube box and supports selected commercial categories and optional mid-rolls.", ["Plex/Emby/Jellyfin", "Custom Channels", "Mid-Roll"])}
        {simple_card("Public Access TV Mode", "Turn saved YouTube playlists into shuffled public-access channels and mix in selected local commercial categories between videos.", ["YouTube", "Playlist Channels", "Commercials"])}
      </div>
    </section>

    <section class="section flow-section">
      <div class="section-head">
        <span class="eyebrow">Tube TV dial</span>
        <h2>A complete little cable system inside The Tube.</h2>
        <p>Custom channel 01 appears only when it is explicitly created. Automatic channels begin at 02, TaterText occupies the high channel pages, and the continuously scrolling Tater Guide lives on channel 999.</p>
      </div>
      <div class="flow-strip">
        <div><strong>CH 01</strong><span>Optional custom channel</span></div>
        <div><strong>CH 02+</strong><span>Custom + automatic channels</span></div>
        <div><strong>100-888</strong><span>TaterText pages</span></div>
        <div><strong>CH 999</strong><span>Scrolling Tater Guide</span></div>
      </div>
    </section>

    <section class="section split-section">
      <div class="split-copy">
        <span class="eyebrow">Shared controls</span>
        <h2>Remote, controller, keyboard, and API control use one app shell.</h2>
        <p>The Pi image includes Argon IR defaults, Bluetooth controller pairing, a controller mapper, media keys, mpv OSD overlays, and a local HTTP API for companion apps.</p>
        <div class="chip-row">
          {chip("Argon IR")}
          {chip("Bluetooth gamepads")}
          {chip("USB controllers")}
          {chip("HTTP API")}
        </div>
      </div>
      <figure class="image-panel">
        <img src="../assets/images/game-center.png" alt="Tater mascot holding a game controller">
        <figcaption>Controllers can navigate Tater Tube and map into RetroArch cores.</figcaption>
      </figure>
    </section>
    """
    return page_template(
        "Retro Modules | Tater Tube",
        "Overview of The Tube, Tube TV, VOD, OTA, Public Access, Tape Deck, Game Center, PC Link, and Local Files.",
        body,
        nav_key="retro",
        depth=1,
    )


def render_images_page() -> str:
    cards = "\n".join(image_download_card(image) for image in IMAGE_DOWNLOADS)
    body = f"""
    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Tater Tube Retro</span>
        <h1>Retro Downloads</h1>
        <p>Choose the ready-to-flash Raspberry Pi image that matches your display.</p>
      </div>
    </section>

    <section class="section" id="pi-images">
      <div class="section-head">
        <span class="eyebrow">Raspberry Pi edition</span>
        <h2>Ready-to-flash Pi images</h2>
        <p>Pick the image for your display, flash it to an SD card, and boot the Pi. Tater Tube starts automatically.</p>
        <div class="latest-release-panel" data-latest-release>
          <div>
            <span class="release-label">Latest Pi release</span>
            <strong data-release-tag>Checking...</strong>
            <span data-release-status>Direct image links load from GitHub.</span>
          </div>
          <a class="button button-secondary" href="{LATEST_RELEASE}" target="_blank" rel="noreferrer" data-release-link>Open Pi release</a>
        </div>
      </div>
      <div class="grid download-grid">
        {cards}
      </div>
    </section>

    <section class="section flow-section">
      <div class="section-head">
        <span class="eyebrow">Pi display profiles</span>
        <h2>The Pi image controls the video output.</h2>
      </div>
      <div class="flow-strip">
        <div><strong>CRT NTSC</strong><span>Pi 4 composite image</span></div>
        <div><strong>CRT PAL</strong><span>Pi 4 composite image</span></div>
        <div><strong>HDMI</strong><span>Pi 5 auto image</span></div>
        <div><strong>Update</strong><span>Built-in updater later</span></div>
        <div><strong>Recover</strong><span>SSH enabled by default</span></div>
      </div>
    </section>
    """
    return page_template(
        "Retro Downloads | Tater Tube",
        "Download a ready-to-flash Raspberry Pi image for Tater Tube Retro.",
        body,
        nav_key="retro",
        depth=1,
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
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Dashboard + Activity</span>
        <h2>See what every player is doing.</h2>
        <p>The dashboard shows paired players and active streams. Activity keeps playback history for Tube TV, Stream, and Local with the player name, media title, time, duration, progress, and direct, software, or hardware-transcode details.</p>
      </div>
      <div class="grid grid-3">
        {simple_card("Named Players", "Name each paired box for its room, then rename or revoke it from the server.", ["PIN Pairing", "Friendly Names"])}
        {simple_card("Active Streams", "See what is playing now, current progress, throughput, selected profile, and acceleration engine.", ["Now Playing", "Live Stats"])}
        {simple_card("Playback Activity", "Review completed and interrupted local, Tube TV, and Newznab playback in one VCR-themed history view.", ["History", "Player", "HW Engine"])}
      </div>
    </section>

    <section class="section hardware-setup-section" id="hardware-acceleration">
      <div class="section-head">
        <span class="eyebrow">Hardware acceleration</span>
        <h2>Give Docker the GPU access it needs.</h2>
        <p>Direct-play titles do not need transcoding, but incompatible media, Tube TV, and AI processing depend on the server seeing the correct hardware. Recreate the container after changing these settings.</p>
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
    flash_steps = "\n".join(
        [
            simple_card("1. Download", "Open the latest GitHub release and choose the NTSC, PAL, or Pi 5 HDMI image for your display."),
            simple_card("2. Flash", "Use Raspberry Pi Imager, Balena Etcher, or dd to write the `.img.xz` to an SD card."),
            simple_card("3. Boot", "Connect the display, audio, remote receiver, and network, then boot directly into Tater Tube."),
        ]
    )
    body = f"""
    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Tater Tube Retro</span>
        <h1>Retro Setup</h1>
        <p>Start with a ready-to-flash Raspberry Pi image, then configure your modules in Settings.</p>
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Raspberry Pi</span>
        <h2>Flash the image for your display.</h2>
        <p>Choose the NTSC, PAL, or Pi 5 HDMI image. The Pi boots directly into Tater Tube as a dedicated appliance.</p>
        <div class="action-row">
          {action_link("Choose a Pi image", "../images/index.html#pi-images")}
        </div>
      </div>
      <div class="grid grid-3">
        {flash_steps}
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">The Tube backend</span>
        <h2>Use Tater Tube Server for Tube TV, Stream, and Local libraries.</h2>
        <p>Install the native app on an Apple Silicon Mac, or run the Docker image on a NAS, PC, or Linux host. It handles the shared Tube TV schedule, Newznab Stream, local media folders, music, player pairing, activity history, and optional hardware transcoding.</p>
        <div class="action-row">
          {action_link("Server setup", "../server/index.html")}
          {action_link("Server downloads", SERVER_LATEST_RELEASE, secondary=True)}
        </div>
      </div>
    </section>

    <section class="section split-section">
      <div class="split-copy">
        <span class="eyebrow">Normal update path</span>
        <h2>Existing installs update from inside Tater Tube.</h2>
        <p>On your Pi, use Settings, System, Check For Updates. The Pi updater also refreshes appliance helpers, runtime packages, RetroArch cores, Moonlight, Bluetooth support, boot splash, IR, fan control, and display setup.</p>
        {command_box("bash <(curl -fsSL https://github.com/TaterTotterson/Tater-Tube/releases/latest/download/install.sh)", "SSH update fallback")}
      </div>
      <figure class="image-panel">
        <img src="../assets/images/tater-tube-boot.png" alt="Tater Tube boot screen">
        <figcaption>The image boots into Tater Tube and keeps SSH available for recovery.</figcaption>
      </figure>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Player Web Setup</span>
        <h2>Configure Pi-side modules from another device.</h2>
        <p>Open <code>http://tatertube.local:24024/setup</code> from a phone or computer on the same network. Pair The Tube to its server first, then configure VoD, Public Access, Tape Deck, Game Center, PC Link, local commercials, and custom VoD channels.</p>
      </div>
      <div class="grid grid-3">
        {simple_card("The Tube", "Enter the server address and short-lived pairing PIN. Tube TV, Stream, Local, server music, guide data, and TaterText then arrive from the server.", ["Server URL", "Pairing PIN", "First Module"])}
        {simple_card("Player Commercials", "Create local commercial categories for Public Access and VoD TV Mode. Tube TV commercials are managed separately by Tater Tube Server.", ["VoD", "Public Access", "No Repeat"])}
        {simple_card("Custom VoD Channels", "Build named TV Mode channels from Plex, Emby, or Jellyfin movies and series. Custom channels appear first and can use a specific commercial category.", ["Movies", "Series", "Categories"])}
      </div>
    </section>

    <section class="section">
      <div class="section-head">
        <span class="eyebrow">Server Web UI</span>
        <h2>Build The Tube from <code>http://SERVER-IP:8080</code>.</h2>
        <p>Use the server UI to pair and name players, add Newznab and NNTP providers, scan local movies, series, and music, configure transcoding, upload Tube TV commercials, create channels, choose logos, and inspect the TV Guide and Activity history.</p>
      </div>
      <div class="grid grid-3">
        {simple_card("1. Add Libraries", "Add native folder paths on macOS, or map folders into Docker, then configure Local Media and scan metadata.", ["Movies", "Series", "Music"])}
        {simple_card("2. Build Tube TV", "Enable automatic channels or create your own from genres, movies, series, seasons, and episodes.", ["Custom Channels", "Commercials", "Logos"])}
        {simple_card("3. Pair Players", "Create a setup PIN, enter the server URL and PIN on each Pi, and give every box a room name.", ["Short-Lived PIN", "Named Players"])}
      </div>
    </section>
    """
    return page_template(
        "Retro Setup | Tater Tube",
        "Tater Tube Retro setup for Raspberry Pi images, updates, and module configuration.",
        body,
        nav_key="retro",
        depth=1,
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
POST /api/v1/library/launch       {"id": "vod:movie:ITEM_ID"}"""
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
          <p>Generated from the Tater Tube website docs.</p>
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
        <p>This wiki section is generated from the Tater Tube source documentation so the website stays aligned with the app repo.</p>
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
