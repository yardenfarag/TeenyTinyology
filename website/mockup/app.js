"use strict";

const one = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const reduced = matchMedia("(prefers-reduced-motion: reduce)");
const shortLandscape = matchMedia("(max-height: 580px) and (orientation: landscape)");
const clamp = (n, min, max) => Math.max(min, Math.min(max, n));
const wrap = (n, length) => (n % length + length) % length;
const svgNS = "http://www.w3.org/2000/svg";

document.documentElement.classList.add("js");

function svgElement(name, attributes = {}) {
  const element = document.createElementNS(svgNS, name);
  for (const [key, value] of Object.entries(attributes)) {
    element.setAttribute(key, value);
  }
  return element;
}

function observeVisibility(element, callback, threshold = 0) {
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) {
        callback(entry.isIntersecting && entry.intersectionRatio >= threshold);
      }
    }, { threshold: [0, threshold] });
    observer.observe(element);
    return observer;
  }
  function check() {
    const rect = element.getBoundingClientRect();
    callback(rect.bottom > 0 && rect.top < innerHeight);
  }
  check();
  window.addEventListener("scroll", check, { passive: true });
  window.addEventListener("resize", check);
}

/* Still pictures are the default. Only visible, moving pictures need their loops. */
const pictures = new Set();
const visibleImages = new WeakMap();

function refreshPicture(image) {
  const still = image.dataset.still;
  if (!still) return;
  const moving = !reduced.matches && !document.hidden &&
    visibleImages.get(image) !== false &&
    !image.closest(".frozen") &&
    !image.closest(".offscreen");
  const source = moving ? still.replace("-still.webp", ".webp") : still;
  if (image.getAttribute("src") !== source) image.src = source;
}

const pictureObserver = "IntersectionObserver" in window
  ? new IntersectionObserver(entries => {
      for (const entry of entries) {
        visibleImages.set(entry.target, entry.isIntersecting);
        refreshPicture(entry.target);
      }
    }, { rootMargin: "80px 0px" })
  : null;

function registerPicture(image) {
  if (image.classList.contains("fixed-art")) return;
  const source = image.dataset.still || image.getAttribute("src");
  if (!source?.endsWith("-still.webp")) return;
  image.dataset.still = source;
  pictures.add(image);
  if (pictureObserver) {
    visibleImages.set(image, false);
    pictureObserver.observe(image);
  }
  refreshPicture(image);
}

function unregisterPictures(root) {
  all("img", root).forEach(image => {
    pictures.delete(image);
    pictureObserver?.unobserve(image);
  });
}

function refreshPictures() {
  for (const image of pictures) {
    if (image.isConnected) refreshPicture(image);
    else {
      pictures.delete(image);
      pictureObserver?.unobserve(image);
    }
  }
}

all("img").forEach(registerPicture);
document.addEventListener("visibilitychange", refreshPictures);
reduced.addEventListener("change", refreshPictures);

/* Navigation */
const menu = one(".menu-toggle");
const navigation = one("#navigation");

function closeMenu() {
  navigation.classList.remove("open");
  menu.setAttribute("aria-expanded", "false");
  menu.setAttribute("aria-label", "Open navigation");
}

menu.addEventListener("click", () => {
  if (navigation.classList.contains("open")) {
    closeMenu();
  } else {
    navigation.classList.add("open");
    menu.setAttribute("aria-expanded", "true");
    menu.setAttribute("aria-label", "Close navigation");
  }
});

navigation.addEventListener("click", closeMenu);
document.addEventListener("click", event => {
  if (!event.target.closest(".masthead")) closeMenu();
});
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && navigation.classList.contains("open")) {
    closeMenu();
    menu.focus();
  }
});

/* The creatures seen through the movable lenses. */
const cast = {
  pip:    { name: "Pip", species: "Cat flea", scene: "fur" },
  noodle: { name: "Noodle", species: "Flea tapeworm", scene: "gut" },
  waffle: { name: "Waffle", species: "Ear mite", scene: "ear" },
  lime:   { name: "Lime", species: "Ringworm fungus", scene: "hair" },
  cashew: { name: "Cashew", species: "Toxoplasma", scene: "gut" },
  nacho:  { name: "Nacho", species: "Paw bacterium", scene: "fur", caption: "Between a dog’s toes." },
  dilly:  { name: "Dilly", species: "Dog heartworm", scene: "gut", caption: "In the arteries of a dog’s lungs." },
  teddy:  { name: "Teddy", species: "Water bear", scene: "drop", caption: "In a drop of water on moss." },
  tun:    { name: "Teddy", species: "A dry tun", scene: "dry", caption: "Her head and legs are tucked in." },
  willow: { name: "Willow", species: "Lancet liver fluke", scene: "gut", caption: "Beside Peanut’s brain." }
};

