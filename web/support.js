const exampleSponsors = [
    { name: "NVIDIA", slug: "nvidia", wordmark: false },
    { name: "AMD", slug: "amd", wordmark: true },
    { name: "Intel", slug: "intel", wordmark: true },
    { name: "Cloudflare", slug: "cloudflare", wordmark: false },
    { name: "Hugging Face", slug: "huggingface", wordmark: false },
];
const supportAmounts = {
    donate: [10, 25, 50, 100],
    sponsor: [200, 500, 1000, 2500],
};
let sponsorPaused = false;
let supportMode = "donate";
let supportAmount = 50;
let supportFrequency = "monthly";
let supportTrigger;

const supportIcon = (name) => {
    const paths = {
        pause: '<path d="M9 5v14M15 5v14"/>',
        play: '<path d="m8 5 11 7-11 7Z"/>',
        close: '<path d="m6 6 12 12M6 18 18 6"/>',
        plus: '<path d="M12 5v14M5 12h14"/>',
        check: '<path d="m5 12 4 4L19 6"/>',
        heart: '<path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1.1-1.1a5.5 5.5 0 0 0-7.8 7.8L12 21l8.8-8.6a5.5 5.5 0 0 0 0-7.8Z"/>',
    };
    return `<svg class="icon" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${paths[name]}</svg>`;
};

export function sponsorStrip() {
    const logos = exampleSponsors
        .map(
            (brand) =>
                `<span class="sponsor-brand ${brand.slug}" role="listitem"><span class="sponsor-mark ${brand.wordmark ? "full-wordmark" : ""}" style="--brand-mark: url('assets/sponsors/${brand.slug}.svg')" aria-hidden="true"></span><span${brand.wordmark ? ' class="sr-only"' : ""}>${brand.name}</span></span>`,
        )
        .join("");
    return `<section class="sponsor-section" aria-labelledby="sponsor-title" data-sponsor-paused="${sponsorPaused}"><div class="container">
      <div class="sponsor-row"><div class="sponsor-label"><span class="overline" id="sponsor-title">Support the work</span><span class="demo-tag">Demo showcase</span></div>
      <div class="sponsor-marquee"><div class="sponsor-track"><div class="sponsor-group" role="list" aria-label="Illustrative company logos">${logos}</div><div class="sponsor-group" aria-hidden="true">${logos}</div></div></div>
      <div class="sponsor-actions"><button class="sponsor-motion" data-sponsor-motion aria-pressed="${sponsorPaused}" aria-label="${sponsorPaused ? "Resume" : "Pause"} logo animation">${supportIcon(sponsorPaused ? "play" : "pause")}</button><button class="button sponsor-cta" data-support-open="sponsor">${supportIcon("plus")}Your logo here</button></div></div>
      <p class="sponsor-note">Example logos for this preview. No current sponsorships are implied.</p>
    </div></section>`;
}

