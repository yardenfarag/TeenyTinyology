"use strict";

document.documentElement.classList.add("js");

const one = (selector, root = document) => root.querySelector(selector);
const all = (selector, root = document) => [...root.querySelectorAll(selector)];
const reduced = window.matchMedia("(prefers-reduced-motion: reduce)");
const clamp = (value, min, max) => Math.max(min, Math.min(max, value));
const modulo = (value, length) => (value % length + length) % length;

const cast = {
  pip:     { name: "Pip",     species: "Cat flea",               scene: "fur",   width: 460, height: 346 },
  noodle:  { name: "Noodle",  species: "Flea tapeworm",          scene: "gut",   width: 760, height: 453 },
  waffle:  { name: "Waffle",  species: "Ear mite",               scene: "ear",   width: 303, height: 480 },
  lime:    { name: "Lime",    species: "Ringworm fungus",        scene: "hair",  width: 620, height: 451 },
  cashew:  { name: "Cashew",  species: "Toxoplasma",             scene: "gut",   width: 480, height: 240 },
  nacho:   { name: "Nacho",   species: "Paw bacterium",          scene: "fur",   width: 520, height: 187, caption: "Between a dog’s toes." },
  dilly:   { name: "Dilly",   species: "Dog heartworm",          scene: "gut",   width: 680, height: 282, caption: "A mosquito bite can carry Dilly to a dog." },
  teddy:   { name: "Teddy",   species: "Water bear",             scene: "drop",  width: 620, height: 280, caption: "In a drop of water on moss." },
  willow:  { name: "Willow",  species: "Lancet liver fluke",     scene: "gut",   width: 157, height: 281, caption: "Beside an ant’s brain." },
  twinkle: { name: "Twinkle", species: "Glowing bacterium",      scene: "sea",   width: 560, height: 560, caption: "In a pocket in a squid’s belly." },
  penny:   { name: "Penny",   species: "Nummulite",              scene: "stone", width: 560, height: 522, caption: "About fifty million years ago." },
  pesto:   { name: "Pesto",   species: "Grass-digesting bacterium", scene: "gut", width: 560, height: 205, caption: "In the rumen, the biggest part of a cow’s stomach." }
};

/* Pause animated WebPs outside the page's visible neighbourhood. */
const castImages = new Set();
const imageVisibility = new WeakMap();

function useStill(image, still) {
  const original = image.dataset.loop;
  if (!original) return;
  const desired = still ? original.replace(/\.webp$/, "-still.webp") : original;
  if (image.getAttribute("src") !== desired) image.setAttribute("src", desired);
}

function refreshImage(image) {
  const still = reduced.matches || document.hidden || imageVisibility.get(image) === false;
  useStill(image, still);
}

const imageObserver = "IntersectionObserver" in window
  ? new IntersectionObserver(entries => {
      for (const entry of entries) {
        imageVisibility.set(entry.target, entry.isIntersecting);
        refreshImage(entry.target);
      }
    }, { rootMargin: "100px 0px" })
  : null;

function registerImage(image) {
  const source = image.dataset.loop || image.getAttribute("src");
  if (!source || !source.includes("../mockup/assets/cast/") || source.includes("teddy-tun")) return;
  image.dataset.loop = source.replace("-still.webp", ".webp");
  castImages.add(image);
  refreshImage(image);
  imageObserver?.observe(image);
}

function unregisterImages(parent) {
  all("img", parent).forEach(image => {
    imageObserver?.unobserve(image);
    castImages.delete(image);
  });
}

function updateImages() {
  for (const image of castImages) {
    if (image.isConnected) refreshImage(image);
    else {
      imageObserver?.unobserve(image);
      castImages.delete(image);
    }
  }
}

all("img").forEach(registerImage);
document.addEventListener("visibilitychange", updateImages);
reduced.addEventListener("change", updateImages);

/* One animation clock, shared by the lens and the life cycle. */
const animations = new Set();
let frame = 0;
let previousTime = 0;

