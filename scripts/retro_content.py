from __future__ import annotations

from html import escape


HANDHELD_MODELS = {
    "Anbernic": [
        ("rg-vita-pro", "RG Vita Pro"),
        ("rg34xx-h", "RG34XX H"),
        ("rg34xx-sp", "RG34XX SP"),
        ("rg35xx-h", "RG35XX H"),
        ("rg35xx-plus", "RG35XX PLUS"),
        ("rg35xx-pro", "RG35XX PRO"),
        ("rg35xx-sp", "RG35XX SP"),
        ("rg40xxh", "RG40XX H"),
        ("rg40xx-v", "RG40XX V"),
        ("rgcubexx-h", "RGCUBEXX"),
        ("rgsp", "RG SP"),
    ],
    "TrimUI": [
        ("tui-brick", "Brick"),
        ("tui-brick-pro", "Brick Pro"),
        ("tui-spoon", "Smart Pro"),
    ],
}


def retro_navigation(active: str = "") -> str:
    links = (
        ("screens", "../retro/index.html#screens" if active else "#screens", "Screenshots"),
        ("downloads", "../images/index.html", "Downloads"),
        ("modules", "../modules/index.html", "Modules"),
        ("setup", "../setup/index.html", "Setup guide"),
        ("docs", "../wiki/index.html", "Retro docs"),
    )
    anchors = []
    for key, href, label in links:
        current = ' aria-current="page"' if key == active else ""
        anchors.append(f'<a href="{href}"{current}>{label}</a>')
    return f'<nav class="retro-section-nav" aria-label="Tater Tube Retro sections">{"".join(anchors)}</nav>'


def retro_gallery() -> str:
    screenshots = [
        ("home-wide", "Home", 1440, 810, "The widescreen Retro home menu with The Tube selected",
         "Retro’s split home screen on a widescreen display."),
        ("movies", "The Tube", 1024, 768, "Retro’s movie shelf with cover art and a playback progress bar",
         "Browse your movie collection or tune into your server’s Tube TV channels."),
        ("game-center", "Game Center", 1024, 768, "Game Center listing systems and the number of games",
         "See game counts by system and open your favorites with a controller."),
        ("tape-deck", "Tape Deck", 1024, 768, "The Mixtape player with a cassette graphic and an audio visualizer",
         "The Mixtape screen has an audio visualizer, queue, shuffle, and repeat."),
    ]
    tabs = []
    panels = []
    for index, (name, title, width, height, alt, caption) in enumerate(screenshots):
        selected = str(index == 0).lower()
        tabs.append(f'<a role="tab" id="retro-tab-{name}" href="#retro-screen-{name}" '
                    f'aria-controls="retro-screen-{name}" aria-selected="{selected}">{escape(title)}</a>')
        panels.append(f'<figure role="tabpanel" class="retro-gallery-shot" id="retro-screen-{name}" '
                      f'aria-labelledby="retro-tab-{name}"><img src="../assets/images/retro/{name}.webp" '
                      f'width="{width}" height="{height}" loading="lazy" alt="{escape(alt)}">'
                      f'<figcaption>{escape(caption)}</figcaption></figure>')
    return f"""
    <div class="retro-gallery" data-tabs>
      <div class="retro-gallery-tabs" role="tablist" aria-label="Retro screenshots">{''.join(tabs)}</div>
      {''.join(panels)}
    </div>
    """