function renderSupport(complete = false, focus = "") {
    const dialog = document.querySelector("#support-dialog");
    const sponsor = supportMode === "sponsor";
    const recurring = sponsor || supportFrequency === "monthly";
    const total = `$${supportAmount.toLocaleString("en")}`;
    dialog.innerHTML = `<div class="support-shell"><header class="support-header"><span class="support-wordmark">Open Theoretical Physics</span><button class="support-close" data-support-close aria-label="Close support preview">${supportIcon("close")}</button></header>
      <div class="support-body"><span class="demo-tag">Interactive demo</span>${
          complete
              ? `
        <div class="support-complete-mark">${supportIcon("check")}</div><h2 id="support-title" tabindex="-1">Preview complete.</h2><p id="support-intro">You explored a ${total}${recurring ? "/month" : " one-time"} ${sponsor ? "sponsorship" : "donation"}.</p><div class="support-example-note">This is a demonstration. No payment was made and no details were collected.</div><button class="button button-secondary support-back" data-support-back>Try another amount</button>
      `
              : `
        <h2 id="support-title">Help the next<br>proof happen.</h2><p id="support-intro">A shared foundation for open research, one precisely checked result at a time.</p>
        <div class="support-tabs" role="group" aria-label="Type of support"><button data-support-mode="donate" aria-pressed="${!sponsor}">Donate</button><button data-support-mode="sponsor" aria-pressed="${sponsor}">Sponsor</button></div>
        ${sponsor ? '<p class="support-field-label">Explore a sample monthly sponsorship</p>' : `<div class="support-frequency" role="group" aria-label="Donation frequency"><button data-support-frequency="monthly" aria-pressed="${recurring}">Monthly</button><button data-support-frequency="once" aria-pressed="${!recurring}">One time</button></div><p class="support-field-label">Choose a sample amount</p>`}
        <div class="support-amounts" role="group" aria-label="${sponsor ? "Sponsorship" : "Donation"} amount">${supportAmounts[supportMode].map((amount) => `<button data-support-amount="${amount}" aria-pressed="${supportAmount === amount}"><span>$${amount.toLocaleString("en")}</span>${supportAmount === amount ? supportIcon("check") : ""}</button>`).join("")}</div>
        <div class="support-purpose">${sponsor ? '<div class="support-logo-slot">YOUR LOGO</div><h3>A place alongside future supporters.</h3><p>Preview a logo placement in the supporter strip. These tiers and company logos are illustrative.</p>' : `${supportIcon("heart")}<h3>Small support. Shared progress.</h3><p>Help sustain proof infrastructure, maintain the open library, and prepare more tasks for community agents.</p>`}</div>
      `
      }</div>
      <footer class="support-bottom">${complete ? '<button class="button button-primary" data-support-close>Back to the research</button>' : `<div class="support-total"><span>${sponsor ? "Sample sponsorship" : "Sample contribution"}</span><strong>${total}<small>${recurring ? "/month" : " once"}</small></strong></div><button class="button button-primary" data-support-preview>Preview ${sponsor ? "sponsorship" : "donation"}</button>`}<p>Demo only · Payments are not connected.</p></footer></div>`;
    if (focus) dialog.querySelector(focus)?.focus({ preventScroll: true });
}

export function setupSupport() {
    const dialog = document.querySelector("#support-dialog");
    dialog.addEventListener("close", () => {
        document.body.classList.remove("support-open");
        supportTrigger?.focus({ preventScroll: true });
    });
    dialog.addEventListener("click", (event) => {
        const bounds = dialog.getBoundingClientRect();
        if (
            event.target === dialog &&
            (event.clientX < bounds.left ||
                event.clientX > bounds.right ||
                event.clientY < bounds.top ||
                event.clientY > bounds.bottom)
        )
            dialog.close();
    });
    document.addEventListener("visibilitychange", () => {
        document.documentElement.toggleAttribute(
            "data-sponsors-hidden",
            document.hidden,
        );
    });
    document.addEventListener("click", (event) => {
        const button = event.target.closest("button");
        if (!button) return;
        if (button.hasAttribute("data-sponsor-motion")) {
            sponsorPaused = !sponsorPaused;
            document.querySelector(".sponsor-section").dataset.sponsorPaused =
                String(sponsorPaused);
            button.setAttribute("aria-pressed", String(sponsorPaused));
            button.setAttribute(
                "aria-label",
                `${sponsorPaused ? "Resume" : "Pause"} logo animation`,
            );
            button.innerHTML = supportIcon(sponsorPaused ? "play" : "pause");
        } else if (button.dataset.supportOpen) {
            supportTrigger = button;
            supportMode =
                button.dataset.supportOpen === "sponsor" ? "sponsor" : "donate";
            supportAmount = supportMode === "sponsor" ? 200 : 50;
            supportFrequency = "monthly";
            renderSupport();
            document.body.classList.add("support-open");
            dialog.showModal();
        } else if (button.hasAttribute("data-support-close")) {
            dialog.close();
        } else if (
            button.dataset.supportMode &&
            supportAmounts[button.dataset.supportMode]
        ) {
            supportMode = button.dataset.supportMode;
            supportAmount = supportMode === "sponsor" ? 200 : 50;
            renderSupport(false, `[data-support-mode="${supportMode}"]`);
        } else if (
            ["monthly", "once"].includes(button.dataset.supportFrequency)
        ) {
            supportFrequency = button.dataset.supportFrequency;
            renderSupport(
                false,
                `[data-support-frequency="${supportFrequency}"]`,
            );
        } else if (
            supportAmounts[supportMode].includes(
                Number(button.dataset.supportAmount),
            )
        ) {
            supportAmount = Number(button.dataset.supportAmount);
            renderSupport(false, `[data-support-amount="${supportAmount}"]`);
        } else if (button.hasAttribute("data-support-preview")) {
            renderSupport(true, "#support-title");
        } else if (button.hasAttribute("data-support-back")) {
            renderSupport(false, `[data-support-amount="${supportAmount}"]`);
        }
    });
}