function animate(time) {
  frame = 0;
  const delta = previousTime ? Math.min(time - previousTime, 50) : 16;
  previousTime = time;
  for (const animation of [...animations]) {
    if (animation(time, delta) === false) animations.delete(animation);
  }
  if (animations.size && !document.hidden) frame = requestAnimationFrame(animate);
  else previousTime = 0;
}

function run(animation) {
  animations.add(animation);
  if (!frame && !document.hidden) frame = requestAnimationFrame(animate);
}

function stop(animation) {
  animations.delete(animation);
}

document.addEventListener("visibilitychange", () => {
  if (document.hidden) {
    cancelAnimationFrame(frame);
    frame = 0;
    previousTime = 0;
  } else if (animations.size && !frame) {
    frame = requestAnimationFrame(animate);
  }
});

function watchVisibility(element, callback) {
  const initial = element.getBoundingClientRect();
  callback(initial.bottom > 0 && initial.top < window.innerHeight);
  if ("IntersectionObserver" in window) {
    const observer = new IntersectionObserver(entries => {
      for (const entry of entries) callback(entry.isIntersecting);
    });
    observer.observe(element);
  } else {
    window.addEventListener("scroll", () => {
      const rect = element.getBoundingClientRect();
      callback(rect.bottom > 0 && rect.top < window.innerHeight);
    }, { passive: true });
  }
}

/* Navigation */
const menu = one(".menu-toggle");
const navigation = one("#navigation");

function closeMenu() {
  navigation?.classList.remove("open");
  menu?.setAttribute("aria-expanded", "false");
  menu?.setAttribute("aria-label", "Open navigation");
}

menu?.addEventListener("click", () => {
  if (navigation.classList.contains("open")) closeMenu();
  else {
    navigation.classList.add("open");
    menu.setAttribute("aria-expanded", "true");
    menu.setAttribute("aria-label", "Close navigation");
  }
});

navigation?.addEventListener("click", closeMenu);
document.addEventListener("keydown", event => {
  if (event.key === "Escape" && navigation?.classList.contains("open")) {
    closeMenu();
    menu.focus();
  }
});
document.addEventListener("click", event => {
  if (!event.target.closest(".masthead")) closeMenu();
});

/* Reuse a lens without replacing its focusable anchor. */
function populateLens(lens, id) {
  const animal = cast[id];
  if (!animal || lens.dataset.id === id) return;

  lens.dataset.id = id;
  lens.href = id === "noodle" ? "noodle.html" : `#${id}`;
  lens.classList.toggle("profile-link", id !== "noodle");
  lens.setAttribute("aria-label", `Meet ${animal.name}, ${animal.species.toLowerCase()}`);

  one(".find-tag strong", lens).textContent = animal.name;
  one(".find-tag small", lens).textContent = animal.species;

  const back = one(".back use", lens);
  const front = one(".front use", lens);
  if (back) back.setAttribute("href", `#${animal.scene}-back`);
  if (front) front.setAttribute("href", `#${animal.scene}-front`);

  const image = one(".resident", lens);
  image.dataset.creature = id;
  image.width = animal.width;
  image.height = animal.height;
  image.dataset.loop = `../mockup/assets/cast/${id}.webp`;
  refreshImage(image);

  if (!reduced.matches && image.animate) {
    image.animate([
      { opacity: .35, scale: ".9" },
      { opacity: 1, scale: "1" }
    ], { duration: 250, easing: "ease-out" });
  }
}