def render_retro_body() -> str:
    return f"""
    <section class="retro-hero" aria-labelledby="retro-title">
      <div class="retro-hero-inner">
        <div class="retro-hero-copy">
          <h1 id="retro-title">Tater Tube <span>Retro</span></h1>
          <p>Watch your own channels, play classic games, and put on a mixtape from the same pixel-art menu.</p>
          <div class="action-row">
            <a class="button" href="../images/index.html">Get Retro</a>
            <a class="button button-secondary" href="#screens">See the screens</a>
          </div>
          <ul class="retro-platforms" aria-label="Supported platforms">
            <li>Raspberry Pi</li><li>Handhelds</li><li>Steam Deck</li><li>Linux</li><li>Original Xbox</li><li>Xbox 360</li><li>Nintendo Switch</li>
          </ul>
        </div>
        <figure class="retro-crt">
          <div class="retro-crt-glass">
            <img src="../assets/images/retro/home.webp" width="1024" height="768"
                 alt="The Retro home screen with a pixel-art TV beside The Tube menu" fetchpriority="high">
          </div>
          <figcaption><span class="retro-power-light" aria-hidden="true"></span>Retro home screen <span class="retro-speaker" aria-hidden="true"></span></figcaption>
        </figure>
      </div>
    </section>

    {retro_navigation()}

    <section id="screens" class="section">
      <div class="section-head">
        <h2>Explore the menu</h2>
        <p>Actual Retro screens with a sample library. The menu adapts to handhelds, CRTs, and widescreen displays.</p>
      </div>
      {retro_gallery()}
    </section>

    <section id="devices" class="section">
      <div class="section-head"><h2>Pick your hardware</h2></div>
      <div class="retro-device-grid">
        <a href="../images/index.html#pi-images"><h3>Raspberry Pi</h3><p>Use Pi 4 with a composite CRT, or Pi 5 with HDMI.</p><span>Choose a Pi image →</span></a>
        <a href="../images/index.html#handhelds"><h3>Handhelds</h3><p>14 Anbernic and TrimUI models with built-in Wi-Fi.</p><span>Find your model →</span></a>
        <a href="../images/index.html#steam-linux"><h3>Steam Deck &amp; Linux</h3><p>Install on Steam Deck or an x86-64 Linux PC.</p><span>Get the installer →</span></a>
        <a href="../images/index.html#xbox-consoles"><h3>Original Xbox</h3><p>Run Retro from your hard drive, with movies, music, live TV, and Game Center.</p><span>Get the Xbox app →</span></a>
        <a href="../images/index.html#xbox-consoles"><h3>Xbox 360</h3><p>Run Retro as a homebrew dashboard, with GoD games, Arcade titles, and ROMs.</p><span>Get the Xbox 360 app →</span></a>
        <a href="../images/index.html#nintendo-switch"><h3>Nintendo Switch</h3><p>Play your server’s media, Switch games, and classic ROMs on a homebrew-enabled Switch.</p><span>Get the Switch app →</span></a>
      </div>
    </section>

    <section class="section" id="offline">
      <div class="section-head">
        <h2>Take your library offline</h2>
        <p>In Settings → Sync Offline, choose movies, episodes, and games. Press Y to download or install your picks with visible progress.</p>
      </div>
      <div class="grid grid-3">
        <article class="module-card"><h3>Choose and sync</h3><p>Select only what you want to take with you. Retro prepares videos on the server and installs supported games on the device.</p></article>
        <article class="module-card"><h3>Browse what is here</h3><p>Offline Library shows downloaded videos under The Tube and installed games under Game Center, grouped like your regular library.</p></article>
        <article class="module-card"><h3>Catch up later</h3><p>Watch progress and play history wait on the device while the server is unavailable, then sync when you reconnect.</p></article>
      </div>
      <p><a class="text-link" href="../setup/index.html#offline">How Offline Library works →</a></p>
    </section>

    <section class="section retro-pairing">
      <div class="section-intro">
        <h2>Pair once. Watch and play.</h2>
        <p>Tater Tube Server shares your movies, shows, music, games, and YouTube playlists. Enter one six-digit code in Retro to connect them all.</p>
        <p>Add Tater Tube Core for optional Watch and Play recommendations, illustrated Picks, and a spoken startup greeting.</p>
        <div class="action-row">
          <a class="button" href="../setup/index.html#pair">Pair your server</a>
          <a class="text-link" href="../server/index.html">Explore Tater Tube Server</a>
        </div>
      </div>
      <img src="../assets/images/retro/tater-picks.webp" width="1024" height="768"
           alt="Tater’s Picks showing a movie suggestion beside a game suggestion" loading="lazy">
    </section>
    """


def handheld_picker(release_url: str, guide_url: str) -> str:
    groups = "".join(
        f'<optgroup label="{escape(brand)}">'
        + "".join(f'<option value="{escape(device)}">{escape(brand)} {escape(model)}</option>'
                  for device, model in entries)
        + "</optgroup>"
        for brand, entries in HANDHELD_MODELS.items()
    )
    return f"""
    <div class="retro-download-panel" data-handheld-downloads hidden>
      <label for="handheld-model">Your handheld model</label>
      <select id="handheld-model" data-handheld-model>
        <option value="">Choose a model</option>
        {groups}
      </select>
      <p data-handheld-status role="status"></p>
      <ul class="retro-file-list" data-handheld-files></ul>
    </div>
    <p>Download every numbered part, its <code>.parts.json</code> file, and the joiner from the same release. Join the image before flashing.</p>
    <div class="action-row">
      <a class="button" href="{release_url}">Browse release files</a>
      <a class="text-link" href="{guide_url}">Supported models and SD card setup</a>
    </div>
    """