function populateLens(lens, id) {
  const animal = cast[id];
  if (!animal || lens.dataset.id === id) return;
  const profileId = id === "tun" ? "teddy" : id;
  lens.dataset.id = id;
  lens.href = id === "noodle" ? "noodle.html" : `#${profileId}`;
  lens.classList.toggle("profile-link", id !== "noodle");
  lens.setAttribute("aria-label", `Meet ${animal.name}, ${animal.species.toLowerCase()}`);
  one(".find-tag strong", lens).textContent = animal.name;
  one(".find-tag small", lens).textContent = animal.species;
  one(".back use", lens).setAttribute("href", `#${animal.scene}-back`);
  one(".front use", lens).setAttribute("href", `#${animal.scene}-front`);

  const image = one(".resident", lens);
  image.dataset.creature = id;

  if (id === "tun") {
    delete image.dataset.still;
    image.src = "assets/cast/teddy-tun.webp";
  } else {
    image.dataset.still = `assets/cast/${id}-still.webp`;
    refreshPicture(image);
  }

  if (!reduced.matches && image.animate) {
    image.animate(
      [{ opacity: .35, scale: ".87" }, { opacity: 1, scale: "1" }],
      { duration: 280, easing: "ease-out" }
    );
  }
}

function movePlanes(lens, dx, dy) {
  const back = one(".back", lens);
  const front = one(".front", lens);
  const resident = one(".resident", lens);
  if (back) back.style.transform = `translate(${-dx * .13}px, ${-dy * .13}px)`;
  if (resident) resident.style.transform = `translate(${-dx * .23}px, ${-dy * .21}px) rotate(${-dx * .05}deg)`;
  if (front) front.style.transform = `translate(${-dx * .39}px, ${-dy * .36}px)`;
}