/* The cat's coordinates are fractions of the original transparent artwork. */
function initCat() {
  const map = one("#cat-map");
  if (!map) return;

  const lens = one("#lens");
  const back = one(".back", lens);
  const front = one(".front", lens);
  const resident = one(".resident", lens);
  const spots = all("[data-find]", map);
  const pause = one(".tour-toggle");
  const announcement = one("#find-announcement");
  const finds = [
    { id: "pip", x: .38, y: .22 },
    { id: "noodle", x: .45, y: .62 },
    { id: "waffle", x: .71, y: .12 },
    { id: "lime", x: .14, y: .48 },
    { id: "cashew", x: .60, y: .45 }
  ];

  let bounds;
  let lensWidth;
  let current = 0;
  let destination = 0;
  let x = .38;
  let y = .22;
  let targetX = x;
  let targetY = y;
  let velocityX = 0;
  let velocityY = 0;
  let automatic = !reduced.matches;
  let visible = false;
  let elapsed = 0;
  let driftTime = 0;
  let held = null;
  let blockClick = false;

  function measure() {
    bounds = map.getBoundingClientRect();
    lensWidth = lens.offsetWidth;
    draw();
  }

  function nearest(px, py) {
    let shortest = Infinity;
    let index = 0;
    finds.forEach((find, i) => {
      const distance = Math.hypot(
        (find.x - px) * bounds.width,
        (find.y - py) * bounds.height
      );
      if (distance < shortest) {
        shortest = distance;
        index = i;
      }
    });
    return index;
  }

  function reveal(index, announce = false) {
    current = index;
    const find = finds[index];
    populateLens(lens, find.id);
    spots.forEach((spot, i) => {
      spot.classList.toggle("current", i === index);
      spot.setAttribute("aria-pressed", String(i === index));
    });
    if (announce) {
      const animal = cast[find.id];
      announcement.textContent = `${animal.name}, ${animal.species}. Press Enter to open.`;
    }
  }

  function draw() {
    if (!bounds?.width) return;
    const centerX = clamp(
      x * bounds.width,
      lensWidth / 2 + 5 - bounds.left,
      window.innerWidth - bounds.left - lensWidth / 2 - 5
    );
    const centerY = y * bounds.height;
    const dx = centerX - .38 * bounds.width;
    const dy = centerY - .22 * bounds.height;
    lens.style.transform = `translate(-50%, -50%) translate3d(${dx}px, ${dy}px, 0)`;

    const find = finds[current];
    const offsetX = clamp((x - find.x) * bounds.width, -58, 58);
    const offsetY = clamp((y - find.y) * bounds.height, -45, 45);

    back.style.transform = `translate3d(${-offsetX * .12}px, ${-offsetY * .12}px, 0)`;
    resident.style.transform = `translate3d(${-offsetX * .20}px, ${-offsetY * .19}px, 0) rotate(${offsetX * -.05}deg)`;
    front.style.transform = `translate3d(${-offsetX * .30}px, ${-offsetY * .3}px, 0)`;
  }

  function select(index, immediate = false, announce = false) {
    destination = modulo(index, finds.length);
    targetX = finds[destination].x;
    targetY = finds[destination].y;
    if (immediate || reduced.matches) {
      x = targetX;
      y = targetY;
      velocityX = velocityY = 0;
      reveal(destination, announce);
      draw();
    } else {
      if (announce) reveal(destination, true);
      if (visible) run(update);
    }
  }

  function setAutomatic(value) {
    automatic = value && !reduced.matches;
    elapsed = 0;
    pause.setAttribute("aria-pressed", String(!automatic));
    pause.setAttribute("aria-label", automatic ? "Pause the lens tour" : "Resume the lens tour");
    if (automatic && visible) run(update);
  }

  function update(time, delta) {
    if (!visible || reduced.matches) return false;
    if (automatic && !held) {
      elapsed += delta;
      driftTime += delta;
      if (elapsed >= 3450) {
        elapsed = 0;
        select(destination + 1);
      }
      targetX = finds[destination].x + Math.sin(driftTime / 1200) * .006;
      targetY = finds[destination].y + Math.sin(driftTime / 900) * .012;
    }

    const dt = delta / 1000;
    const spring = automatic ? 21 : 125;
    const resistance = automatic ? 8.2 : 19;
    velocityX += (targetX - x) * spring * dt;
    velocityY += (targetY - y) * spring * dt;
    velocityX *= Math.exp(-resistance * dt);
    velocityY *= Math.exp(-resistance * dt);
    x += velocityX * dt;
    y += velocityY * dt;

    const next = nearest(x, y);
    if (next !== current && (automatic || held)) reveal(next);
    if (!automatic && !held && destination !== current) reveal(destination);

    draw();
    if (!automatic && !held &&
        Math.abs(targetX - x) < .0002 &&
        Math.abs(targetY - y) < .0002 &&
        Math.abs(velocityX) < .002 &&
        Math.abs(velocityY) < .002) {
      x = targetX;
      y = targetY;
      draw();
      return false;
    }
    return true;
  }

  function choose(index) {
    setAutomatic(false);
    select(index, reduced.matches, true);
  }

  function point(event) {
    bounds = map.getBoundingClientRect();
    targetX = clamp((event.clientX - bounds.left) / bounds.width, .07, .93);
    targetY = clamp((event.clientY - bounds.top) / bounds.height, .1, .82);
    destination = nearest(targetX, targetY);
    if (reduced.matches) {
      x = targetX;
      y = targetY;
      reveal(destination);
      draw();
    } else if (visible) run(update);
  }

  lens.addEventListener("pointerdown", event => {
    if (event.button !== 0 || event.target.closest(".find-tag") || !event.isPrimary) return;
    setAutomatic(false);
    blockClick = false;
    held = { id: event.pointerId, x: event.clientX, y: event.clientY, moved: false };
    lens.setPointerCapture(event.pointerId);
    lens.classList.add("dragging");
  });

  lens.addEventListener("pointermove", event => {
    if (!held || event.pointerId !== held.id) return;
    if (Math.hypot(event.clientX - held.x, event.clientY - held.y) > 5) held.moved = true;
    if (held.moved) point(event);
  });

  function release(event) {
    if (!held || event.pointerId !== held.id) return;
    const moved = held.moved;
    held = null;
    lens.classList.remove("dragging");
    if (lens.hasPointerCapture(event.pointerId)) lens.releasePointerCapture(event.pointerId);
    if (moved) {
      blockClick = true;
      select(destination, reduced.matches, true);
      window.setTimeout(() => { blockClick = false; }, 350);
    } else select(current);
  }

  lens.addEventListener("pointerup", release);
  lens.addEventListener("pointercancel", release);
  lens.addEventListener("lostpointercapture", release);
  lens.addEventListener("dragstart", event => event.preventDefault());
  lens.addEventListener("click", event => {
    if (blockClick && event.detail !== 0) {
      event.preventDefault();
      event.stopPropagation();
      blockClick = false;
    }
  });
  lens.addEventListener("focus", () => setAutomatic(false));
  lens.addEventListener("keydown", event => {
    const direction = {
      ArrowRight: 1, ArrowDown: 1, ArrowLeft: -1, ArrowUp: -1
    }[event.key];
    if (direction) {
      event.preventDefault();
      choose(destination + direction);
    } else if (event.key === "Home" || event.key === "End") {
      event.preventDefault();
      choose(event.key === "Home" ? 0 : finds.length - 1);
    } else if (event.key === " ") {
      event.preventDefault();
      lens.click();
    }
  });

  /* Uncaptured touches keep native page scrolling. Only the glass is draggable. */
  map.addEventListener("click", event => {
    if (event.target.closest("a,button")) return;
    bounds = map.getBoundingClientRect();
    const px = (event.clientX - bounds.left) / bounds.width;
    const py = (event.clientY - bounds.top) / bounds.height;
    choose(nearest(px, py));
  });

  spots.forEach((spot, index) => {
    spot.addEventListener("click", () => {
      choose(index);
      lens.focus({ preventScroll: true });
    });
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
    setAutomatic(!reduced.matches);
    if (reduced.matches) {
      stop(update);
      select(current, true);
    }
  });

  reveal(0);
  measure();
  setAutomatic(!reduced.matches);
  watchVisibility(one(".room"), onScreen => {
    visible = onScreen;
    one(".room").classList.toggle("offscreen", !visible);
    if (visible) {
      measure();
      if (!reduced.matches) run(update);
    } else stop(update);
  });

  if ("ResizeObserver" in window) new ResizeObserver(measure).observe(map);
  window.addEventListener("resize", measure, { passive: true });
}

