(() => {
    const root = document.getElementById("snow-root");
    if (!root) return;

    for (const id of ["homepage-snow", "homepage-snow-team", "homepage-snow-cards", "snow-toggle-btn"]) {
        const old = document.getElementById(id);
        if (old) old.remove();
    }

    const mountTarget =
        document.querySelector('[data-testid="stAppViewContainer"]') ||
        document.querySelector(".stApp") ||
        document.body;

    // CANVAS LAYER 1: BACKGROUND (DI BELAKANG KOTAK KONTEN)
    const bgCanvas = document.createElement("canvas");
    bgCanvas.id = "homepage-snow";
    Object.assign(bgCanvas.style, {
        position: "fixed",
        inset: "0",
        width: "100vw",
        height: "100vh",
        pointerEvents: "none",
        zIndex: "1"
    });
    mountTarget.appendChild(bgCanvas);

    // CANVAS LAYER 2: MEET THE TEAM
    const teamCanvas = document.createElement("canvas");
    teamCanvas.id = "homepage-snow-team";
    Object.assign(teamCanvas.style, {
        position: "fixed",
        inset: "0",
        width: "100vw",
        height: "100vh",
        pointerEvents: "none",
        zIndex: "3"
    });
    mountTarget.appendChild(teamCanvas);

    // CANVAS LAYER 3: FOREGROUND — 3 KARTU NAVIGASI (SNOWFLAKE)
    const cardsCanvas = document.createElement("canvas");
    cardsCanvas.id = "homepage-snow-cards";
    Object.assign(cardsCanvas.style, {
        position: "fixed",
        inset: "0",
        width: "100vw",
        height: "100vh",
        pointerEvents: "none",
        zIndex: "4"
    });
    mountTarget.appendChild(cardsCanvas);

    const bgCtx = bgCanvas.getContext("2d");
    const teamCtx = teamCanvas.getContext("2d");
    const cardsCtx = cardsCanvas.getContext("2d");

    // =====================================================
    // PARAMETER LAYER 1 (BACKGROUND) — MUDAH DIATUR
    // =====================================================
    const BG_CONFIG = {
        particleCount: 1000,      // jumlah partikel salju background
        minSize: 0.7,             // ukuran minimum partikel (px) — lebih kecil & tipis
        maxSize: 2.1,             // ukuran maksimum partikel (px)
        minSpeed: 0.5,            // kecepatan jatuh minimum
        maxSpeed: 2.0,            // kecepatan jatuh maksimum
        minOpacity: 0.25,         // transparansi minimum
        maxOpacity: 0.58,         // transparansi maksimum
        driftRange: 0.6,          // rentang goyangan horizontal
        groundStep: 2,            // lebar tiap segmen tumpukan (px)
        accumulateAmount: 0.08,   // ketebalan yang ditambahkan per butir mendarat
        spreadRadius: 16,         // radius sebaran lokal saat partikel mendarat (px)
        maxSlope: 0.35,           // batas kemiringan agar permukaan landai & alami
        maxGroundHeight: 140,     // batas tinggi maksimum tumpukan background (px)
        startDelayMs: 2000        // jeda awal sebelum salju mulai (ms)
    };

    // =====================================================
    // PARAMETER LAYER 2 (MEET THE TEAM) — MUDAH DIATUR
    // =====================================================
    const TEAM_CONFIG = {
        particleCount: 450,       // intensitas partikel (~1:2 terhadap background)
        minSize: 1.1,             // ukuran minimum partikel (px) — lebih kecil, tetap > background
        maxSize: 2.8,             // ukuran maksimum partikel (px)
        minSpeed: 0.75,           // kecepatan jatuh minimum
        maxSpeed: 2.35,           // kecepatan jatuh maksimum
        minOpacity: 0.35,         // transparansi minimum
        maxOpacity: 0.78,         // transparansi maksimum
        driftRange: 0.75,         // rentang goyangan horizontal
        groundStep: 2,            // lebar tiap segmen tumpukan kotak (px)
        accumulateAmount: 0.24,   // kecepatan akumulasi di atas kotak tim
        spreadRadius: 22,         // radius sebaran agar membentuk gundukan/piramida kecil
        maxSlope: 0.65,           // kemiringan maksimum gundukan di atas kotak
        maxPileHeight: 34,        // tinggi maksimum gundukan sebelum melorot
        edgeSpillThreshold: 2.2,  // batas ketebalan di tepi kotak sebelum melorot keluar
        avalancheGravity: 0.09,   // percepatan jatuh salju yang melorot
        hoverDropThreshold: 11.0, // rata-rata ketebalan (px) sebelum hover menjatuhkan salju
        hoverDropFraction: 0.5,   // porsi salju yang jatuh saat di-hover (0.5 = setengah)
        hoverDropCooldownMs: 500  // jeda minimal antar pemicu (ms)
    };

    // =====================================================
    // PARAMETER LAYER 3 (TIGA KARTU NAVIGASI) — MUDAH DIATUR
    // =====================================================
    const CARD_CONFIG = {
        particleCount: 220,       // intensitas partikel snowflake (lebih ringan agar tidak ramai)
        minSize: 3.2,             // radius minimum kristal snowflake (px)
        maxSize: 5.8,             // radius maksimum kristal snowflake (px)
        minSpeed: 0.65,           // kecepatan jatuh minimum
        maxSpeed: 1.85,           // kecepatan jatuh maksimum
        minOpacity: 0.55,         // transparansi minimum
        maxOpacity: 0.92,         // transparansi maksimum
        driftRange: 0.85,         // rentang goyangan horizontal
        rotationSpeedRange: 0.025,// kecepatan putar lembut kristal snowflake
        groundStep: 2,            // lebar tiap segmen tumpukan kartu (px)
        accumulateAmount: 0.16,   // kecepatan akumulasi di atas tiap kartu
        spreadRadius: 18,         // radius sebaran membentuk gundukan/piramida kecil
        maxSlope: 0.62,           // kemiringan maksimum gundukan di atas kartu
        maxPileHeight: 26,        // tinggi maksimum gundukan sebelum melorot
        edgeSpillThreshold: 2.0,  // batas ketebalan di tepi kartu sebelum melorot keluar
        avalancheGravity: 0.09,   // percepatan jatuh salju yang melorot
        hoverDropThreshold: 8.5,  // rata-rata ketebalan (px) sebelum hover menjatuhkan salju
        hoverDropFraction: 0.5,   // porsi salju yang jatuh saat di-hover (0.5 = setengah)
        hoverDropCooldownMs: 500  // jeda minimal antar pemicu (ms)
    };

    const bgParticles = [];
    const teamParticles = [];
    const cardParticles = [];
    const slideParticles = [];

    let bgGround = [];
    let teamGround = [];
    let lastTeamWidth = 0;

    // State terpisah untuk masing-masing dari 3 kartu navigasi
    const cardStates = [];

    const prefersReducedMotion =
        window.matchMedia &&
        window.matchMedia("(prefers-reduced-motion: reduce)").matches;

    let snowEnabled = true;
    let initialized = false;
    let width = 0;
    let height = 0;
    let animationId = null;
    let started = false;
    let removed = false;

    const toggleBtn = document.createElement("button");
    toggleBtn.id = "snow-toggle-btn";
    toggleBtn.type = "button";
    toggleBtn.setAttribute("aria-label", "Toggle efek salju");
    document.body.appendChild(toggleBtn);

    function syncToggleUI() {
        toggleBtn.textContent = snowEnabled ? "❄️ Salju: ON" : "❄️ Salju: OFF";
        const displayVal = snowEnabled ? "block" : "none";
        bgCanvas.style.display = displayVal;
        teamCanvas.style.display = displayVal;
        cardsCanvas.style.display = displayVal;
    }

    toggleBtn.addEventListener("click", () => {
        if (removed) return;
        snowEnabled = !snowEnabled;
        syncToggleUI();

        if (snowEnabled) {
            if (!initialized) {
                initializeSnow();
            }
            started = true;
            lastStepTime = performance.now();
            if (document.hidden) {
                startBackgroundLoop();
            } else if (animationId === null) {
                animate();
            }
        } else {
            stopBackgroundLoop();
            if (animationId !== null) {
                cancelAnimationFrame(animationId);
                animationId = null;
            }
            bgCtx.clearRect(0, 0, width, height);
            teamCtx.clearRect(0, 0, width, height);
            cardsCtx.clearRect(0, 0, width, height);
        }
    });

    syncToggleUI();

    // STATE INTERAKSI HOVER KOTAK TIM
    let attachedTimEl = null;
    let lastTeamHoverTrigger = 0;

    // DETEKSI SCROLL CONTAINER & TINGGI DOKUMEN STREAMLIT
    function getScrollContainer() {
        const candidates = [
            document.querySelector('[data-testid="stMain"]'),
            document.querySelector('[data-testid="stAppViewContainer"]'),
            document.querySelector('.stApp'),
            document.scrollingElement || document.documentElement
        ];

        for (const el of candidates) {
            if (!el) continue;
            const style = window.getComputedStyle(el);
            const overflowY = style.overflowY;
            if ((overflowY === "auto" || overflowY === "scroll") && el.scrollHeight > el.clientHeight) {
                return el;
            }
        }

        return document.scrollingElement || document.documentElement;
    }

    function getDocumentMetrics() {
        const container = getScrollContainer();
        const isRoot =
            !container ||
            container === document.documentElement ||
            container === document.body ||
            container === document.scrollingElement;

        const scrollY = isRoot
            ? (window.scrollY || document.documentElement.scrollTop || 0)
            : container.scrollTop;

        const docHeight = Math.max(
            window.innerHeight,
            container ? container.scrollHeight : 0,
            document.documentElement.scrollHeight
        );

        return { scrollY, docHeight };
    }

    // HITUNG PENURUNAN GARIS ATAS KOTAK AKIBAT BORDER-RADIUS (SUDUT LENGKUNG)
    function getCornerDrop(localX, totalWidth, radius) {
        const r = Math.min(radius, totalWidth / 2);
        if (r <= 0) return 0;

        if (localX < r) {
            const dx = r - localX;
            return r - Math.sqrt(Math.max(0, r * r - dx * dx));
        }
        if (localX > totalWidth - r) {
            const dx = localX - (totalWidth - r);
            return r - Math.sqrt(Math.max(0, r * r - dx * dx));
        }
        return 0;
    }

    // DETEKSI KOTAK DALAM KOORDINAT DOKUMEN
    function getElementDocRect(el, scrollY) {
        if (!el) return null;
        const rect = el.getBoundingClientRect();
        if (rect.width <= 0 || rect.height <= 0) return null;

        const radius = parseFloat(window.getComputedStyle(el).borderTopLeftRadius) || 0;
        return {
            el,
            left: rect.left,
            right: rect.right,
            width: rect.width,
            topDocY: rect.top + scrollY,
            bottomDocY: rect.bottom + scrollY,
            radius
        };
    }

    function getTeamBoxRect(scrollY) {
        return getElementDocRect(document.querySelector(".st-key-tim"), scrollY);
    }

    function getCardBoxRects(scrollY) {
        const els = document.querySelectorAll('[class*="st-key-kartu"]');
        const rects = [];
        els.forEach((el) => {
            const box = getElementDocRect(el, scrollY);
            if (box) rects.push(box);
        });
        return rects;
    }

    // JATUHKAN SETENGAH TUMPUKAN SALJU DI DEPAN KOTAK/KARTU SAAT DI-HOVER
    function dropPartialSnowFromBox(box, groundArr, config, layer) {
        if (!box || groundArr.length === 0) return;

        let totalHeight = 0;
        for (let i = 0; i < groundArr.length; i++) {
            totalHeight += groundArr[i];
        }
        const avgHeight = totalHeight / groundArr.length;

        if (avgHeight < config.hoverDropThreshold) return;

        const dropRatio = config.hoverDropFraction;
        const stride = Math.max(2, Math.floor(groundArr.length / 95));

        for (let i = 0; i < groundArr.length; i += stride) {
            let chunkHeight = 0;
            let count = 0;
            for (let k = i; k < Math.min(groundArr.length, i + stride); k++) {
                chunkHeight += groundArr[k];
                count++;
            }
            const localAvg = (chunkHeight / Math.max(1, count)) * dropRatio;
            if (localAvg < 0.5) continue;

            const localX = i * config.groundStep;
            const dropY = getCornerDrop(localX, box.width, box.radius);
            const spawnX = box.left + localX + (Math.random() - 0.5) * 6;
            const spawnY = box.topDocY + dropY + 2 + Math.random() * 8;

            const drops = Math.min(3, Math.max(1, Math.round(localAvg / 5)));
            for (let d = 0; d < drops; d++) {
                if (slideParticles.length >= 520) break;
                slideParticles.push({
                    x: spawnX + (Math.random() - 0.5) * 10,
                    y: spawnY + d * 3,
                    vx: (Math.random() - 0.5) * 2.2,
                    vy: 1.0 + Math.random() * 1.6,
                    size: Math.min(4.8, Math.max(2.0, localAvg * 0.24 + Math.random() * 1.2)),
                    volume: Math.max(1.4, localAvg / drops),
                    opacity: 0.85 + Math.random() * 0.13,
                    layer
                });
            }
        }

        // Sisakan setengah tumpukan di atas kotak/kartu
        for (let i = 0; i < groundArr.length; i++) {
            groundArr[i] *= (1 - dropRatio);
        }
    }

    // INTERAKSI HOVER KOTAK MEET THE TEAM
    function triggerTeamHoverDrop() {
        const now = performance.now();
        if (now - lastTeamHoverTrigger < TEAM_CONFIG.hoverDropCooldownMs) return;
        lastTeamHoverTrigger = now;

        const { scrollY } = getDocumentMetrics();
        const teamBox = getTeamBoxRect(scrollY);
        if (teamBox) {
            dropPartialSnowFromBox(teamBox, teamGround, TEAM_CONFIG, "team");
        }
    }

    function bindInteractions(cardBoxes) {
        const timEl = document.querySelector(".st-key-tim");
        if (timEl && timEl !== attachedTimEl) {
            if (attachedTimEl) {
                attachedTimEl.removeEventListener("mouseenter", triggerTeamHoverDrop);
            }
            attachedTimEl = timEl;
            attachedTimEl.addEventListener("mouseenter", triggerTeamHoverDrop);
        }

        cardBoxes.forEach((box, idx) => {
            if (!cardStates[idx]) {
                const len = Math.ceil(box.width / CARD_CONFIG.groundStep) + 1;
                cardStates[idx] = {
                    ground: new Array(len).fill(0),
                    lastWidth: box.width,
                    el: null,
                    lastHoverTrigger: 0,
                    handler: null
                };
            }

            const state = cardStates[idx];
            if (box.el !== state.el) {
                if (state.el && state.handler) {
                    state.el.removeEventListener("mouseenter", state.handler);
                }
                state.el = box.el;
                state.handler = () => {
                    const now = performance.now();
                    if (now - state.lastHoverTrigger < CARD_CONFIG.hoverDropCooldownMs) return;
                    state.lastHoverTrigger = now;

                    const { scrollY } = getDocumentMetrics();
                    const freshBox = getElementDocRect(state.el, scrollY);
                    if (freshBox) {
                        dropPartialSnowFromBox(freshBox, state.ground, CARD_CONFIG, "card");
                    }
                };
                state.el.addEventListener("mouseenter", state.handler);
            }
        });
    }

    // RESAMPLE ARRAY TUMPUKAN SAAT LEBAR BERUBAH (TIDAK RESET)
    function resampleArray(oldArr, newLength) {
        if (oldArr.length === 0) {
            return new Array(newLength).fill(0);
        }
        if (oldArr.length === newLength) {
            return oldArr;
        }
        const oldLength = oldArr.length;
        const resampled = new Array(newLength);
        for (let i = 0; i < newLength; i++) {
            const srcPos = (i / Math.max(1, newLength - 1)) * (oldLength - 1);
            const low = Math.floor(srcPos);
            const high = Math.min(oldLength - 1, low + 1);
            const t = srcPos - low;
            resampled[i] = oldArr[low] * (1 - t) + oldArr[high] * t;
        }
        return resampled;
    }

    // UKURAN CANVAS
    function resizeCanvas() {
        const ratio = Math.min(window.devicePixelRatio || 1, 1.5);

        width = window.innerWidth;
        height = window.innerHeight;

        for (const [c, context] of [
            [bgCanvas, bgCtx],
            [teamCanvas, teamCtx],
            [cardsCanvas, cardsCtx]
        ]) {
            c.width = width * ratio;
            c.height = height * ratio;
            context.setTransform(ratio, 0, 0, ratio, 0, 0);
        }

        const newBgLen = Math.ceil(width / BG_CONFIG.groundStep) + 1;
        bgGround = resampleArray(bgGround, newBgLen);

        const { scrollY } = getDocumentMetrics();
        const teamBox = getTeamBoxRect(scrollY);
        if (teamBox) {
            const newTeamLen = Math.ceil(teamBox.width / TEAM_CONFIG.groundStep) + 1;
            teamGround = resampleArray(teamGround, newTeamLen);
            lastTeamWidth = teamBox.width;
        }

        const cardBoxes = getCardBoxRects(scrollY);
        cardBoxes.forEach((box, idx) => {
            if (cardStates[idx]) {
                const newCardLen = Math.ceil(box.width / CARD_CONFIG.groundStep) + 1;
                cardStates[idx].ground = resampleArray(cardStates[idx].ground, newCardLen);
                cardStates[idx].lastWidth = box.width;
            }
        });
    }

    // MEMBUAT BUTIR SALJU (MULAI DARI ATAS LAYAR)
    function createParticle(config, initialSpread = false, isSnowflake = false) {
        const size = config.minSize + Math.random() * (config.maxSize - config.minSize);
        const y = initialSpread
            ? -Math.random() * height - size
            : -Math.random() * 80 - size;

        const p = {
            x: Math.random() * width,
            y,
            size,
            speed: config.minSpeed + Math.random() * (config.maxSpeed - config.minSpeed),
            drift: (Math.random() - 0.5) * config.driftRange,
            opacity: config.minOpacity + Math.random() * (config.maxOpacity - config.minOpacity)
        };

        if (isSnowflake) {
            p.angle = Math.random() * Math.PI * 2;
            p.rotationSpeed = (Math.random() - 0.5) * 2 * (config.rotationSpeedRange || 0.02);
        }

        return p;
    }

    // GAMBAR BENTUK KRISTAL SNOWFLAKE KECIL BERCABANG (LAYER 3)
    function drawSnowflakeCrystal(ctx, x, y, r, angle, opacity) {
        ctx.save();
        ctx.translate(x, y);
        ctx.rotate(angle);
        ctx.strokeStyle = `rgba(255, 255, 255, ${opacity})`;
        ctx.lineWidth = Math.max(0.85, r * 0.19);
        ctx.lineCap = "round";

        const branchStart = r * 0.56;
        const branchLen = r * 0.32;
        const branchAngle = Math.PI / 4.2;

        ctx.beginPath();
        for (let k = 0; k < 6; k++) {
            const a = (k * Math.PI) / 3;
            const cosA = Math.cos(a);
            const sinA = Math.sin(a);

            // Lengan utama
            ctx.moveTo(0, 0);
            ctx.lineTo(cosA * r, sinA * r);

            // Cabang kecil kiri & kanan di ujung lengan
            const bx = cosA * branchStart;
            const by = sinA * branchStart;

            ctx.moveTo(bx, by);
            ctx.lineTo(
                bx + Math.cos(a - branchAngle) * branchLen,
                by + Math.sin(a - branchAngle) * branchLen
            );

            ctx.moveTo(bx, by);
            ctx.lineTo(
                bx + Math.cos(a + branchAngle) * branchLen,
                by + Math.sin(a + branchAngle) * branchLen
            );
        }
        ctx.stroke();
        ctx.restore();
    }

    // MENAMBAHKAN SALJU SECARA LOKAL KE BACKGROUND
    function addSnowToBgGround(x, amountScale) {
        const len = bgGround.length;
        if (len === 0) return;

        const centerIdx = Math.floor(x / BG_CONFIG.groundStep);
        const radiusBins = Math.max(1, Math.round(BG_CONFIG.spreadRadius / BG_CONFIG.groundStep));
        const totalIncrease = amountScale * BG_CONFIG.accumulateAmount;

        let weightSum = 0;
        const weights = [];

        for (let offset = -radiusBins; offset <= radiusBins; offset++) {
            const norm = offset / (radiusBins + 1);
            const w = Math.pow(Math.cos(norm * (Math.PI / 2)), 2);
            weights.push({ offset, w });
            weightSum += w;
        }

        for (const { offset, w } of weights) {
            const idx = centerIdx + offset;
            if (idx >= 0 && idx < len) {
                const delta = (w / weightSum) * totalIncrease * (radiusBins * 0.8);
                bgGround[idx] = Math.min(BG_CONFIG.maxGroundHeight, bgGround[idx] + delta);
            }
        }
    }

    // MENAMBAHKAN SALJU SECARA LOKAL KE ATAS KOTAK/KARTU
    function addSnowToBoxGround(groundArr, localX, size, config) {
        const len = groundArr.length;
        if (len === 0) return;

        const centerIdx = Math.floor(localX / config.groundStep);
        const radiusBins = Math.max(1, Math.round(config.spreadRadius / config.groundStep));
        const totalIncrease = size * config.accumulateAmount;

        let weightSum = 0;
        const weights = [];

        for (let offset = -radiusBins; offset <= radiusBins; offset++) {
            const norm = offset / (radiusBins + 1);
            const w = Math.pow(Math.cos(norm * (Math.PI / 2)), 2);
            weights.push({ offset, w });
            weightSum += w;
        }

        for (const { offset, w } of weights) {
            const idx = centerIdx + offset;
            if (idx >= 0 && idx < len) {
                const delta = (w / weightSum) * totalIncrease * (radiusBins * 0.75);
                groundArr[idx] += delta;
            }
        }
    }

    // SPAWN PARTIKEL SALJU YANG MELOROT DARI SISI KOTAK/KARTU
    function spawnSlideParticle(x, y, dir, volume, layer) {
        if (slideParticles.length > 520) return;
        const size = Math.min(4.5, Math.max(1.8, volume * 0.95));
        slideParticles.push({
            x,
            y,
            vx: dir * (0.45 + Math.random() * 0.95),
            vy: 0.9 + Math.random() * 0.9,
            size,
            volume: Math.max(1.2, volume),
            opacity: 0.82 + Math.random() * 0.16,
            layer
        });
    }

    // PENGHALUSAN BACKGROUND (LANDAI & ALAMI)
    function relaxBgGround() {
        const len = bgGround.length;
        if (len < 2) return;

        for (let i = 0; i < len - 1; i++) {
            const diff = bgGround[i] - bgGround[i + 1];
            if (Math.abs(diff) > BG_CONFIG.maxSlope) {
                const excess = (Math.abs(diff) - BG_CONFIG.maxSlope) * 0.25;
                if (diff > 0) {
                    bgGround[i] -= excess;
                    bgGround[i + 1] += excess;
                } else {
                    bgGround[i] += excess;
                    bgGround[i + 1] -= excess;
                }
            }
        }

        const blended = new Array(len);
        blended[0] = bgGround[0];
        blended[len - 1] = bgGround[len - 1];
        for (let i = 1; i < len - 1; i++) {
            blended[i] =
                bgGround[i - 1] * 0.015 +
                bgGround[i] * 0.97 +
                bgGround[i + 1] * 0.015;
        }
        bgGround = blended;
    }

    // PENGHALUSAN & MEKANISME LONGSOR UNTUK KOTAK TIM MAUPUN KARTU NAVIGASI
    function relaxBoxGround(groundArr, box, config, layer) {
        const len = groundArr.length;
        if (len < 3 || !box) return groundArr;

        for (let i = 1; i < len - 1; i++) {
            if (groundArr[i] > config.maxPileHeight) {
                const overflow = (groundArr[i] - config.maxPileHeight) * 0.35;
                groundArr[i] -= overflow;
                groundArr[i - 1] += overflow * 0.5;
                groundArr[i + 1] += overflow * 0.5;
            }
        }

        for (let i = 0; i < len - 1; i++) {
            const drop1 = getCornerDrop(i * config.groundStep, box.width, box.radius);
            const drop2 = getCornerDrop((i + 1) * config.groundStep, box.width, box.radius);
            const surf1 = groundArr[i] - drop1;
            const surf2 = groundArr[i + 1] - drop2;
            const diff = surf1 - surf2;

            if (Math.abs(diff) > config.maxSlope) {
                const transfer = (Math.abs(diff) - config.maxSlope) * 0.28;
                if (diff > 0 && groundArr[i] > 0) {
                    const actual = Math.min(groundArr[i], transfer);
                    groundArr[i] -= actual;
                    groundArr[i + 1] += actual;
                } else if (diff < 0 && groundArr[i + 1] > 0) {
                    const actual = Math.min(groundArr[i + 1], transfer);
                    groundArr[i + 1] -= actual;
                    groundArr[i] += actual;
                }
            }
        }

        const cornerBins = Math.max(4, Math.min(Math.floor(len / 5), Math.round(box.radius / config.groundStep)));
        let leftSpill = 0;
        let rightSpill = 0;

        for (let i = 0; i <= cornerBins; i++) {
            const taperLimit = (i / Math.max(1, cornerBins)) * config.edgeSpillThreshold + 0.25;
            if (groundArr[i] > taperLimit) {
                const spill = (groundArr[i] - taperLimit) * 0.34;
                groundArr[i] -= spill;
                leftSpill += spill;
            }

            const rIdx = len - 1 - i;
            if (groundArr[rIdx] > taperLimit) {
                const spill = (groundArr[rIdx] - taperLimit) * 0.34;
                groundArr[rIdx] -= spill;
                rightSpill += spill;
            }
        }

        if (leftSpill > 0.3) {
            spawnSlideParticle(
                box.left - 1,
                box.topDocY + box.radius * 0.75,
                -1,
                Math.min(4.5, leftSpill * 2.4),
                layer
            );
        }
        if (rightSpill > 0.3) {
            spawnSlideParticle(
                box.right + 1,
                box.topDocY + box.radius * 0.75,
                1,
                Math.min(4.5, rightSpill * 2.4),
                layer
            );
        }

        const blended = new Array(len);
        blended[0] = Math.max(0, groundArr[0] * 0.8);
        blended[len - 1] = Math.max(0, groundArr[len - 1] * 0.8);
        for (let i = 1; i < len - 1; i++) {
            blended[i] =
                groundArr[i - 1] * 0.02 +
                groundArr[i] * 0.96 +
                groundArr[i + 1] * 0.02;
        }
        return blended;
    }

    // INISIALISASI
    function initializeSnow() {
        initialized = true;
        resizeCanvas();
        const { scrollY } = getDocumentMetrics();
        bindInteractions(getCardBoxRects(scrollY));

        bgParticles.length = 0;
        for (let i = 0; i < BG_CONFIG.particleCount; i++) {
            bgParticles.push(createParticle(BG_CONFIG, true, false));
        }

        teamParticles.length = 0;
        for (let i = 0; i < TEAM_CONFIG.particleCount; i++) {
            teamParticles.push(createParticle(TEAM_CONFIG, true, false));
        }

        cardParticles.length = 0;
        for (let i = 0; i < CARD_CONFIG.particleCount; i++) {
            cardParticles.push(createParticle(CARD_CONFIG, true, true));
        }
    }

    // GAMBAR TUMPUKAN BACKGROUND DI DASAR DOKUMEN
    function drawBgGround(scrollY, docHeight) {
        const len = bgGround.length;
        if (len < 2) return;

        const baseViewY = docHeight - scrollY;
        let maxSnow = 0;
        for (let i = 0; i < len; i++) {
            if (bgGround[i] > maxSnow) maxSnow = bgGround[i];
        }

        if (baseViewY - maxSnow > height + 10) return;

        bgCtx.beginPath();
        bgCtx.moveTo(0, baseViewY + 4);
        bgCtx.lineTo(0, baseViewY - bgGround[0]);

        for (let i = 0; i < len - 1; i++) {
            const x1 = i * BG_CONFIG.groundStep;
            const x2 = (i + 1) * BG_CONFIG.groundStep;
            const y1 = baseViewY - bgGround[i];
            const y2 = baseViewY - bgGround[i + 1];

            bgCtx.quadraticCurveTo(
                x1 + BG_CONFIG.groundStep / 2,
                y1,
                x2,
                (y1 + y2) / 2
            );
        }

        bgCtx.lineTo(width, baseViewY - bgGround[len - 1]);
        bgCtx.lineTo(width, baseViewY + 4);
        bgCtx.closePath();

        bgCtx.fillStyle = "rgba(255, 255, 255, 0.95)";
        bgCtx.fill();
    }

    // GAMBAR TUMPUKAN SALJU MENGIKUTI LENGKUNGAN ATAS KOTAK/KARTU
    function drawBoxGround(ctx, groundArr, box, scrollY, step) {
        if (!box) return;
        const len = groundArr.length;
        if (len < 2) return;

        const baseViewY = box.topDocY - scrollY;
        let maxSnow = 0;
        for (let i = 0; i < len; i++) {
            if (groundArr[i] > maxSnow) maxSnow = groundArr[i];
        }

        if (maxSnow < 0.2) return;
        if (baseViewY + box.radius < -maxSnow - 20 || baseViewY > height + 20) return;

        const getPoint = (idx) => {
            const localX = Math.min(box.width, idx * step);
            const drop = getCornerDrop(localX, box.width, box.radius);
            const x = box.left + localX;
            const bottomY = baseViewY + drop + 1.5;
            const topY = baseViewY + drop - groundArr[idx];
            return { x, bottomY, topY };
        };

        const first = getPoint(0);
        ctx.beginPath();
        ctx.moveTo(first.x, first.bottomY);
        ctx.lineTo(first.x, first.topY);

        for (let i = 0; i < len - 1; i++) {
            const p1 = getPoint(i);
            const p2 = getPoint(i + 1);
            ctx.quadraticCurveTo(
                (p1.x + p2.x) / 2,
                p1.topY,
                p2.x,
                (p1.topY + p2.topY) / 2
            );
        }

        const last = getPoint(len - 1);
        ctx.lineTo(last.x, last.topY);
        ctx.lineTo(last.x, last.bottomY);

        for (let i = len - 2; i >= 0; i--) {
            const p = getPoint(i);
            ctx.lineTo(p.x, p.bottomY);
        }

        ctx.closePath();
        ctx.fillStyle = "rgba(255, 255, 255, 0.96)";
        ctx.fill();
    }

    // ANIMASI UTAMA
    let bgInterval = null;
    let lastStepTime = performance.now();

    function stopBackgroundLoop() {
        if (bgInterval !== null) {
            clearInterval(bgInterval);
            bgInterval = null;
        }
    }

    function catchUpBackgroundSteps(maxFrames) {
        const now = performance.now();
        const elapsedMs = now - lastStepTime;
        const frames = Math.min(maxFrames, Math.floor(elapsedMs / (1000 / 60)));
        if (frames > 0) {
            for (let f = 0; f < frames; f++) {
                stepPhysics(false);
            }
            lastStepTime = now;
        }
    }

    function startBackgroundLoop() {
        if (bgInterval !== null || removed || !started || !snowEnabled) return;
        lastStepTime = performance.now();
        bgInterval = setInterval(() => {
            if (removed || !snowEnabled || !document.hidden) {
                stopBackgroundLoop();
                return;
            }
            catchUpBackgroundSteps(90);
        }, 1000);
    }

    function stepPhysics(doDraw) {
        if (doDraw) {
            bgCtx.clearRect(0, 0, width, height);
            teamCtx.clearRect(0, 0, width, height);
            cardsCtx.clearRect(0, 0, width, height);
        }

        const { scrollY, docHeight } = getDocumentMetrics();
        const teamBox = getTeamBoxRect(scrollY);
        const cardBoxes = getCardBoxRects(scrollY);

        bindInteractions(cardBoxes);

        if (teamBox && Math.abs(teamBox.width - lastTeamWidth) > 2) {
            const newTeamLen = Math.ceil(teamBox.width / TEAM_CONFIG.groundStep) + 1;
            teamGround = resampleArray(teamGround, newTeamLen);
            lastTeamWidth = teamBox.width;
        }

        cardBoxes.forEach((box, idx) => {
            const state = cardStates[idx];
            if (state && Math.abs(box.width - state.lastWidth) > 2) {
                const newLen = Math.ceil(box.width / CARD_CONFIG.groundStep) + 1;
                state.ground = resampleArray(state.ground, newLen);
                state.lastWidth = box.width;
            }
        });

        // 1. LAYER 1 — BACKGROUND
        for (let index = 0; index < bgParticles.length; index++) {
            const snow = bgParticles[index];
            snow.y += snow.speed;
            snow.x += snow.drift;

            if (snow.x < -10) snow.x = width + 10;
            if (snow.x > width + 10) snow.x = -10;

            const i = Math.floor(snow.x / BG_CONFIG.groundStep);
            let landed = false;

            if (i >= 0 && i < bgGround.length) {
                const surfaceDocY = docHeight - bgGround[i];
                if (snow.y + snow.size >= surfaceDocY) {
                    addSnowToBgGround(snow.x, snow.size);
                    bgParticles[index] = createParticle(BG_CONFIG, false, false);
                    landed = true;
                }
            }

            if (doDraw && !landed) {
                const viewY = snow.y - scrollY;
                if (viewY + snow.size >= -10 && viewY - snow.size <= height + 10) {
                    bgCtx.beginPath();
                    bgCtx.arc(snow.x, viewY, snow.size, 0, Math.PI * 2);
                    bgCtx.fillStyle = `rgba(255,255,255,${snow.opacity})`;
                    bgCtx.fill();
                }
            }
        }

        // 2. LAYER 2 — MEET THE TEAM
        for (let index = 0; index < teamParticles.length; index++) {
            const snow = teamParticles[index];
            snow.y += snow.speed;
            snow.x += snow.drift;

            if (snow.x < -10) snow.x = width + 10;
            if (snow.x > width + 10) snow.x = -10;

            let landed = false;

            if (teamBox && snow.x >= teamBox.left && snow.x <= teamBox.right) {
                const localX = snow.x - teamBox.left;
                const tIdx = Math.floor(localX / TEAM_CONFIG.groundStep);
                if (tIdx >= 0 && tIdx < teamGround.length) {
                    const drop = getCornerDrop(localX, teamBox.width, teamBox.radius);
                    const boxSurfaceDocY = teamBox.topDocY + drop - teamGround[tIdx];
                    if (
                        snow.y + snow.size >= boxSurfaceDocY &&
                        snow.y - snow.speed <= boxSurfaceDocY + 12
                    ) {
                        addSnowToBoxGround(teamGround, localX, snow.size, TEAM_CONFIG);
                        teamParticles[index] = createParticle(TEAM_CONFIG, false, false);
                        landed = true;
                    }
                }
            }

            if (!landed) {
                const bgIdx = Math.floor(snow.x / BG_CONFIG.groundStep);
                if (bgIdx >= 0 && bgIdx < bgGround.length) {
                    const bgSurfaceDocY = docHeight - bgGround[bgIdx];
                    if (snow.y + snow.size >= bgSurfaceDocY) {
                        addSnowToBgGround(snow.x, snow.size);
                        teamParticles[index] = createParticle(TEAM_CONFIG, false, false);
                        landed = true;
                    }
                }
            }

            if (doDraw && !landed) {
                const viewY = snow.y - scrollY;
                if (viewY + snow.size >= -10 && viewY - snow.size <= height + 10) {
                    teamCtx.beginPath();
                    teamCtx.arc(snow.x, viewY, snow.size, 0, Math.PI * 2);
                    teamCtx.fillStyle = `rgba(255,255,255,${snow.opacity})`;
                    teamCtx.fill();
                }
            }
        }

        // 3. LAYER 3 — TIGA KARTU NAVIGASI (PARTIKEL SNOWFLAKE KECIL)
        for (let index = 0; index < cardParticles.length; index++) {
            const snow = cardParticles[index];
            snow.y += snow.speed;
            snow.x += snow.drift;
            snow.angle += snow.rotationSpeed;

            if (snow.x < -12) snow.x = width + 12;
            if (snow.x > width + 12) snow.x = -12;

            let landed = false;

            for (let cIdx = 0; cIdx < cardBoxes.length; cIdx++) {
                const box = cardBoxes[cIdx];
                const state = cardStates[cIdx];
                if (!state || snow.x < box.left || snow.x > box.right) continue;

                const localX = snow.x - box.left;
                const binIdx = Math.floor(localX / CARD_CONFIG.groundStep);
                if (binIdx >= 0 && binIdx < state.ground.length) {
                    const drop = getCornerDrop(localX, box.width, box.radius);
                    const surfaceDocY = box.topDocY + drop - state.ground[binIdx];
                    if (
                        snow.y + snow.size * 0.6 >= surfaceDocY &&
                        snow.y - snow.speed <= surfaceDocY + 12
                    ) {
                        addSnowToBoxGround(state.ground, localX, snow.size * 0.65, CARD_CONFIG);
                        cardParticles[index] = createParticle(CARD_CONFIG, false, true);
                        landed = true;
                        break;
                    }
                }
            }

            if (!landed) {
                const bgIdx = Math.floor(snow.x / BG_CONFIG.groundStep);
                if (bgIdx >= 0 && bgIdx < bgGround.length) {
                    const bgSurfaceDocY = docHeight - bgGround[bgIdx];
                    if (snow.y + snow.size * 0.6 >= bgSurfaceDocY) {
                        addSnowToBgGround(snow.x, snow.size * 0.65);
                        cardParticles[index] = createParticle(CARD_CONFIG, false, true);
                        landed = true;
                    }
                }
            }

            if (doDraw && !landed) {
                const viewY = snow.y - scrollY;
                if (viewY + snow.size >= -12 && viewY - snow.size <= height + 12) {
                    drawSnowflakeCrystal(
                        cardsCtx,
                        snow.x,
                        viewY,
                        snow.size,
                        snow.angle,
                        snow.opacity
                    );
                }
            }
        }

        // 4. SALJU MELOROT / JATUH DI DEPAN KOTAK & KARTU -> MASUK KE BACKGROUND
        for (let i = slideParticles.length - 1; i >= 0; i--) {
            const p = slideParticles[i];
            p.x += p.vx;
            p.y += p.vy;
            p.vy += (p.layer === "card" ? CARD_CONFIG.avalancheGravity : TEAM_CONFIG.avalancheGravity);
            p.vx *= 0.985;

            const bgIdx = Math.floor(p.x / BG_CONFIG.groundStep);
            const bgSurfaceDocY =
                bgIdx >= 0 && bgIdx < bgGround.length
                    ? docHeight - bgGround[bgIdx]
                    : docHeight;

            if (p.y + p.size >= bgSurfaceDocY) {
                if (bgIdx >= 0 && bgIdx < bgGround.length) {
                    addSnowToBgGround(p.x, p.volume);
                }
                slideParticles.splice(i, 1);
                continue;
            }

            if (doDraw) {
            const viewY = p.y - scrollY;
            if (viewY + p.size >= -12 && viewY - p.size <= height + 12) {
                const targetCtx = p.layer === "card" ? cardsCtx : teamCtx;
                targetCtx.beginPath();
                targetCtx.arc(p.x, viewY, p.size, 0, Math.PI * 2);
                targetCtx.fillStyle = `rgba(255,255,255,${p.opacity})`;
                targetCtx.fill();
            }
            }
        }

        // 5. RELAKSASI & GAMBAR TUMPUKAN
        relaxBgGround();
        teamGround = relaxBoxGround(teamGround, teamBox, TEAM_CONFIG, "team");
        cardBoxes.forEach((box, idx) => {
            if (cardStates[idx]) {
                cardStates[idx].ground = relaxBoxGround(
                    cardStates[idx].ground,
                    box,
                    CARD_CONFIG,
                    "card"
                );
            }
        });

        if (doDraw) {
            drawBgGround(scrollY, docHeight);
            drawBoxGround(teamCtx, teamGround, teamBox, scrollY, TEAM_CONFIG.groundStep);
            cardBoxes.forEach((box, idx) => {
                if (cardStates[idx]) {
                    drawBoxGround(
                        cardsCtx,
                        cardStates[idx].ground,
                        box,
                        scrollY,
                        CARD_CONFIG.groundStep
                    );
                }
            });
        }
    }

    function animate() {
        if (removed || document.hidden || !snowEnabled) {
            animationId = null;
            return;
        }
        lastStepTime = performance.now();
        stepPhysics(true);
        animationId = requestAnimationFrame(animate);
    }

    // MULAI SALJU
    function startSnow() {
        if (removed || started || !snowEnabled) return;

        started = true;
        if (!initialized) {
            initializeSnow();
        }
        lastStepTime = performance.now();
        if (document.hidden) {
            startBackgroundLoop();
        } else {
            animate();
        }
    }

    // TAB TIDAK AKTIF
    function handleVisibility() {
        if (document.hidden) {
            if (animationId !== null) {
                cancelAnimationFrame(animationId);
                animationId = null;
            }
            startBackgroundLoop();
        } else {
            stopBackgroundLoop();
            if (started && snowEnabled && !removed) {
                catchUpBackgroundSteps(600);
                if (animationId === null) {
                    animate();
                }
            }
        }
    }

    // BERSIHKAN ANIMASI
    function cleanup() {
        if (removed) return;

        removed = true;
        clearTimeout(startTimer);
        stopBackgroundLoop();

        if (animationId !== null) {
            cancelAnimationFrame(animationId);
        }

        if (attachedTimEl) {
            attachedTimEl.removeEventListener("mouseenter", triggerTeamHoverDrop);
        }

        cardStates.forEach((state) => {
            if (state && state.el && state.handler) {
                state.el.removeEventListener("mouseenter", state.handler);
            }
        });

        window.removeEventListener("resize", resizeCanvas);
        document.removeEventListener("visibilitychange", handleVisibility);

        bgCanvas.remove();
        teamCanvas.remove();
        cardsCanvas.remove();
        toggleBtn.remove();
    }

    window.addEventListener("resize", resizeCanvas);
    document.addEventListener("visibilitychange", handleVisibility);

    // MULAI 2 DETIK SETELAH HOMEPAGE DIBUKA
    const startTimer = setTimeout(startSnow, BG_CONFIG.startDelayMs);

    // PANTAU PERGANTIAN HALAMAN
    const observer = new MutationObserver(() => {
        if (!root.isConnected) {
            cleanup();
            observer.disconnect();
        }
    });

    observer.observe(document.body, {
        childList: true,
        subtree: true
    });
})();