/* Mochi's coordinates stay relative to the original sleeping-cat picture. */
function initCat() {
  const map = one("#cat-map");
  if (!map) return;

  const lens = one("#lens");
  const label = one(".find-tag", lens);
  const pause = one(".tour-toggle");
  const spots = all("[data-find]", map);
  const announcement = one("#find-announcement");
  const finds = spots.map(spot => ({
    id: spot.dataset.find,
    x: parseFloat(spot.style.getPropertyValue("--x")) / 100,
    y: parseFloat(spot.style.getPropertyValue("--y")) / 100
  }));

  spots.forEach(spot => {
    const paw = svgElement("svg", { viewBox: "0 0 40 40", "aria-hidden": "true" });
    paw.append(svgElement("use", { href: "#paw" }));
    spot.append(paw);
  });

  let bounds = map.getBoundingClientRect();
  let current = 0;
  let destination = 0;
  let x = finds[0].x;
  let y = finds[0].y;
  let targetX = x;
  let targetY = y;
  let vx = 0;
  let vy = 0;
  let held = null;
  let blockClick = false;
  let automatic = !reduced.matches;
  let visible = false;
  let elapsed = 0;
  let previous = 0;
  let frame = 0;
  let firstEntrance = !reduced.matches;
  let entranceStart = 0;
  let entranceOffset = 0;

  function nearest(px, py) {
    let distance = Infinity;
    let best = 0;
    finds.forEach((find, index) => {
      const d = Math.hypot((find.x - px) * bounds.width, (find.y - py) * bounds.height);
      if (d < distance) {
        distance = d;
        best = index;
      }
    });
    return best;
  }

  function markMet(index) {
    const spot = spots[index];
    if (spot.classList.contains("met")) return;
    spot.classList.add("met");
    spot.setAttribute("aria-label", `${cast[finds[index].id].name}, already met. Look again.`);
  }

  function reveal(index, announce = false) {
    current = index;
    populateLens(lens, finds[index].id);
    spots.forEach((spot, i) => {
      spot.classList.toggle("current", i === index);
      spot.setAttribute("aria-pressed", String(i === index));
    });
    if (announce) {
      const animal = cast[finds[index].id];
      announcement.textContent = `${animal.name}, ${animal.species}. Press Enter to meet ${animal.name}.`;
    }
  }

  function draw() {
    if (!bounds.width) return;
    const radius = lens.offsetWidth / 2;
    const center = clamp(
      x * bounds.width,
      radius + 6 - bounds.left,
      document.documentElement.clientWidth - bounds.left - radius - 6
    );
    const dx = center - .38 * bounds.width;
    const dy = (y - .22) * bounds.height;
    lens.style.transform = `translate(-50%, -50%) translate3d(${dx + entranceOffset}px, ${dy}px, 0)`;

    const screenCenter = center + bounds.left;
    const halfTag = label.offsetWidth / 2;
    const safeCenter = clamp(screenCenter, halfTag + 9, document.documentElement.clientWidth - halfTag - 9);
    lens.style.setProperty("--tag-shift", `${safeCenter - screenCenter}px`);

    const find = finds[current];
    const offsetX = reduced.matches ? 0 : clamp((x - find.x) * bounds.width, -48, 48);
    const offsetY = reduced.matches ? 0 : clamp((y - find.y) * bounds.height, -38, 38);
    movePlanes(lens, offsetX, offsetY);
  }

  function measure() {
    bounds = map.getBoundingClientRect();
    draw();
  }

  function requestUpdate() {
    if (!frame && visible && !document.hidden && !reduced.matches) {
      frame = requestAnimationFrame(update);
    }
  }

  function select(index, announce = false) {
    destination = wrap(index, finds.length);
    targetX = finds[destination].x;
    targetY = finds[destination].y;
    if (reduced.matches) {
      x = targetX;
      y = targetY;
      vx = vy = 0;
      reveal(destination, announce);
      markMet(destination);
      draw();
    } else {
      if (announce) reveal(destination, true);
      requestUpdate();
    }
  }

  function setAutomatic(value) {
    automatic = value && !reduced.matches;
    elapsed = 0;
    pause.classList.toggle("paused", !automatic);
    pause.setAttribute("aria-label", automatic ? "Pause the lens tour" : "Resume the lens tour");
    if (!automatic) {
      firstEntrance = false;
      entranceOffset = 0;
      draw();
    }
    requestUpdate();
  }

  function update(time) {
    frame = 0;
    if (!visible || document.hidden || reduced.matches) {
      previous = 0;
      return;
    }
    const delta = previous ? Math.min(time - previous, 45) : 16;
    previous = time;

    if (firstEntrance) {
      if (!entranceStart) entranceStart = time;
      const t = clamp((time - entranceStart) / 1160, 0, 1);
      entranceOffset = -(bounds.left + bounds.width * .38 + lens.offsetWidth) * (1 - t) ** 3;
      if (t === 1) {
        firstEntrance = false;
        entranceOffset = 0;
        markMet(0);
      }
    } else if (automatic && !held) {
      elapsed += delta;
      if (elapsed > 3900) {
        elapsed = 0;
        select(destination + 1);
      }
      targetX = finds[destination].x + Math.sin(time / 1100) * .007;
      targetY = finds[destination].y + Math.sin(time / 900) * .012;
    }

    const dt = delta / 1000;
    const spring = automatic ? 24 : 150;
    const resistance = automatic ? 8.5 : 21;
    vx = (vx + (targetX - x) * spring * dt) * Math.exp(-resistance * dt);
    vy = (vy + (targetY - y) * spring * dt) * Math.exp(-resistance * dt);
    x += vx * dt;
    y += vy * dt;

    const nearby = nearest(x, y);
    if ((held || automatic) && nearby !== current) reveal(nearby);
    if (!held && !automatic && current !== destination) reveal(destination);

    const find = finds[current];
    if (!firstEntrance && Math.hypot((x - find.x) * bounds.width, (y - find.y) * bounds.height) < 18) {
      markMet(current);
    }

    draw();
    const settled = Math.abs(x - targetX) + Math.abs(y - targetY) < .0004 &&
      Math.abs(vx) + Math.abs(vy) < .004;
    if (automatic || held || !settled || firstEntrance) requestUpdate();
    else previous = 0;
  }

  function choose(index) {
    setAutomatic(false);
    select(index, true);
  }

  function point(event) {
    bounds = map.getBoundingClientRect();
    targetX = clamp((event.clientX - bounds.left) / bounds.width, .04, .96);
    targetY = clamp((event.clientY - bounds.top) / bounds.height, .08, .82);
    destination = nearest(targetX, targetY);
    if (reduced.matches) {
      x = targetX;
      y = targetY;
      reveal(destination);
      draw();
    } else requestUpdate();
  }

  lens.addEventListener("dragstart", event => event.preventDefault());
  lens.addEventListener("pointerdown", event => {
    if (event.button !== 0 || !event.isPrimary) return;
    setAutomatic(false);
    if (event.target.closest(".find-tag")) return;
    blockClick = false;
    held = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: false };
    lens.setPointerCapture(event.pointerId);
    lens.classList.add("dragging");
  });
  lens.addEventListener("pointermove", event => {
    if (!held || held.id !== event.pointerId) return;
    if (Math.hypot(event.clientX - held.x, event.clientY - held.y) > 5) held.moved = true;
    if (held.moved) point(event);
  });

  function release(event) {
    if (!held || held.id !== event.pointerId) return;
    const moved = held.moved;
    held = null;
    lens.classList.remove("dragging");
    if (lens.hasPointerCapture(event.pointerId)) lens.releasePointerCapture(event.pointerId);
    if (moved) {
      blockClick = true;
      select(destination, true);
      setTimeout(() => { blockClick = false; }, 350);
    } else select(current);
  }

  lens.addEventListener("pointerup", release);
  lens.addEventListener("pointercancel", release);
  lens.addEventListener("lostpointercapture", release);
  lens.addEventListener("click", event => {
    if (blockClick && event.detail) {
      event.preventDefault();
      event.stopPropagation();
      blockClick = false;
    } else markMet(current);
  });
  lens.addEventListener("focus", () => setAutomatic(false));
  lens.addEventListener("keydown", event => {
    const directions = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 };
    if (directions[event.key]) {
      event.preventDefault();
      choose(destination + directions[event.key]);
    } else if (event.key === "Home" || event.key === "End") {
      event.preventDefault();
      choose(event.key === "Home" ? 0 : finds.length - 1);
    } else if (event.key === " ") {
      event.preventDefault();
      lens.click();
    }
  });

  spots.forEach((spot, index) => {
    spot.addEventListener("click", () => {
      choose(index);
      lens.focus({ preventScroll: true });
    });
  });

  map.addEventListener("click", event => {
    if (event.target.closest("a,button")) return;
    bounds = map.getBoundingClientRect();
    choose(nearest(
      (event.clientX - bounds.left) / bounds.width,
      (event.clientY - bounds.top) / bounds.height
    ));
  });

  pause.addEventListener("click", () => {
    if (automatic) {
      setAutomatic(false);
      select(current);
    } else {
      setAutomatic(true);
      select(current + 1);
    }
  });

  reduced.addEventListener("change", () => {
    firstEntrance = false;
    entranceOffset = 0;
    setAutomatic(false);
    select(current);
  });

  reveal(0);
  measure();
  if (firstEntrance) {
    entranceOffset = -(bounds.left + bounds.width * .38 + lens.offsetWidth);
    draw();
  } else markMet(0);
  setAutomatic(automatic);
  observeVisibility(one(".room"), onScreen => {
    visible = onScreen;
    previous = 0;
    if (visible) {
      measure();
      requestUpdate();
    }
  });
  document.addEventListener("visibilitychange", () => {
    previous = 0;
    requestUpdate();
  });
  if ("ResizeObserver" in window) {
    const observer = new ResizeObserver(measure);
    observer.observe(map);
    observer.observe(label);
  }
  window.addEventListener("resize", measure);
  document.fonts?.ready.then(measure);
}

