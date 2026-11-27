/* ==========================================================================
   Dynamic Portfolio Interactive Scripts
   ========================================================================== */

// ----- Toast Helper -----
function showToast(message) {
    const container = document.getElementById("toastContainer");
    if (!container) return;
    const toast = document.createElement("div");
    toast.className = "toast";
    toast.textContent = message;
    container.appendChild(toast);
    setTimeout(() => {
        toast.style.opacity = "0";
        toast.style.transform = "translateY(8px)";
        setTimeout(() => toast.remove(), 250);
    }, 2800);
}

// ----- Mobile Menu -----
const menuToggle = document.querySelector(".menu-toggle");
const navLinks = document.querySelector(".nav-links");

if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
        const isOpen = navLinks.classList.toggle("active");
        menuToggle.setAttribute("aria-expanded", String(isOpen));
        menuToggle.setAttribute("aria-label", isOpen ? "Close navigation menu" : "Open navigation menu");
    });

    navLinks.querySelectorAll("a").forEach(link => {
        link.addEventListener("click", () => {
            navLinks.classList.remove("active");
            menuToggle.setAttribute("aria-expanded", "false");
            menuToggle.setAttribute("aria-label", "Open navigation menu");
        });
    });
}

// ----- Dark / Light Theme -----
const themeToggle = document.getElementById("themeToggle");
const themeColorMeta = document.querySelector('meta[name="theme-color"]');
const THEME_COLORS = { dark: "#060f1d", light: "#f5f7fc" };

function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    if (themeColorMeta) themeColorMeta.setAttribute("content", THEME_COLORS[theme] || "#060f1d");
    if (themeToggle) {
        themeToggle.setAttribute("aria-label", theme === "dark" ? "Switch to light mode" : "Switch to dark mode");
        themeToggle.setAttribute("aria-pressed", String(theme === "light"));
    }
}

applyTheme(document.documentElement.getAttribute("data-theme") || "dark");

if (themeToggle) {
    themeToggle.addEventListener("click", () => {
        const next = document.documentElement.getAttribute("data-theme") === "dark" ? "light" : "dark";
        applyTheme(next);
        try { localStorage.setItem("portfolio-theme", next); } catch (e) {}
    });
}

// ----- Scroll Progress, Header Shadow & Back-to-Top -----
const scrollProgress = document.getElementById("scrollProgress");
const siteHeader = document.getElementById("siteHeader");
const backToTop = document.getElementById("backToTop");

function handleScroll() {
    const scrollY = window.scrollY;
    if (siteHeader) siteHeader.classList.toggle("scrolled", scrollY > 12);
    if (backToTop) backToTop.classList.toggle("visible", scrollY > 400);
    if (scrollProgress) {
        const maxScroll = document.documentElement.scrollHeight - window.innerHeight;
        const pct = maxScroll > 0 ? Math.min(100, (scrollY / maxScroll) * 100) : 0;
        scrollProgress.style.width = `${pct}%`;
    }
}

window.addEventListener("scroll", handleScroll, { passive: true });
handleScroll();

if (backToTop) {
    backToTop.addEventListener("click", () => {
        window.scrollTo({ top: 0, behavior: "smooth" });
    });
}

// ----- Scroll Reveal Animation -----
const revealEls = document.querySelectorAll(".reveal");
if ("IntersectionObserver" in window && revealEls.length) {
    const observer = new IntersectionObserver(
        (entries) => {
            entries.forEach((entry) => {
                if (entry.isIntersecting) {
                    entry.target.classList.add("revealed");
                    observer.unobserve(entry.target);
                }
            });
        },
        { threshold: 0.08, rootMargin: "0px 0px -30px 0px" }
    );
    revealEls.forEach((el) => observer.observe(el));
} else {
    revealEls.forEach((el) => el.classList.add("revealed"));
}

// ----- Skills Filter & Search -----
const skillFilters = document.getElementById("skillFilters");
const skillSearch = document.getElementById("skillSearch");
const skillsGrid = document.getElementById("skillsGrid");
const skillsEmpty = document.getElementById("skillsEmpty");

if (skillsGrid) {
    let activeSkillCat = "all";

    const filterSkills = () => {
        const q = (skillSearch ? skillSearch.value : "").trim().toLowerCase();
        const cards = skillsGrid.querySelectorAll(".skill-card");
        let shown = 0;

        cards.forEach((card) => {
            const cat = card.dataset.category || "";
            const text = card.dataset.search || "";
            const matchCat = activeSkillCat === "all" || cat === activeSkillCat;
            const matchSearch = !q || text.includes(q);
            const show = matchCat && matchSearch;
            card.style.display = show ? "" : "none";
            if (show) shown += 1;
        });

        if (skillsEmpty) skillsEmpty.hidden = shown > 0;
    };

    if (skillFilters) {
        skillFilters.addEventListener("click", (e) => {
            const btn = e.target.closest(".filter-pill");
            if (!btn) return;
            skillFilters.querySelectorAll(".filter-pill").forEach((b) => b.classList.remove("active"));
            btn.classList.add("active");
            activeSkillCat = btn.dataset.filter || "all";
            filterSkills();
        });
    }

    if (skillSearch) {
        skillSearch.addEventListener("input", filterSkills);
    }
}

