<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner.svg">
  <img src="assets/banner-light.svg" width="100%" alt="Damond Rivera. I measure what happens on the web, and build small tools for the hours around it. The horizon is my GitHub activity over the last 24 weeks.">
</picture>

I'm a digital analytics and tracking specialist in Guayaquil, Ecuador. For about four years I've been implementing **Google Tag Manager** and **GA4**: tag plans, dataLayer design, event tracking, and the QA that makes the numbers worth trusting.

Outside the container, I build things. Desktop tools, automations that take the repetitive half out of a job, and a timer that watches the sun go down. I studied International Trade, I'm working toward a master's in business intelligence and data science, and I care about using data in a way that respects the people behind it.

## What I've built

### [Gloam](https://github.com/damondrc/gloam)

<p align="center"><a href="https://github.com/damondrc/gloam"><img src="https://raw.githubusercontent.com/damondrc/gloam/main/docs/media/portrait.gif" width="600" alt="Gloam running in the corner of a desktop, with the sun setting over its horizon"></a></p>

A floating focus timer that lives in the corner of your screen. While you focus, the sun sets over the horizon. On a break, the moon rises.

Pick a horizon (water, a city skyline or a mountain ridge), lock it so clicks pass through, shrink it to compact mode, or play music from a local folder, FLAC included. Alert sounds are synthesized, so nothing is bundled. No accounts, no network, no tracking. Yes, from a tracking specialist.

Built with Tauri 2, Svelte 5 and TypeScript. A few megabytes, for Windows and Linux. [Download the latest release](https://github.com/damondrc/gloam/releases/latest).

### One analytics pipeline, three repositories

<p align="center">
<a href="https://damondrc.github.io/portfolio-analytics"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-1.svg"><img src="assets/pipeline-1-light.svg" width="32%" alt="Collection: portfolio-analytics, GTM and GA4 on a SaaS demo"></picture></a>
<a href="https://github.com/damondrc/ecommerce-funnel-analysis"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-2.svg"><img src="assets/pipeline-2-light.svg" width="32%" alt="Analysis: ecommerce-funnel-analysis, 80k events, a SQL funnel, Tableau"></picture></a>
<a href="https://damondrc.github.io/ga4-reporting-automation"><picture><source media="(prefers-color-scheme: dark)" srcset="assets/pipeline-3.svg"><img src="assets/pipeline-3-light.svg" width="32%" alt="Activation: ga4-reporting-automation, a weekly report that rebuilds itself"></picture></a>
</p>

My analytics portfolio is a single data lifecycle split into three stages, sharing one GA4 event schema on purpose. Each card opens its project.

- **[portfolio-analytics](https://damondrc.github.io/portfolio-analytics)** instruments a multi-page SaaS demo with GTM and GA4: an ecommerce dataLayer, Consent Mode v2, a formal measurement plan, container governance, and seven documented bugs with diagnosis and fix.
- **[ecommerce-funnel-analysis](https://github.com/damondrc/ecommerce-funnel-analysis)** takes 80k GA4-style events through a SQL funnel into a [Tableau Public dashboard](https://public.tableau.com/app/profile/damond.rivera/viz/E-commerceConversionFunnelQ22026/EmbudodeconversinQ22026), and finds why mobile converts four times worse than desktop.
- **[ga4-reporting-automation](https://damondrc.github.io/ga4-reporting-automation)** uses Python, the GA4 Data API and GitHub Actions to rebuild and republish a weekly report, with data-quality checks built in.

The reporting stage caught two collection defects that GA4's own interface never showed: a phantom event firing on every page load, and an event lost in a race with page navigation. Both are documented end to end, from the anomaly in the data to the fix in the container.

## On the workbench

**A report generator for people who don't write scripts** <sub>private, in progress</sub><br>
A Windows desktop app that turns an Excel sheet and a sample Word document into finished reports. You click the words in the sample that should change, map them to columns, and save it as a template you reuse every period. It started as a Python script for my own monthly paperwork.

**Measurement as code.** A measurement plan as the source of truth, container exports in version control, and dataLayer contract tests running in CI on every push.

**Deeper into data.** SQL and MySQL through the IBM certificate track, and BigQuery on raw GA4 exports.

**This page.** The hills in the banner are my real GitHub activity. A GitHub Action redraws the sky every morning, and only commits when the data moved.

## Tools

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/stack.svg">
  <img src="assets/stack-light.svg" width="100%" alt="Measure: Google Analytics 4, Google Tag Manager, Consent Mode v2, dataLayer design, tag QA. Analyze: SQL, MySQL, BigQuery, Python, pandas, Tableau, Power BI, Excel. Build: TypeScript, Svelte, Tauri, JavaScript, HTML, CSS, Godot. Automate: GitHub Actions, Playwright, Python, Git, Linux.">
</picture>

## Say hello

[LinkedIn](https://www.linkedin.com/in/damondrc) or [damondrc99@gmail.com](mailto:damondrc99@gmail.com). I answer in English or Spanish.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/footer.svg">
  <img src="assets/footer-light.svg" width="100%" alt="A moon over calm water in dark mode, a low sun in light mode. Thanks for stopping by. See you around!">
</picture>