initCat();

/* Garden and moss discoveries share a lens, not a page or a tab. */
function initHabitats() {
  for (const world of all(".garden, .moss")) {
    const lens = one(".optic", world);
    const spots = all("[data-world-find]", world);
    const caption = one(".world-caption", world);
    let dry = false;

    function show(id, focus = false) {
      const picture = id === "teddy" && dry ? "tun" : id;
      populateLens(lens, picture);
      caption.textContent = cast[picture].caption;
      spots.forEach(spot => {
        spot.setAttribute("aria-pressed", String(spot.dataset.worldFind === id));
      });
      if (!focus) return;
      lens.focus({ preventScroll: true });
      const rect = lens.getBoundingClientRect();
      if (rect.bottom + 100 > innerHeight || rect.top < 0) {
        lens.scrollIntoView({ behavior: reduced.matches ? "instant" : "smooth", block: "center" });
      }
    }

    spots.forEach(spot => spot.addEventListener("click", () => {
      show(spot.dataset.worldFind, true);
    }));
    show(spots[0].dataset.worldFind);

    const weather = one("#weather", world);
    if (weather) {
      const rain = one(".rain", world);
      let rainTimer;
      for (let i = 0; i < 72; i++) {
        const drop = document.createElement("i");
        drop.style.setProperty("--left", `${(i * 37.6) % 109}%`);
        drop.style.setProperty("--delay", `${(i * .173) % 1.1}s`);
        rain.append(drop);
      }
      weather.addEventListener("click", () => {
        dry = !dry;
        world.classList.toggle("dry", dry);
        world.classList.remove("raining");
        clearTimeout(rainTimer);
        weather.textContent = dry ? "Make it rain" : "Dry the moss";
        show("teddy");
        if (!dry && !reduced.matches) {
          world.classList.add("raining");
          rainTimer = setTimeout(() => world.classList.remove("raining"), 4200);
        }
      });
    }
  }

  all(".world .optic").forEach(lens => {
    lens.addEventListener("pointermove", event => {
      if (event.pointerType !== "mouse" || reduced.matches) return;
      const rect = lens.getBoundingClientRect();
      const dx = ((event.clientX - rect.left) / rect.width - .5) * 60;
      const dy = ((event.clientY - rect.top) / rect.height - .5) * 55;
      movePlanes(lens, dx, dy);
    });
    lens.addEventListener("pointerleave", () => movePlanes(lens, 0, 0));
  });
}

initHabitats();

