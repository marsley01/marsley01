<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/header-dark.svg">
  <img src="assets/header-light.svg" alt="I'm Marsley. I love building. Currently building, always building." width="100%">
</picture>

## I'm Marsley.

I love building. Currently building, always building.

By day I'm a frontend developer at [Codechi](https://codechi.net), a software studio in Nairobi. The rest of my time goes into Edyfra, my own study platform, and into open source tools like Agent Preflight. I like owning the whole thing, from the screen people tap on down to the database, the Python services and the M-Pesa payment.

<br>

## Major projects

<table>
<tr>
<td width="55%" valign="top">
<a href="https://www.edyfra.online"><img src="assets/edyfra.webp" alt="Scrolling through the Edyfra homepage" width="100%"></a>
</td>
<td width="45%" valign="top">
<p><code>01</code>&nbsp; <sub>EDTECH · FOUNDER · 2024 – NOW</sub></p>
<h3>Edyfra</h3>
<p>A study platform I started for Kenyan students, Form 1 to university: verified tutors, video study rooms, past papers and an AI study assistant. Won Best Project at a 2025 hackathon.</p>
<p><code>Next.js</code> <code>FastAPI</code> <code>Postgres</code> <code>Redis</code> <code>M-Pesa</code></p>
<p><a href="https://www.edyfra.online">edyfra.online ↗</a></p>
</td>
</tr>
<tr>
<td width="55%" valign="top">
<a href="https://github.com/marsley01/agent-preflight">
<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/preflight-dark.svg">
  <img src="assets/preflight-light.svg" alt="Agent Preflight scanning a project and finding 3 issues" width="100%">
</picture>
</a>
</td>
<td width="45%" valign="top">
<p><code>02</code>&nbsp; <sub>OPEN SOURCE · CLI · 2026</sub></p>
<h3>Agent Preflight</h3>
<p>An open source tool that checks a repo for the mistakes AI coding agents keep making: leaked keys, tables without RLS, unguarded routes, and payment webhooks that skip signature checks. Run it before you deploy.</p>
<p><code>TypeScript</code> <code>Node.js</code> <code>npm</code></p>
<p><a href="https://www.npmjs.com/package/@preflight-agent/cli">npm ↗</a> &nbsp;·&nbsp; <a href="https://github.com/marsley01/agent-preflight">code ↗</a></p>
</td>
</tr>
<tr>
<td width="55%" valign="top">
<a href="https://codechi.net"><img src="assets/codechi.webp" alt="Scrolling through the Codechi homepage" width="100%"></a>
</td>
<td width="45%" valign="top">
<p><code>03</code>&nbsp; <sub>SOFTWARE STUDIO · FRONTEND DEVELOPER</sub></p>
<h3>Codechi</h3>
<p>The software company I work for. A small Nairobi team that designs and builds web and mobile apps, M-Pesa payments and AI tools for businesses. I work on the frontend.</p>
<p><code>Next.js</code> <code>React</code> <code>Tailwind CSS</code></p>
<p><a href="https://codechi.net">codechi.net ↗</a></p>
</td>
</tr>
</table>

<details>
<summary><b>How Edyfra is built</b></summary>
<br>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/edyfra-arch-dark.svg">
  <img src="assets/edyfra-arch-light.svg" alt="Edyfra architecture: a Next.js app on Vercel connected to Supabase, a FastAPI service, Upstash Redis, Stream and M-Pesa" width="100%">
</picture>

- **Next.js on Vercel** serves the pages and most API routes. Prisma talks to Supabase Postgres, and row-level security policies guard the tables.
- **A FastAPI service on Railway** handles tutor matching and the AI study agents, and reads the same database.
- **Payments** use M-Pesa STK push. Safaricom calls back to an API route when the customer confirms on their phone.
- **Upstash Redis** rate-limits the API. **Stream** runs the video study rooms and chat.

</details>

<br>

## Other projects

<table>
<tr>
<td width="33%" valign="top">
<a href="https://trivokenya.store"><img src="assets/trivo.webp" alt="Scrolling through the Trivo Kenya store" width="100%"></a>
<h3>Trivo Kenya</h3>
<p>An online store for phones and laptops. Order on WhatsApp or check out and pay with M-Pesa or on delivery.</p>
<p><a href="https://trivokenya.store">trivokenya.store ↗</a></p>
</td>
<td width="33%" valign="top">
<a href="https://munchify.co.ke"><img src="assets/munchify.webp" alt="Scrolling through the Munchify homepage" width="100%"></a>
<h3>Munchify</h3>
<p>Food, groceries and pharmacy essentials delivered around Maseno, paid with M-Pesa. I was part of the team that built it.</p>
<p><a href="https://munchify.co.ke">munchify.co.ke ↗</a></p>
</td>
<td width="33%" valign="top">
<a href="https://cyzora.co.ke"><img src="assets/cyzora.webp" alt="Scrolling through the Cyzora homepage" width="100%"></a>
<h3>Cyzora Pay</h3>
<p>A payment gateway for Kenyan businesses. One integration covers M-Pesa and the other ways customers pay. I contribute to it.</p>
<p><a href="https://cyzora.co.ke">cyzora.co.ke ↗</a></p>
</td>
</tr>
</table>

<br>

## What I work with

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack-dark.svg">
  <img src="assets/stack-light.svg" alt="Languages: TypeScript, Python, SQL, JavaScript. Frontend: Next.js, React, Tailwind CSS, Framer Motion, GSAP, Three.js. Backend: Node.js, FastAPI, Prisma, Zod. Data: PostgreSQL, Supabase, Redis. Payments and messaging: M-Pesa Daraja, Stream, Resend, Web Push. Infra: Vercel, Cloudflare Workers, Railway, GitHub Actions, Linux." width="100%">
</picture>

<br>

## Want to know more?

Everything else, with more projects and how to reach me, is on my site: **[marsleymash.space ↗](https://www.marsleymash.space)**

<p>
  <a href="https://ke.linkedin.com/in/marsley-anunda-840ab82b0">LinkedIn ↗</a> &nbsp;·&nbsp;
  <a href="https://x.com/marsleymash">X ↗</a>
</p>
