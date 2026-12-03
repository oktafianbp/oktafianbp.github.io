# Custom Domain Setup Guide (Rp 0 Hosting)

This static portfolio uses 100% relative asset paths (`styles/monograph.css`, `scripts/simulators.js`, `assets/...`), so mapping your own custom domain (`oktafianbayu.com` or `oktafian.dev`) takes 5 minutes with zero code changes and zero paid hosting fees.

## Recommended Domain Registrars (2026 Verified)

* **Cloudflare Registrar (At-Cost Wholesale, Zero Renewal Markup, Free WHOIS Privacy):** `.com` ~$10-$11/yr, `.dev` ~$12-$15/yr (`.id` not supported).
* **Porkbun (Flat Pricing, Free WHOIS Privacy & SSL):** `.com` ~$11.08-$11.81/yr flat, `.dev` ~$7.75-$8.75 Year 1 / ~$12.87 renewal, `.id` ~$18.33/yr flat.
* **DomaiNesia (IDR QRIS / Bank Transfer):** `.com` ~Rp 135.000 Year 1 promo, `.id` ~Rp 99.000-249.000 promo (~Rp 199.000+/yr renewal).

## 4-Step Deployment Cutover (GitHub Pages or Cloudflare Pages)

1. **Create `CNAME` File:** Add a root file named `CNAME` containing only your domain (for example, `oktafianbayu.com`).
2. **Configure Apex `A` Records + `www` `CNAME` at Your DNS Provider:**
   * `A @ -> 185.199.108.153`
   * `A @ -> 185.199.109.153`
   * `A @ -> 185.199.110.153`
   * `A @ -> 185.199.111.153`
   * `CNAME www -> oktafianbp.github.io`
3. **Enable HTTPS:** In GitHub Repository Settings -> Pages -> Custom Domain -> check **Enforce HTTPS**.
4. **Update Meta Canonical Tags:** Update `canonical` / `og:url` / `sitemap.xml` / PDF CVs once DNS resolves cleanly. Optionally enable **Cloudflare Email Routing** (`hello@yourdomain.com` forwarding to `ooktafian77@gmail.com`) at Rp 0.