/* The underside photographs always occupy exactly the same rectangle. */
function initLight() {
  const night = one("#night");
  if (!night) return;
  const button = one("#light");
  const pool = one(".pool", night);
  const sisters = one(".sisters", night);
  const result = one("#light-result");

  for (let i = 0; i < 34; i++) {
    const cell = document.createElement("i");
    const angle = i * 2.39996;
    const radius = 24 + (i % 5) * 4.6;
    cell.style.setProperty("--x", `${47.5 + Math.cos(angle) * radius}%`);
    cell.style.setProperty("--y", `${48 + Math.sin(angle) * radius}%`);
    cell.style.setProperty("--angle", `${i * 51}deg`);
    cell.style.setProperty("--delay", `${i * .041}s`);
    sisters.append(cell);
  }

  button.addEventListener("click", () => {
    const lit = night.classList.toggle("lit");
    button.textContent = lit ? "Turn off her light" : "Turn on her light";
    const description = lit
      ? "Dumpling’s light matches the moonlit water. Her dark shape fades away."
      : "Looking up from below, Dumpling makes a dark shape against the moonlit water.";
    pool.setAttribute("aria-label", description);
    result.textContent = description;
  });
}

initLight();

/* Scroll position controls the passage of time. No wheel or touch events are intercepted. */
function initDescent() {
  const worlds = all("#places > .world");
  if (!worlds.length) return;
  const links = all(".jumps a");
  const jumpBar = one(".jumps");
  const passage = one(".time-passage");
  const stage = one(".time-stage");
  const desert = one(".desert");
  const fishView = one(".fish-view");
  const shellRain = one(".shell-rain");
  const shells = [];
  let queued = false;
  let scrub = false;

  for (let i = 0; i < 38; i++) {
    const shell = svgElement("svg", { viewBox: "-55 -55 110 110" });
    const side = i % 3 === 0;
    shell.append(svgElement("use", { href: side ? "#edge-disc" : "#disc" }));
    shell.style.setProperty("--x", `${3 + (i * 29.93) % 92}%`);
    shell.style.setProperty("--size", `clamp(16px, ${1.5 + (i % 6) * .42}vw, 53px)`);
    shellRain.append(shell);
    shells.push({
      element: shell,
      start: (i * .127) % .49 - .27,
      speed: .39 + (i % 7) * .035,
      spin: (i % 2 ? 1 : -1) * (75 + (i % 8) * 18),
      tilt: side ? 1 : .48 + (i % 5) * .11,
      drift: Math.sin(i * 23) * 42
    });
  }

  function configure() {
    scrub = !reduced.matches && !shortLandscape.matches &&
      CSS.supports("position", "sticky");
    passage.classList.toggle("unused", false);
    one("#ancient").classList.toggle("scrub", scrub);
    shellRain.hidden = !scrub;
    if (!scrub) {
      desert.removeAttribute("inert");
      fishView.style.removeProperty("--fish-shift");
    }
    schedule();
  }

  function paint() {
    queued = false;
    const barHeight = getComputedStyle(jumpBar).position === "sticky" ? jumpBar.offsetHeight : 0;
    let active = 0;
    worlds.forEach((world, i) => {
      if (world.getBoundingClientRect().top <= barHeight + innerHeight * .3) active = i;
    });
    links.forEach((link, i) => {
      if (i === active) link.setAttribute("aria-current", "location");
      else link.removeAttribute("aria-current");
    });

    if (!reduced.matches) {
      const rect = fishView.getBoundingClientRect();
      if (rect.top < innerHeight && rect.bottom > 0) {
        const progress = (innerHeight - rect.top) / (innerHeight + rect.height);
        fishView.style.setProperty("--fish-shift", `${(progress - .5) * 36}px`);
      }
    }

    if (!scrub) return;
    const rect = passage.getBoundingClientRect();
    const height = stage.offsetHeight;
    const distance = Math.max(1, rect.height - height);
    const progress = clamp((barHeight - rect.top) / distance, 0, 1);
    const approach = clamp((innerHeight - rect.top) / innerHeight, 0, 1);

    function interval(start, end) {
      const t = clamp((progress - start) / (end - start), 0, 1);
      return t * t * (3 - 2 * t);
    }

    const pile = clamp(approach * .45 + interval(0, .39) * .55, 0, 1);
    const rock = interval(.18, .56);
    const retreat = interval(.48, .9);
    const reveal = interval(.56, .88);

    stage.style.setProperty("--pile-y", `${(1 - pile) * 58 + rock * 28}%`);
    stage.style.setProperty("--pile-scale", `${.32 + pile * .68}`);
    stage.style.setProperty("--rock-y", `${(1 - rock) * 96}%`);
    stage.style.setProperty("--water-left", `${retreat * 100}%`);
    stage.style.setProperty("--words", `${1 - interval(.31, .5)}`);
    stage.style.setProperty("--reveal", `${reveal}`);
    stage.style.setProperty("--pyramid-y", `${(1 - reveal) * 7}%`);
    desert.toggleAttribute("inert", reveal < .65);

    if (rect.bottom < 0 || rect.top > innerHeight || progress > .91) return;
    const shellTime = progress * 1.13 + (approach - 1) * .21;
    shells.forEach(shell => {
      const t = clamp((shellTime - shell.start) / shell.speed, 0, 1);
      const y = (t * .83 - .09) * height;
      const x = Math.sin(t * Math.PI) * shell.drift;
      shell.element.style.opacity = `${Math.min(1, t * 9, (1 - t) * 13)}`;
      shell.element.style.transform =
        `translate(${x}px,${y}px) rotate(${t * shell.spin}deg) scaleY(${shell.tilt})`;
    });
  }

  function schedule() {
    if (!queued) {
      queued = true;
      requestAnimationFrame(paint);
    }
  }

  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", schedule);
  window.addEventListener("load", schedule);
  reduced.addEventListener("change", configure);
  shortLandscape.addEventListener("change", configure);
  configure();
}