// ----- Projects Filter -----
const projectFilters = document.getElementById("projectFilters");
const projectsGrid = document.getElementById("projectsGrid");
const projectsEmpty = document.getElementById("projectsEmpty");

if (projectFilters && projectsGrid) {
    projectFilters.addEventListener("click", (e) => {
        const btn = e.target.closest(".filter-pill");
        if (!btn) return;
        projectFilters.querySelectorAll(".filter-pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const filter = btn.dataset.filter || "all";
        let shown = 0;

        projectsGrid.querySelectorAll(".project-card").forEach((card) => {
            const status = card.dataset.status || "";
            const show = filter === "all" || status === filter;
            card.style.display = show ? "" : "none";
            if (show) shown += 1;
        });

        if (projectsEmpty) projectsEmpty.hidden = shown > 0;
    });
}

// ----- Experience Filter -----
const experienceFilters = document.getElementById("experienceFilters");
if (experienceFilters) {
    experienceFilters.addEventListener("click", (e) => {
        const btn = e.target.closest(".filter-pill");
        if (!btn) return;
        experienceFilters.querySelectorAll(".filter-pill").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        const filter = btn.dataset.filter || "all";
        document.querySelectorAll(".experience-category[data-section]").forEach((sec) => {
            sec.style.display = filter === "all" || sec.dataset.section === filter ? "" : "none";
        });
    });
}

// ----- Screenshot Lightbox -----
const lightbox = document.getElementById("imageLightbox");
const lightboxImg = document.getElementById("lightboxImg");
const lightboxCaption = document.getElementById("lightboxCaption");
const lightboxClose = document.getElementById("lightboxClose");

if (lightbox && lightboxImg) {
    document.querySelectorAll("[data-lightbox-src]").forEach((btn) => {
        btn.addEventListener("click", () => {
            lightboxImg.src = btn.dataset.lightboxSrc;
            lightboxImg.alt = btn.dataset.lightboxCaption || "Project screenshot";
            if (lightboxCaption) lightboxCaption.textContent = btn.dataset.lightboxCaption || "";
            lightbox.hidden = false;
            document.body.style.overflow = "hidden";
        });
    });

    const closeLightbox = () => {
        lightbox.hidden = true;
        lightboxImg.src = "";
        document.body.style.overflow = "";
    };

    if (lightboxClose) lightboxClose.addEventListener("click", closeLightbox);
    lightbox.addEventListener("click", (e) => {
        if (e.target === lightbox) closeLightbox();
    });
    document.addEventListener("keydown", (e) => {
        if (e.key === "Escape" && !lightbox.hidden) closeLightbox();
    });
}

// ----- Copy Email Button -----
document.querySelectorAll("[data-copy-text]").forEach((btn) => {
    btn.addEventListener("click", async () => {
        const text = btn.dataset.copyText;
        try {
            await navigator.clipboard.writeText(text);
            const orig = btn.textContent;
            btn.textContent = "Copied!";
            showToast("Email copied to clipboard");
            setTimeout(() => { btn.textContent = orig; }, 1800);
        } catch (err) {
            showToast(text);
        }
    });
});

// ----- Dynamic Backend Contact Form -----
const contactForm = document.getElementById("contactForm");
const formStatus = document.getElementById("formStatus");

if (contactForm && formStatus) {
    contactForm.addEventListener("submit", async (event) => {
        event.preventDefault();
        const submitButton = contactForm.querySelector('button[type="submit"]');
        const buttonText = submitButton.querySelector("span");

        submitButton.disabled = true;
        buttonText.textContent = "Sending...";
        formStatus.textContent = "";
        formStatus.className = "form-status";

        const payload = Object.fromEntries(new FormData(contactForm).entries());

        try {
            const response = await fetch(contactForm.action, {
                method: "POST",
                headers: { "Content-Type": "application/json", Accept: "application/json" },
                body: JSON.stringify(payload),
            });
            const result = await response.json();

            if (response.ok && result.ok) {
                formStatus.textContent = "✓ " + result.message;
                formStatus.className = "form-status success";
                contactForm.reset();
                showToast("Message delivered to inbox!");
            } else {
                throw new Error(result.error || "Message submission failed");
            }
        } catch (error) {
            formStatus.textContent = error.message || "Sorry! Something went wrong. Please try again.";
            formStatus.className = "form-status error";
        } finally {
            submitButton.disabled = false;
            buttonText.textContent = "Send Message";
        }
    });
}
