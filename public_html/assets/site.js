(() => {
  const navToggle = document.querySelector(".nav-toggle");
  const siteNav = document.querySelector(".site-nav");

  if (navToggle && siteNav) {
    navToggle.addEventListener("click", () => {
      const isOpen = siteNav.classList.toggle("is-open");
      navToggle.setAttribute("aria-expanded", String(isOpen));
    });

    document.addEventListener("click", (event) => {
      if (!siteNav.classList.contains("is-open")) return;
      const target = event.target;
      if (target instanceof Node && !siteNav.contains(target) && !navToggle.contains(target)) {
        siteNav.classList.remove("is-open");
        navToggle.setAttribute("aria-expanded", "false");
      }
    });
  }

  const closeNav = (restoreFocus = false) => {
    siteNav?.classList.remove("is-open");
    navToggle?.setAttribute("aria-expanded", "false");
    if (restoreFocus) navToggle?.focus();
  };
  siteNav?.addEventListener("click", (event) => {
    if (event.target.closest("a")) closeNav();
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && siteNav?.classList.contains("is-open")) closeNav(true);
  });
  window.matchMedia("(min-width: 761px)").addEventListener("change", () => closeNav());

  document.querySelectorAll("[data-tabs]").forEach((group) => {
    const tabs = Array.from(group.querySelectorAll('[role="tab"]'));
    const panels = tabs.map((tab) => document.getElementById(tab.getAttribute("aria-controls")));
    const select = (index, focus = false) => {
      tabs.forEach((tab, i) => {
        tab.setAttribute("aria-selected", String(i === index));
        tab.tabIndex = i === index ? 0 : -1;
        panels[i].hidden = i !== index;
      });
      if (focus) {
        tabs[index].focus();
        tabs[index].scrollIntoView({ block: "nearest", inline: "nearest" });
      }
    };
    tabs.forEach((tab, index) => {
      tab.addEventListener("click", (event) => {
        event.preventDefault(); select(index);
      });
      tab.addEventListener("keydown", (event) => {
        let next = index;
        if (event.key === "ArrowRight") next = (index + 1) % tabs.length;
        else if (event.key === "ArrowLeft") next = (index - 1 + tabs.length) % tabs.length;
        else if (event.key === "Home") next = 0;
        else if (event.key === "End") next = tabs.length - 1;
        else if (event.key !== " " && event.key !== "Enter") return;
        event.preventDefault(); select(next, true);
      });
    });
    const hashIndex = panels.findIndex((panel) => `#${panel.id}` === window.location.hash);
    select(hashIndex >= 0 ? hashIndex : 0);
    group.classList.add("tabs-ready");
  });

  const guideSearch = document.querySelector("[data-guide-search]");
  const guides = Array.from(document.querySelectorAll("[data-guide]"));
  guideSearch?.addEventListener("input", () => {
    const words = guideSearch.value.trim().toLowerCase().split(/\s+/).filter(Boolean);
    let visible = 0;
    guides.forEach((guide) => {
      const text = `${guide.textContent} ${guide.dataset.keywords || ""}`.toLowerCase();
      guide.hidden = !words.every((word) => text.includes(word));
      if (!guide.hidden) visible++;
    });
    document.querySelector("[data-guide-count]").textContent = `${visible} ${visible === 1 ? "guide" : "guides"}${words.length ? " found." : " to help you get settled."}`;
    document.querySelector("[data-guide-empty]").hidden = visible !== 0;
  });

  document.querySelectorAll("[data-copy-code]").forEach((button) => {
    button.addEventListener("click", async () => {
      const box = button.closest(".command-box");
      const code = box?.querySelector("code")?.textContent || "";
      if (!code.trim()) return;

      try {
        await navigator.clipboard.writeText(code);
        button.textContent = "Copied";
        window.setTimeout(() => {
          button.textContent = "Copy";
        }, 1200);
      } catch {
        button.textContent = "Select";
        const codeElement = box?.querySelector("code");
        const selection = window.getSelection();
        if (!codeElement || !selection) return;
        const range = document.createRange();
        range.selectNodeContents(codeElement);
        selection.removeAllRanges();
        selection.addRange(range);
      }
    });
  });

  const retroRepo = "TaterTotterson/Tater-Tube-Retro";
  const releaseConfigs = {
    [retroRepo]: {
      latestUrl: `https://github.com/${retroRepo}/releases/latest`,
      apiUrl: `https://api.github.com/repos/${retroRepo}/releases/latest`,
      readyMessage: "Choose a device below.",
      missingFileMessage: "Open release to download",
      downloadText: "Download image",
      matchers: {
        "crt-ntsc": /crt-ntsc\.img\.xz$/i,
        "crt-pal": /crt-pal\.img\.xz$/i,
        "pi5-hdmi-auto": /pi5-hdmi-auto\.img\.xz$/i,
        xbox: /^Tater-Tube-Retro-v\d+\.\d+\.\d+-xbox\.zip$/i,
        xbox360: /^Tater-Tube-Retro-v\d+\.\d+\.\d+-xbox360\.zip$/i,
        switch: /^Tater-Tube-Retro-v\d+\.\d+\.\d+-switch\.zip$/i,
      },
    },
    "TaterTotterson/tater-tube-server": {
      latestUrl: "https://github.com/TaterTotterson/tater-tube-server/releases/latest",
      apiUrl: "https://api.github.com/repos/TaterTotterson/tater-tube-server/releases/latest",
      readyMessage: "Server release information is ready.",
      missingFileMessage: "Open release to download",
      downloadText: "Download server",
      matchers: {},
    },
  };

  const formatBytes = (bytes) => {
    if (!Number.isFinite(bytes) || bytes <= 0) return "--";
    const units = ["B", "KB", "MB", "GB"];
    let value = bytes;
    let unit = 0;
    while (value >= 1024 && unit < units.length - 1) {
      value /= 1024;
      unit += 1;
    }
    const digits = value >= 10 || unit === 0 ? 0 : 1;
    return `${value.toFixed(digits)} ${units[unit]}`;
  };

  const formatDate = (value) => {
    if (!value) return "";
    const date = new Date(value);
    if (Number.isNaN(date.getTime())) return "";
    return date.toLocaleDateString(undefined, {
      year: "numeric",
      month: "short",
      day: "numeric",
    });
  };

  const releaseRepoFor = (element) => element?.getAttribute("data-release-repo") || retroRepo;

  const showHandheldDownloads = (assets) => {
    const panel = document.querySelector("[data-handheld-downloads]");
    if (!panel) return;
    const model = panel.querySelector("[data-handheld-model]");
    const status = panel.querySelector("[data-handheld-status]");
    const files = panel.querySelector("[data-handheld-files]");
    const joiner = assets.find((asset) => asset.name === "join-images.py");
    const render = () => {
      files.replaceChildren();
      const id = model.value;
      if (!/^[a-z0-9-]+$/.test(id)) {
        status.textContent = "";
        return;
      }
      const pattern = new RegExp(`-${id}-muos[0-9.]+\\.img\\.(?:gz|xz)(?:\\.part[0-9]+|\\.parts\\.json)?$`, "i");
      const matchingAssets = assets.filter((asset) => pattern.test(asset.name));
      const image = matchingAssets.find((asset) => /\.img\.(gz|xz)$/i.test(asset.name));
      const parts = matchingAssets.filter((asset) => /\.part[0-9]+$/.test(asset.name))
        .sort((a, b) => a.name.localeCompare(b.name, undefined, { numeric: true }));
      const manifest = matchingAssets.find((asset) => asset.name.endsWith(".parts.json"));
      const downloads = image ? [image] : parts.length && manifest && joiner ? [...parts, manifest, joiner] : [];
      status.textContent = downloads.length
        ? image ? "Download the image for your model." : "Download all of these files into the same folder."
        : "No complete image was found. Check the release page and confirm your model.";
      downloads.forEach((asset) => {
        const item = document.createElement("li");
        const link = document.createElement("a");
        link.href = asset.browser_download_url;
        link.textContent = asset.name;
        const size = document.createElement("span");
        size.textContent = formatBytes(asset.size);
        item.append(link, size);
        files.append(item);
      });
    };
    model.addEventListener("change", render);
    panel.hidden = false;
    render();
  };

  const setReleaseStatus = (panel, message) => {
    const status = panel?.querySelector("[data-release-status]");
    if (status) status.textContent = message;
  };

  const hydrateRelease = async (repo) => {
    const config = releaseConfigs[repo] || releaseConfigs[retroRepo];
    const panels = [...document.querySelectorAll("[data-latest-release]")].filter((panel) => releaseRepoFor(panel) === repo);
    const cards = [...document.querySelectorAll("[data-release-card]")].filter((card) => releaseRepoFor(card) === repo);
    if (!panels.length && !cards.length) return;

    try {
      const response = await fetch(config.apiUrl, {
        headers: { Accept: "application/vnd.github+json" },
      });
      if (!response.ok) throw new Error(`GitHub release lookup failed: ${response.status}`);

      const release = await response.json();
      const releaseUrl = release.html_url || config.latestUrl;
      const releaseName = release.name || release.tag_name || "Latest release";
      const releaseDate = formatDate(release.published_at);
      if (repo === retroRepo && Array.isArray(release.assets)) showHandheldDownloads(release.assets);

      panels.forEach((panel) => {
        const tag = panel.querySelector("[data-release-tag]");
        const link = panel.querySelector("[data-release-link]");
        if (tag) tag.textContent = releaseName;
        if (link) link.href = releaseUrl;
        setReleaseStatus(panel, releaseDate ? `Published ${releaseDate}. ${config.readyMessage}` : config.readyMessage);
      });

      cards.forEach((card) => {
        const assetKey = card.getAttribute("data-release-asset");
        const matcher = config.matchers[assetKey];
        const asset = Array.isArray(release.assets) && matcher
          ? release.assets.find((item) => matcher.test(item.name || ""))
          : null;

        const version = card.querySelector("[data-release-version]");
        const filename = card.querySelector("[data-release-file]");
        const size = card.querySelector("[data-release-size]");
        const downloadLink = card.querySelector("[data-download-link]");
        const releaseLink = card.querySelector("[data-release-card-link]");

        if (version) version.textContent = release.tag_name || "Latest";
        if (releaseLink) releaseLink.href = releaseUrl;

        if (!asset) {
          card.classList.add("is-missing-asset");
          if (filename) filename.textContent = config.missingFileMessage;
          if (size) size.textContent = "--";
          if (downloadLink) {
            downloadLink.href = releaseUrl;
            downloadLink.textContent = "Open latest release";
          }
          return;
        }

        if (filename) filename.textContent = asset.name;
        if (size) size.textContent = formatBytes(asset.size);
        if (downloadLink) {
          downloadLink.href = asset.browser_download_url;
          downloadLink.textContent = card.getAttribute("data-download-label") || config.downloadText;
        }
      });
    } catch (error) {
      panels.forEach((panel) => {
        const tag = panel.querySelector("[data-release-tag]");
        if (tag) tag.textContent = "Latest release";
        setReleaseStatus(panel, "GitHub could not be reached. Use the release page link.");
      });
    }
  };

  const repos = new Set([
    ...[...document.querySelectorAll("[data-latest-release]")].map(releaseRepoFor),
    ...[...document.querySelectorAll("[data-release-card]")].map(releaseRepoFor),
  ]);
  repos.forEach((repo) => {
    hydrateRelease(repo);
  });
})();