initDescent();

/* Native horizontal scrolling, with optional buttons for a mouse. */
function initSizeStrip() {
  const strip = one(".size-strip");
  if (!strip) return;
  const stops = all(".size-stop", strip);
  const buttons = all("[data-scroll]");

  function updateButtons() {
    buttons[0].disabled = strip.scrollLeft < 3;
    buttons[1].disabled = strip.scrollLeft + strip.clientWidth >= strip.scrollWidth - 3;
  }

  buttons.forEach(button => {
    button.addEventListener("click", () => {
      const step = stops[1].offsetLeft - stops[0].offsetLeft;
      strip.scrollBy({
        left: step * Number(button.dataset.scroll),
        behavior: reduced.matches ? "instant" : "smooth"
      });
    });
  });
  strip.addEventListener("scroll", updateButtons, { passive: true });
  window.addEventListener("resize", updateButtons);
  updateButtons();
}

initSizeStrip();

/* A word prefix matches. Letters buried in the middle of a word do not. */
function initGuide() {
  const search = one("#search");
  if (!search) return;
  const filters = all(".filters button");
  const entries = all(".entry");
  const count = one(".result-count");
  const hosts = one(".host-section");
  const creatures = one(".creatures");
  const empty = one(".no-results");
  let kind = "all";

  function words(text) {
    return text.toLowerCase().normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[’']/g, "")
      .split(/[^a-z0-9]+/)
      .filter(Boolean);
  }

  const index = entries.map(entry => {
    const group = filters.find(button => button.dataset.kind === entry.dataset.kind);
    const text = [
      ...all("strong, summary span, a > span, .bio i, .bio p", entry).map(el => el.textContent),
      entry.dataset.keys || "",
      group?.textContent || ""
    ].join(" ");
    return { entry, tokens: words(text) };
  });

  function filter() {
    const query = words(search.value);
    let creatureCount = 0;
    let hostCount = 0;

    for (const { entry, tokens } of index) {
      const category = kind === "all" || entry.dataset.kind === kind;
      const matches = query.every(term => tokens.some(token => token.startsWith(term)));
      entry.hidden = !category || !matches;
      if (!entry.hidden) {
        if (entry.dataset.kind === "hosts") hostCount++;
        else creatureCount++;
      }
    }

    creatures.hidden = creatureCount === 0;
    hosts.hidden = hostCount === 0;
    empty.hidden = creatureCount + hostCount !== 0;
    count.textContent = kind === "hosts"
      ? `${hostCount} ${hostCount === 1 ? "animal" : "animals"}`
      : `${creatureCount} ${creatureCount === 1 ? "creature" : "creatures"}`;

    filters.forEach(button => {
      button.setAttribute("aria-pressed", String(button.dataset.kind === kind));
    });
  }

  filters.forEach(button => button.addEventListener("click", () => {
    kind = button.dataset.kind;
    filter();
  }));
  search.addEventListener("input", filter);
  one("#reset-guide").addEventListener("click", () => {
    kind = "all";
    search.value = "";
    filter();
    search.focus();
  });

  function focusSearch() {
    closeMenu();
    one("#guide").scrollIntoView({ block: "start" });
    search.focus({ preventScroll: true });
  }

  one(".search-link").addEventListener("click", event => {
    event.preventDefault();
    focusSearch();
  });
  function reachSearch() {
    if (location.hash === "#search") focusSearch();
  }
  window.addEventListener("hashchange", reachSearch);
  window.addEventListener("load", reachSearch);
  filter();
}

initGuide();

/* Keep the original details elements available without dialog support. */
function initProfiles() {
  const dialog = one(".profile");
  if (!dialog || !dialog.showModal) return;
  const content = one(".profile-content", dialog);
  let returnFocus;

  function openProfile(id, trigger) {
    const entry = document.getElementById(id);
    if (!entry?.classList.contains("entry")) return false;
    const summary = one("summary", entry);
    if (!summary) return false;

    returnFocus = trigger || summary;
    unregisterPictures(content);
    const image = one("img", summary).cloneNode(true);
    image.className = "profile-image";
    image.loading = "eager";
    image.alt = "";
    const name = document.createElement("h2");
    name.id = "profile-name";
    name.textContent = one("strong", summary).textContent;
    const species = document.createElement("p");
    species.className = "common-name";
    species.textContent = one("span", summary).textContent;
    const bio = one(".bio", entry).cloneNode(true);

    content.replaceChildren(image, name, species, bio);
    dialog.classList.toggle("dark-specimen", entry.classList.contains("dark-specimen"));
    dialog.dataset.id = id;
    all("img", content).forEach(registerPicture);
    if (!dialog.open) dialog.showModal();
    dialog.scrollTop = 0;
    one(".close-dialog", dialog).focus({ preventScroll: true });
    return true;
  }

  document.addEventListener("click", event => {
    if (event.defaultPrevented || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const link = event.target.closest("a.profile-link");
    const summary = event.target.closest(".entry summary");
    if (link) {
      const href = link.getAttribute("href");
      if (href.startsWith("#") && openProfile(href.slice(1), link)) event.preventDefault();
    } else if (summary) {
      if (openProfile(summary.closest(".entry").id, summary)) event.preventDefault();
    }
  });

  one(".close-dialog", dialog).addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const box = dialog.getBoundingClientRect();
    if (event.clientX < box.left || event.clientX > box.right ||
        event.clientY < box.top || event.clientY > box.bottom) dialog.close();
  });

  dialog.addEventListener("close", () => {
    unregisterPictures(content);
    if (returnFocus?.isConnected && !returnFocus.closest("[hidden]")) {
      returnFocus.focus({ preventScroll: true });
    }
    if (location.hash === `#${dialog.dataset.id}`) {
      history.replaceState(null, "", `${location.pathname}${location.search}#guide`);
    }
  });

  function fromHash() {
    const entry = document.getElementById(location.hash.slice(1));
    if (entry?.classList.contains("entry") && !dialog.open) {
      openProfile(entry.id, one("summary", entry));
    }
  }
  fromHash();
  window.addEventListener("hashchange", fromHash);
}