initCat();

/* Move between whole illustrated places, not separate pages. */
function initWorlds() {
  const worlds = all(".world");
  if (!worlds.length) return;
  const tabs = all(".place-tabs a");
  let active = 0;

  function show(index) {
    active = modulo(index, worlds.length);
    worlds.forEach((world, i) => {
      world.hidden = i !== active;
      world.classList.toggle("entered", i === active);
      tabs[i].setAttribute("aria-current", i === active ? "true" : "false");
    });
  }

  tabs.forEach((tab, index) => {
    tab.addEventListener("click", event => {
      event.preventDefault();
      show(index);
    });
    tab.addEventListener("keydown", event => {
      if (!["ArrowLeft", "ArrowRight"].includes(event.key)) return;
      event.preventDefault();
      show(index + (event.key === "ArrowRight" ? 1 : -1));
      tabs[active].focus();
    });
  });

  all("[data-place-move]").forEach(button => {
    button.addEventListener("click", () => show(active + Number(button.dataset.placeMove)));
  });

  for (const world of worlds) {
    const lens = one(".optic", world);
    const spots = all(".world-spot", world);
    const caption = one(".world-caption", world);

    function focusResident(id) {
      populateLens(lens, id);
      caption.textContent = cast[id].caption;
      spots.forEach(spot => spot.setAttribute("aria-pressed", String(spot.dataset.worldFind === id)));
    }

    spots.forEach(spot => {
      spot.addEventListener("click", () => {
        focusResident(spot.dataset.worldFind);
        lens.focus({ preventScroll: true });
        const rect = lens.getBoundingClientRect();
        if (rect.bottom + 75 > window.innerHeight) {
          lens.scrollIntoView({ behavior: reduced.matches ? "instant" : "smooth", block: "center" });
        }
      });
    });
    if (spots[0]) focusResident(spots[0].dataset.worldFind);

    lens.addEventListener("pointermove", event => {
      if (reduced.matches || event.pointerType !== "mouse") return;
      const rect = lens.getBoundingClientRect();
      const px = (event.clientX - rect.left) / rect.width - .5;
      const py = (event.clientY - rect.top) / rect.height - .5;
      const image = one(".resident", lens);
      image.style.transform = `translate3d(${px * 11}px, ${py * 10}px, 0) rotate(${px * 6}deg)`;
    });
    lens.addEventListener("pointerleave", () => {
      one(".resident", lens).style.transform = "";
    });
  }

  const fromHash = worlds.findIndex(world => `#${world.id}` === location.hash);
  show(fromHash < 0 ? 0 : fromHash);
  window.addEventListener("hashchange", () => {
    const index = worlds.findIndex(world => `#${world.id}` === location.hash);
    if (index >= 0) {
      show(index);
      worlds[index].scrollIntoView({ block: "start" });
    }
  });
}

