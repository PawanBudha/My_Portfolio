
// Yo JavaScript le mobile menu ra Formspree contact form handle garxa

// Mobile navbar toggle handle garne
const menuToggle = document.querySelector(".menu-toggle"); // Hamburger button select garne
const navLinks = document.querySelector(".nav-links"); // Navigation links select garne

if (menuToggle && navLinks) {
    menuToggle.addEventListener("click", () => {
        const isOpen = navLinks.classList.toggle("active"); // Menu toggle garne
        menuToggle.setAttribute("aria-expanded", String(isOpen)); // Button state update garne
        menuToggle.setAttribute("aria-label", isOpen ? "Close navigation menu" : "Open navigation menu"); // Accessibility update garne
    });

    navLinks.querySelectorAll("a").forEach(link => {
        link.addEventListener("click", () => {
            navLinks.classList.remove("active"); // Page change huda menu close garne
            menuToggle.setAttribute("aria-expanded", "false"); // Menu state reset garne
            menuToggle.setAttribute("aria-label", "Open navigation menu"); // Button label reset garne
        });
    });

    window.addEventListener("pageshow", () => {
        navLinks.classList.remove("active"); // Back/forward navigation ma menu reset garne
        menuToggle.setAttribute("aria-expanded", "false"); // Button state reset garne
        menuToggle.setAttribute("aria-label", "Open navigation menu"); // Button label reset garne
    });
}
// Contact form submission handle garne
const contactForm = document.querySelector("#contactForm"); // Contact form select garne
const formStatus = document.querySelector("#formStatus"); // Status message select garne

if (contactForm && formStatus) {
    contactForm.addEventListener("submit", async (event) => {
        event.preventDefault(); // Default Formspree redirect rokne

        const submitButton = contactForm.querySelector('button[type="submit"]'); // Submit button select garne
        const buttonText = submitButton.querySelector("span"); // Button ko text select garne

        submitButton.disabled = true; // Multiple submission rokne
        buttonText.textContent = "Sending..."; // Sending status dekhaune

        formStatus.textContent = ""; // Purano status clear garne
        formStatus.className = "form-status"; // Purano status class hataune

        formStatus.scrollIntoView({ behavior: "smooth", block: "center" }); // Sending status samma smooth scroll garne

        try {
            const response = await fetch(contactForm.action, { // Formspree ma data send garne
                method: "POST",
                body: new FormData(contactForm),
                headers: {
                    Accept: "application/json"
                }
            });

            if (response.ok) {
                formStatus.textContent = "✓ Message sent successfully! Thank you for reaching out. I'll get back to you soon."; // Success message dekhaune
                formStatus.className = "form-status success"; // Success styling apply garne
                contactForm.reset(); // Form fields clear garne
            } else {
                throw new Error("Message submission failed"); // Error handle garne
            }

        } catch (error) {
            formStatus.textContent = "Sorry! Something went wrong. Please try again."; // Error message dekhaune
            formStatus.className = "form-status error"; // Error styling apply garne
        } finally {
            submitButton.disabled = false; // Submit button enable garne
            buttonText.textContent = "Send Message"; // Button text restore garne

            formStatus.scrollIntoView({ behavior: "smooth", block: "center" }); // Final success/error message samma smooth scroll garne
        }
    });
}
// Current page ko navbar link lai active bubble dine

const currentPage = window.location.pathname.split("/").pop() || "index.html"; // Current page ko filename lina

document.querySelectorAll(".nav-links a").forEach(link => {
    const linkPage = link.getAttribute("href").split("/").pop(); // Link ko page filename lina

    if (linkPage === currentPage) {
        link.classList.add("active"); // Current page ko link active banaune
    }
});