initProfiles();

/* The life cycle uses the same six illustrated scenes as the unenhanced page. */
function initCycle() {
  const cycle = one(".cycle");
  if (!cycle) return;

  const steps = all(".steps li", cycle);
  const nodes = one(".cycle-nodes", cycle);
  const scene = one(".cycle-window", cycle);
  const traveller = one(".orbit-traveller", cycle);
  const playButton = one("#cycle-play");
  const count = one("#cycle-count");
  const nodeButtons = [];
  const duration = 6500;

  let active = 0;
  let angle = -120;
  let playing = !reduced.matches;
  let visible = false;
  let elapsed = 0;
  let previous = 0;
  let frame = 0;
  let started = false;

  steps.forEach((step, index) => {
    const radians = (-120 + index * 60) * Math.PI / 180;
    const node = document.createElement("button");
    node.className = "cycle-node";
    node.style.setProperty("--x", `${50 + 45 * Math.cos(radians)}%`);
    node.style.setProperty("--y", `${50 + (272 / 6) * Math.sin(radians)}%`);
    node.setAttribute("aria-label", `Step ${index + 1}: ${one("h3", step).textContent}`);
    const image = document.createElement("img");
    image.src = `assets/cast/${step.dataset.thumb}-still.webp`;
    image.alt = "";
    image.className = "fixed-art";
    const number = document.createElement("span");
    number.textContent = index + 1;
    node.append(image, number);
    nodes.append(node);
    nodeButtons.push(node);

    node.addEventListener("click", () => choose(index));
    node.addEventListener("keydown", event => {
      const direction = { ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1 }[event.key];
      let next;
      if (direction) next = index + direction;
      if (event.key === "Home") next = 0;
      if (event.key === "End") next = steps.length - 1;
      if (next === undefined) return;
      event.preventDefault();
      choose(wrap(next, steps.length));
      nodeButtons[active].focus();
    });
  });

  function drawGrowth(drawing) {
    const parts = one(".growing-parts", drawing);
    if (!parts) return;
    parts.replaceChildren();
    [...one("#drawn-noodle").children].forEach((piece, index) => {
      const group = svgElement("g");
      group.style.setProperty("--delay", `${index * .24}s`);
      group.append(piece.cloneNode(true));
      parts.append(group);
    });
  }

  function show(index, direction = 0) {
    const next = wrap(index, steps.length);
    let distance = next - active;
    if (direction) distance = direction;
    else if (distance > 3) distance -= 6;
    else if (distance < -3) distance += 6;

    angle += distance * 60;
    traveller.style.setProperty("--angle", `${angle}deg`);
    active = next;
    elapsed = 0;
    previous = 0;

    steps.forEach((step, i) => {
      step.classList.toggle("active", i === active);
      if (i === active) nodeButtons[i].setAttribute("aria-current", "step");
      else nodeButtons[i].removeAttribute("aria-current");
    });

    unregisterPictures(scene);
    const drawing = one(".step-art", steps[active]).cloneNode(true);
    drawGrowth(drawing);
    scene.replaceChildren(drawing);

    all("img", drawing).forEach(image => {
      image.loading = "eager";
      registerPicture(image);
    });
    count.textContent = `Step ${active + 1} of ${steps.length}`;
    count.setAttribute("aria-label", `${count.textContent}: ${one("h3", steps[active]).textContent}`);
  }

  function tick(time) {
    frame = 0;
    if (!visible || !playing || document.hidden) {
      previous = 0;
      return;
    }
    if (previous) elapsed += Math.min(time - previous, 90);
    previous = time;
    if (elapsed >= duration) show(active + 1, 1);
    frame = requestAnimationFrame(tick);
  }

  function schedule() {
    if (!frame && playing && visible && !document.hidden) frame = requestAnimationFrame(tick);
  }

  function setPlaying(value, freeze = true) {
    playing = value;
    previous = 0;
    cycle.classList.toggle("frozen", !playing && freeze);
    playButton.classList.toggle("playing", playing);
    one("span", playButton).textContent = playing ? "Pause loop" : "Play loop";
    playButton.setAttribute("aria-label", playing ? "Pause life cycle" : "Play life cycle");
    count.setAttribute("aria-live", playing ? "off" : "polite");
    refreshPictures();
    if (playing) schedule();
    else {
      cancelAnimationFrame(frame);
      frame = 0;
    }
  }

  function choose(index, direction = 0) {
    setPlaying(false, false);
    show(index, direction);
  }

  one("#cycle-prev").addEventListener("click", () => choose(active - 1, -1));
  one("#cycle-next").addEventListener("click", () => choose(active + 1, 1));
  playButton.addEventListener("click", () => {
    if (playing) setPlaying(false);
    else {
      if (!cycle.classList.contains("frozen")) show(active);
      setPlaying(true);
    }
  });

  cycle.addEventListener("pointerdown", event => {
    if (!event.target.closest("#cycle-play")) setPlaying(false);
  });
  cycle.addEventListener("focusin", event => {
    if (event.target === playButton || !event.target.matches(":focus-visible")) return;
    if (playing) setPlaying(false);
  });

  cycle.classList.add("offscreen");
  show(0);
  setPlaying(playing, false);

  observeVisibility(one(".cycle-wheel"), onScreen => {
    visible = onScreen;
    previous = 0;
    cycle.classList.toggle("offscreen", !visible);
    if (visible && !started) {
      started = true;
      if (playing) show(active);
    }
    refreshPictures();
    schedule();
  }, .28);

  document.addEventListener("visibilitychange", () => {
    previous = 0;
    cycle.classList.toggle("offscreen", !visible || document.hidden);
    schedule();
  });
  reduced.addEventListener("change", () => {
    setPlaying(false, false);
    show(active);
  });
}