initWorlds();

/* Search is local. The HTML remains the source of the profile text. */
function initGuide() {
  const search = one("#search");
  if (!search) return;

  const entries = all(".entry");
  const filters = all(".filters button");
  const count = one(".result-count");
  const noResults = one(".no-results");
  let kind = "all";

  function normalize(text) {
    return text.toLowerCase().normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .replace(/[’']/g, "")
      .replace(/[^a-z0-9]+/g, " ")
      .trim();
  }

  const index = entries.map(entry => {
    const group = filters.find(filter => filter.dataset.kind === entry.dataset.kind);
    return {
      entry,
      text: normalize(`${entry.textContent} ${entry.dataset.keys || ""} ${group?.textContent || ""}`)
    };
  });

  function filter() {
    const words = normalize(search.value).split(" ").filter(Boolean);
    let shown = 0;
    index.forEach(({ entry, text }) => {
      const category = kind === "all" || entry.dataset.kind === kind;
      const matches = words.every(word => text.includes(word));
      entry.hidden = !(category && matches);
      if (!entry.hidden) shown++;
    });
    count.textContent = `${shown} ${shown === 1 ? "creature" : "creatures"}`;
    noResults.hidden = shown !== 0;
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

  function reachSearch() {
    if (location.hash === "#search") {
      search.focus({ preventScroll: true });
      one("#guide").scrollIntoView({ block: "start" });
    }
  }

  one(".search-link")?.addEventListener("click", event => {
    event.preventDefault();
    closeMenu();
    one("#guide").scrollIntoView({ block: "start" });
    search.focus({ preventScroll: true });
  });

  filter();
  window.addEventListener("hashchange", reachSearch);
  window.addEventListener("load", reachSearch, { once: true });
}

initGuide();

/* Native dialogs supply focus containment, Escape and accessible modal semantics. */
function initProfiles() {
  const dialog = one(".profile");
  if (!dialog || !dialog.showModal) return;

  const content = one(".profile-content", dialog);
  let returnFocus = null;

  function openProfile(id, trigger) {
    const entry = document.getElementById(id);
    if (!entry?.classList.contains("entry")) return false;

    const summary = one("summary", entry);
    if (!summary) return false;

    returnFocus = trigger || summary;
    unregisterImages(content);
    content.replaceChildren();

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
    const facts = one(".bio", entry).cloneNode(true);
    const upcoming = document.createElement("p");
    upcoming.className = "coming";
    upcoming.textContent = "Full page coming soon";

    content.append(image, name, species, facts, upcoming);
    dialog.classList.toggle("dark-specimen", entry.classList.contains("dark-specimen"));
    dialog.dataset.id = id;
    all("img", content).forEach(registerImage);
    dialog.showModal();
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
      if (href?.startsWith("#") && openProfile(href.slice(1), link)) event.preventDefault();
    } else if (summary) {
      const entry = summary.closest(".entry");
      if (openProfile(entry.id, summary)) event.preventDefault();
    }
  });

  one(".close-dialog", dialog).addEventListener("click", () => dialog.close());
  dialog.addEventListener("click", event => {
    if (event.target !== dialog) return;
    const rect = dialog.getBoundingClientRect();
    if (event.clientX < rect.left || event.clientX > rect.right ||
        event.clientY < rect.top || event.clientY > rect.bottom) dialog.close();
  });

  dialog.addEventListener("close", () => {
    unregisterImages(content);
    if (returnFocus?.isConnected && !returnFocus.closest("[hidden]")) {
      returnFocus.focus({ preventScroll: true });
    }
    if (location.hash === `#${dialog.dataset.id}`) {
      history.replaceState(null, "", `${location.pathname}${location.search}#guide`);
    }
  });

  function fromHash() {
    const id = location.hash.slice(1);
    const entry = document.getElementById(id);
    if (!entry?.classList.contains("entry") || !one("summary", entry)) return;
    if (!dialog.open) openProfile(id, one("summary", entry));
  }

  fromHash();
  window.addEventListener("hashchange", fromHash);
}

initProfiles();

/* Life cycle: all six drawings and their descriptions exist without scripting. */
function initCycle() {
  const cycle = one(".cycle");
  if (!cycle) return;

  const steps = all(".steps li", cycle);
  const nodes = one(".cycle-nodes", cycle);
  const scene = one(".cycle-window", cycle);
  const playButton = one("#cycle-play");
  const progress = one(".cycle-progress span");
  const count = one("#cycle-count");
  const nodeButtons = [];
  let active = 0;
  let playing = false;
  let visible = false;
  let elapsed = 0;
  const duration = 5900;

  steps.forEach((step, index) => {
    const angle = (index / steps.length) * Math.PI * 2 - Math.PI / 2;
    const button = document.createElement("button");
    button.className = "cycle-node";
    button.style.setProperty("--x", `${50 + 40.33 * Math.cos(angle)}%`);
    button.style.setProperty("--y", `${50 + 40.33 * Math.sin(angle)}%`);
    button.setAttribute("aria-label", `Step ${index + 1}: ${one("h3", step).textContent}`);

    const thumbnail = one(".step-art img", step).cloneNode(true);
    thumbnail.removeAttribute("class");
    thumbnail.alt = "";
    thumbnail.loading = "lazy";
    const number = document.createElement("span");
    number.textContent = index + 1;
    button.append(thumbnail, number);
    nodes.append(button);
    registerImage(thumbnail);
    nodeButtons.push(button);

    button.addEventListener("click", () => {
      setPlaying(false);
      show(index);
    });
    button.addEventListener("keydown", event => {
      let next;
      if (event.key === "ArrowLeft" || event.key === "ArrowUp") next = index - 1;
      if (event.key === "ArrowRight" || event.key === "ArrowDown") next = index + 1;
      if (event.key === "Home") next = 0;
      if (event.key === "End") next = steps.length - 1;
      if (next === undefined) return;
      event.preventDefault();
      setPlaying(false);
      show(next);
      nodeButtons[active].focus();
    });
  });

  function show(index) {
    active = modulo(index, steps.length);
    elapsed = 0;
    steps.forEach((step, i) => {
      step.classList.toggle("active", i === active);
      if (i === active) nodeButtons[i].setAttribute("aria-current", "step");
      else nodeButtons[i].removeAttribute("aria-current");
    });

    unregisterImages(scene);
    const drawing = one(".step-art", steps[active]).cloneNode(true);
    scene.replaceChildren(drawing);
    all("img", drawing).forEach(image => {
      image.loading = "eager";
      registerImage(image);
    });

    progress.style.transform = `scaleX(${(active + 1) / steps.length})`;
    count.textContent = `Step ${active + 1} of ${steps.length} · ${one("h3", steps[active]).textContent}`;
  }

  function update(time, delta) {
    if (!playing || !visible) return false;
    elapsed += delta;
    if (elapsed >= duration) show(active + 1);
    return true;
  }

  function setPlaying(value) {
    playing = value;
    playButton.classList.toggle("playing", playing);
    playButton.setAttribute("aria-pressed", String(playing));
    one("span", playButton).textContent = playing ? "Pause loop" : "Play loop";
    if (playing && visible) run(update);
    else stop(update);
  }

  one("#cycle-prev").addEventListener("click", () => {
    setPlaying(false);
    show(active - 1);
  });
  one("#cycle-next").addEventListener("click", () => {
    setPlaying(false);
    show(active + 1);
  });
  playButton.addEventListener("click", () => setPlaying(!playing));

  watchVisibility(cycle, onScreen => {
    visible = onScreen;
    cycle.classList.toggle("offscreen", !visible);
    if (visible && playing) run(update);
    else stop(update);
  });

  reduced.addEventListener("change", () => {
    if (reduced.matches) setPlaying(false);
  });
  show(0);
  setPlaying(false);
}

initCycle();

/* Each length is a proportion of the same 70 cm drawing space. */
const lengthControl = one("#worm-length");
if (lengthControl) {
  const output = one("#worm-output");
  const bar = one("#worm-bar");
  function compareLength() {
    const length = Number(lengthControl.value);
    output.value = `${length} cm`;
    bar.style.width = `${length / 70 * 100}%`;
    lengthControl.setAttribute("aria-valuetext", `${length} centimetres`);
  }
  lengthControl.addEventListener("input", compareLength);
  compareLength();
}

/* Entrance motion is additive: a missed observer never hides the drawing. */
if ("IntersectionObserver" in window) {
  const arrivals = new IntersectionObserver(entries => {
    for (const entry of entries) {
      if (!entry.isIntersecting) continue;
      arrivals.unobserve(entry.target);
      if (reduced.matches || !entry.target.animate) continue;
      entry.target.animate([
        { transform: "translateY(19px) rotate(-1deg)", opacity: .7 },
        { transform: "translateY(0) rotate(0)", opacity: 1 }
      ], { duration: 660, easing: "cubic-bezier(.2,.65,.3,1)" });
    }
  }, { threshold: .12 });
  all(".story-art, .rice-drawing, .anatomy-pair figure, .cat-portrait").forEach(element => {
    arrivals.observe(element);
  });
}