initCycle();

/* One centimetre occupies 20 units of the shared 1,400-unit drawing. */
function initLength() {
  const control = one("#worm-length");
  if (!control) return;
  const output = one("#worm-output");
  const svg = one("#worm-bar");
  const drawing = one("#scale-drawing");

  function draw() {
    const length = Number(control.value);
    const total = length * 20;
    const headWidth = 31;
    const bodyLength = total - headWidth;
    const pieces = Math.max(8, Math.round(bodyLength / 20));
    const fragment = document.createDocumentFragment();

    const weights = Array.from({ length: pieces }, (_, i) => {
      const t = i / Math.max(1, pieces - 1);
      return .48 + t * 1.04;
    });
    const sum = weights.reduce((a, b) => a + b, 0);
    let x = headWidth;

    for (let i = 0; i < pieces; i++) {
      const t = i / Math.max(1, pieces - 1);
      const width = bodyLength * weights[i] / sum;
      const middle = x + width / 2;
      const y = 50 + Math.sin((middle - headWidth) / 83) * 5;
      const rotation = Math.cos((middle - headWidth) / 83) * 3.4;
      fragment.append(svgElement("use", {
        href: "#worm-piece",
        transform: `translate(${middle} ${y}) rotate(${rotation}) scale(${(width + .8) / 43} ${.43 + t * .46})`
      }));
      x += width;
    }

    fragment.append(svgElement("use", {
      href: "#worm-face",
      transform: "translate(16 50) scale(.77)"
    }));
    drawing.replaceChildren(fragment);
    output.value = `${length} cm`;
    control.setAttribute("aria-valuetext", `${length} centimetres`);
    svg.setAttribute("aria-label", `A ${length} cm tapeworm`);
  }

  control.addEventListener("input", draw);
  draw();
}

initLength();