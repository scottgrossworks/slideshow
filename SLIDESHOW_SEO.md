# Video FAQ Pages — Implementation Plan

## Purpose

This document contains everything needed to build 5 video FAQ pages for theleedz.com. A new Claude session with zero context can use this document to execute the entire project.

---

## Background: What Is The Leedz?

**theleedz.com** is a peer-to-peer marketplace where gig-economy vendors (DJs, photographers, caterers, caricature artists, etc.) buy and sell overflow booking leads ("leedz") directly to each other. When a vendor is booked for a date but keeps receiving inquiries, they post the overflow lead on The Leedz. Other vendors in the same trade buy the client contact info through Square checkout.

- **Free to sign up, free to browse**
- **9% Leedz fee + 3% Square fee on sales only** — seller nets ~88%
- **Email endpoints:** grow@theleedz.com (login), find@theleedz.com (browse), share@theleedz.com (post)
- **Dashboard:** Full-featured dashboard with magic-link auth, user profile, marketplace, friends list, trade subscriptions
- **Public API:** theleedz.com/openapi.json

---

## What Are We Building?

5 standalone HTML pages on theleedz.com. Each page answers one specific question that gig vendors Google. The page has:

1. The question as the H1 (matches what people search)
2. The video embedded (MP4, self-hosted)
3. A short text answer below (so Google can index it)
4. Schema markup (VideoObject + FAQPage) so Google shows rich results
5. Internal links to existing SEO landing pages and signup

---

## Video-to-Question Mapping

| Video File | Target Question (H1) | Page Slug |
|------------|----------------------|-----------|
| `share_friends.mp4` | "How do I share a booking lead with other vendors?" | `faq-share-lead.html` |
| `share_airwolf.mp4` | "How do event vendors share overflow leads?" | `faq-overflow-leads.html` |
| `share_deLa.mp4` | "What happens when you're booked and get another inquiry?" | `faq-booked-inquiry.html` |
| `share_jokersWild.mp4` | "How do gig vendors send leads to friends?" | `faq-send-leads-friends.html` |
| `claude_kieth.mp4` | "How to use AI to create marketing videos for small business" | `faq-ai-marketing-video.html` |

---

## Why This Works

- Google indexes video pages and shows them in **video carousels**
- FAQPage schema gets **rich snippets** (expandable answers in search results)
- Each page targets a **long-tail keyword** vendors actually search
- The text answer gives Google something to crawl (video alone isn't indexable)
- Internal links between FAQ pages and existing SEO landing pages build **link authority**
- Pages are lightweight — fast load, high Core Web Vitals scores

### Target Searches

- "how to share event leads with other vendors"
- "what to do with overflow booking requests"
- "peer to peer lead sharing for DJs/photographers"
- "AI marketing video tools for small business"
- "what to do when double booked gig"
- "send overflow bookings to friends"

---

## Existing Site Architecture

**Repo:** `C:\Users\Scott\Desktop\WKG\LEEDZ\FRONT_3\`
**Git remote:** `https://github.com/scottgrossworks/FRONT_3.git` (branch: main)
**Deploy:** `git push` to main → CloudFront CDN serves static files at theleedz.com

**Tech stack:**
- Pure vanilla HTML/CSS/JavaScript (ES6 modules). NO frameworks.
- AWS backend: Lambda + API Gateway + DynamoDB
- Auth: Passwordless magic links via JWT

**Key existing files:**

| File | Purpose |
|------|---------|
| `index.html` | Main landing page |
| `css/globals.css` | Global CSS variables, colors, layout |
| `css/index.css` | Landing page styles |
| `css/landing.css` | Shared styles for SEO landing pages (already exists from Phase 1) |
| `leedz_about.html` | About the founder |
| `leedz_how-to.html` | How to use the platform |
| `sitemap.xml` | Existing sitemap (needs video page entries added) |
| `robots.txt` | Crawler directives (already exists) |

**CSS variables (from globals.css):**
```css
--LEEDZ_BKG: rgb(10, 12, 34);          /* Dark navy background */
--LEEDZ_BKG_LIGHT: rgb(30, 35, 83);
--LEEDZ_GREEN: rgb(97, 234, 178);      /* Bright accent */
--LEEDZ_DARKGREEN: #01be5e;
--LEEDZ_LIGHTGREEN: rgb(215, 240, 230);
--LEEDZ_DARKGRAY: #2c2c2c;
--LEEDZ_MEDGRAY: #717171;
--FONT_3: "Lato", sans-serif;
--MAIN_CONTENT_WIDTH: 1080px;
```

**Google Analytics:** `G-PDE9MQDZ5V`
**Responsive breakpoint:** 768px

**Existing SEO landing pages** (from Phase 1 — link TO these from FAQ pages):
- `dj-leads.html`, `caricature-leads.html`, `photographer-leads.html`
- `vendor-leads.html`, `wedding-vendor-leads.html`

**Existing SEO plan document:** `FRONT_3\DOCS\SEO_PLAN.md` — contains full site architecture, header/footer HTML, CSS variable definitions, JSON-LD templates. Read it for exact HTML patterns.

---

## Video Hosting

The MP4 files are currently at:
```
C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\VIDS\
  share_deLa.mp4       (1.1MB, ~34s)
  share_airwolf.mp4    (672KB, ~23s)
  share_jokersWild.mp4 (666KB, ~22s)
  share_friends.mp4    (956KB, ~26s)
  claude_kieth.mp4     (728KB, ~25s)
```

**For deployment:** Copy these to `FRONT_3/vid/` (create directory). They'll be served from the CDN at `https://theleedz.com/vid/share_friends.mp4` etc.

All videos are 1080x1080 square, H.264, AAC 128kbps, 30fps.

---

## Page Template Structure

Every FAQ page follows this identical structure. Only the H1 question, video src, text answer, and schema change per page.

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <!-- 1. SEO meta tags — unique per page -->
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{Question} | The Leedz</title>
    <meta name="description" content="{150-char answer summary}">
    <meta name="keywords" content="{comma-separated long-tail keywords}">
    <link rel="canonical" href="https://theleedz.com/{slug}">
    <meta name="robots" content="index, follow">

    <!-- OG tags -->
    <meta property="og:title" content="{Question} | The Leedz">
    <meta property="og:description" content="{Short answer}">
    <meta property="og:url" content="https://theleedz.com/{slug}">
    <meta property="og:type" content="video.other">
    <meta property="og:video" content="https://theleedz.com/vid/{video_file}">
    <meta property="og:video:type" content="video/mp4">
    <meta property="og:video:width" content="1080">
    <meta property="og:video:height" content="1080">
    <meta property="og:site_name" content="The Leedz">

    <!-- Twitter Card -->
    <meta name="twitter:card" content="player">
    <meta name="twitter:site" content="@LeedzLyfe">
    <meta name="twitter:title" content="{Question}">
    <meta name="twitter:description" content="{Short answer}">
    <meta name="twitter:player" content="https://theleedz.com/{slug}">
    <meta name="twitter:player:width" content="1080">
    <meta name="twitter:player:height" content="1080">

    <!-- 2. Favicon (same as index.html) -->
    <link rel="icon" type="image/x-icon" href="/img/leedz.ico">

    <!-- 3. CSS -->
    <link rel="stylesheet" href="css/globals.css">
    <link rel="stylesheet" href="css/landing.css">
    <link rel="stylesheet" href="css/faq-video.css">

    <!-- 4. Google Analytics -->
    <script async src="https://www.googletagmanager.com/gtag/js?id=G-PDE9MQDZ5V"></script>
    <script>
        window.dataLayer = window.dataLayer || [];
        function gtag(){dataLayer.push(arguments);}
        gtag('js', new Date());
        gtag('config', 'G-PDE9MQDZ5V');
    </script>

    <!-- 5. JSON-LD: VideoObject + FAQPage -->
    <script type="application/ld+json">
    {VIDEO_OBJECT_SCHEMA}
    </script>
    <script type="application/ld+json">
    {FAQ_PAGE_SCHEMA}
    </script>
</head>
<body>

    <!-- 6. Header — same as index.html, nav links back to index -->
    <header>
        <div class="row">
            <div class="column header_col">
                <center id="page_title">
                    <img src="/img/grass.png" alt="The Leedz logo accent">
                    <img src="/img/logo_white.png" class="logo" alt="The Leedz">
                </center>
            </div>
        </div>
        <nav>
            <div class="row" id="links_header">
                <a href="https://theleedz.com/">Home</a>
                <a href="https://theleedz.com/leedz_about.html">About</a>
                <a href="https://theleedz.com/leedz_contact.html">Contact</a>
            </div>
        </nav>
    </header>

    <!-- 7. Main content -->
    <main>
        <!-- Question as H1 -->
        <section class="faq_hero">
            <h1>{THE QUESTION}</h1>
        </section>

        <!-- Embedded video -->
        <section class="faq_video">
            <video controls preload="metadata" width="100%" style="max-width:540px;">
                <source src="/vid/{video_file}" type="video/mp4">
                Your browser does not support video.
            </video>
        </section>

        <!-- Text answer (3-4 sentences for Google to index) -->
        <section class="faq_answer">
            <p>{TEXT_ANSWER_PARAGRAPH}</p>
        </section>

        <!-- Internal links -->
        <section class="faq_links">
            <h2>Related</h2>
            <ul>
                <li><a href="https://theleedz.com/{related_faq_1}">{Related question 1}</a></li>
                <li><a href="https://theleedz.com/{related_faq_2}">{Related question 2}</a></li>
                <li><a href="https://theleedz.com/{related_landing}">{Related landing page}</a></li>
            </ul>
        </section>

        <!-- CTA -->
        <section class="faq_cta">
            <h2>Get Started Free</h2>
            <p>Email <strong>grow@theleedz.com</strong> — magic link, no passwords, no app.</p>
            <a href="https://theleedz.com/" class="cta_button">Visit The Leedz</a>
        </section>
    </main>

    <!-- 8. Footer — same as index.html -->
    <footer id="page_footer">
        <div class="row" id="footer_links">
            <a href="https://theleedz.com/leedz_tos.html">Terms of Service</a>
            <span class="footer_right">
                <a href="https://theleedz.com/leedz_about.html">About</a>
                <a href="https://theleedz.com/leedz_contact.html">Contact</a>
            </span>
        </div>
    </footer>

</body>
</html>
```

---

## New CSS File: css/faq-video.css

Create `C:\Users\Scott\Desktop\WKG\LEEDZ\FRONT_3\css\faq-video.css`

Styles needed (reuse globals.css variables, do NOT duplicate existing styles):

```css
/* FAQ Video page styles */
.faq_hero {
    text-align: center;
    padding: 40px 20px 20px;
}
.faq_hero h1 {
    font-family: var(--FONT_3);
    color: var(--LEEDZ_GREEN);
    font-size: 2em;
    font-weight: 700;
    max-width: var(--MAIN_CONTENT_WIDTH);
    margin: 0 auto;
}
.faq_video {
    text-align: center;
    padding: 20px;
}
.faq_video video {
    border-radius: 8px;
    box-shadow: 0 4px 20px rgba(0,0,0,0.4);
}
.faq_answer {
    max-width: 720px;
    margin: 0 auto;
    padding: 20px 20px 30px;
}
.faq_answer p {
    font-family: var(--FONT_3);
    color: white;
    font-size: 1.1em;
    line-height: 1.6;
}
.faq_links {
    max-width: 720px;
    margin: 0 auto;
    padding: 10px 20px 30px;
}
.faq_links h2 {
    font-family: var(--FONT_3);
    color: var(--LEEDZ_LIGHTGREEN);
    font-size: 1.3em;
    margin-bottom: 10px;
}
.faq_links ul {
    list-style: none;
    padding: 0;
}
.faq_links li {
    margin-bottom: 8px;
}
.faq_links a {
    color: var(--LEEDZ_GREEN);
    text-decoration: none;
    font-family: var(--FONT_3);
}
.faq_links a:hover {
    text-decoration: underline;
}
.faq_cta {
    text-align: center;
    padding: 30px 20px 50px;
    border-top: 1px solid var(--LEEDZ_MEDGRAY);
    max-width: 720px;
    margin: 0 auto;
}
.faq_cta h2 {
    font-family: var(--FONT_3);
    color: white;
    font-size: 1.4em;
}
.faq_cta p {
    font-family: var(--FONT_3);
    color: var(--LEEDZ_LIGHTGREEN);
    font-size: 1.1em;
    margin: 10px 0 20px;
}
.cta_button {
    display: inline-block;
    background-color: var(--LEEDZ_GREEN);
    color: var(--LEEDZ_BKG);
    font-family: var(--FONT_3);
    font-weight: 700;
    padding: 12px 30px;
    border-radius: 6px;
    text-decoration: none;
    font-size: 1.1em;
}
.cta_button:hover {
    background-color: var(--LEEDZ_DARKGREEN);
    color: white;
}

/* Responsive */
@media (max-width: 768px) {
    .faq_hero h1 { font-size: 1.4em; }
    .faq_video video { max-width: 100%; }
}
```

---

## SEO Meta Tags + Text Answers Per Page

### 1. faq-share-lead.html (share_friends.mp4)

**H1:** How do I share a booking lead with other vendors?

**Meta description:** Learn how to share overflow booking leads with other gig vendors on The Leedz. Forward a booking email, AI posts it to the marketplace, and other vendors buy it.

**Keywords:** share booking lead, share event lead with vendors, overflow lead sharing, gig vendor lead marketplace

**Text answer:**
On The Leedz, sharing a lead takes one email. Forward the booking conversation to share@theleedz.com. AI extracts the event details — date, location, trade, client info — and posts it to the marketplace. You set the price in the subject line. Other vendors in your trade and area see the lead and can buy the client contact through Square checkout. You can also share directly with friends from your dashboard — just build your friends list and your overflow goes to people you trust first.

**Related links:**
- faq-overflow-leads.html
- faq-send-leads-friends.html
- vendor-leads.html

---

### 2. faq-overflow-leads.html (share_airwolf.mp4)

**H1:** How do event vendors share overflow leads?

**Meta description:** Event vendors share overflow booking leads on The Leedz — a P2P marketplace. Forward a booking email, set your price, and let other vendors buy it.

**Keywords:** event vendor overflow leads, share overflow bookings, peer to peer lead sharing, gig economy lead marketplace

**Text answer:**
When you're booked on a date and another inquiry comes in, that lead doesn't have to die. The Leedz is a peer-to-peer marketplace where event vendors share overflow bookings with each other. Forward the booking email to share@theleedz.com and AI handles the rest — parsing the event details and posting to vendors in the same trade and area. The buyer pays through Square, you keep 88% of the sale price. No middlemen, no Thumbtack-style bidding wars.

**Related links:**
- faq-share-lead.html
- faq-booked-inquiry.html
- dj-leads.html

---

### 3. faq-booked-inquiry.html (share_deLa.mp4)

**H1:** What happens when you're booked and get another inquiry?

**Meta description:** Already booked? Turn overflow inquiries into revenue on The Leedz. Forward the booking email, set a price, and let another vendor buy the lead.

**Keywords:** double booked gig, overflow booking inquiry, what to do with extra bookings, turn down booking monetize

**Text answer:**
Every busy vendor knows the frustration — you're booked on a Saturday and three more inquiries come in for the same date. Normally those leads just die. On The Leedz, you forward the booking email to share@theleedz.com and it becomes a marketplace listing. Another vendor in your trade buys the client contact info. You get paid for overflow you were throwing away. The client still gets a vendor. Everyone wins.

**Related links:**
- faq-overflow-leads.html
- faq-share-lead.html
- wedding-vendor-leads.html

---

### 4. faq-send-leads-friends.html (share_jokersWild.mp4)

**H1:** How do gig vendors send leads to friends?

**Meta description:** Send overflow gig leads directly to friends on The Leedz. Build a friends list from your dashboard and share leads privately before broadcasting.

**Keywords:** send leads to friends, gig vendor friends list, private lead sharing, share gigs with friends

**Text answer:**
The Leedz dashboard lets you build a friends list — other vendors you trust. When you share a lead, you can send it to your friends first instead of broadcasting to the whole marketplace. Just add share=friends in the subject line when you email share@theleedz.com. If your friends pass, it goes to the broader marketplace. You can also mix — share to friends plus specific email addresses, or broadcast to everyone plus a few people you want to make sure see it.

**Related links:**
- faq-share-lead.html
- faq-booked-inquiry.html
- vendor-leads.html

---

### 5. faq-ai-marketing-video.html (claude_kieth.mp4)

**H1:** How to use AI to create marketing videos for small business

**Meta description:** See how The Leedz uses Claude AI and a custom skill to generate narrated marketing videos from screenshots — no video editor needed.

**Keywords:** AI marketing video small business, Claude AI video generator, automated marketing video, AI narrated slideshow, small business video tools

**Text answer:**
The Leedz uses a custom Claude skill to produce narrated marketing videos from screenshots. The workflow is simple: drop screenshots in an assets folder, write a short script (one line per slide), and Claude orchestrates TTS audio generation and FFmpeg video compositing into a finished 1080x1080 MP4 with background music. No video editor, no Adobe subscription. The whole pipeline runs locally with Python, OpenAI TTS, and FFmpeg. This video was made with that exact process.

**Related links:**
- faq-share-lead.html
- faq-overflow-leads.html
- vendor-leads.html

---

## JSON-LD Schema Templates

### VideoObject (one per page — swap values)

```json
{
  "@context": "https://schema.org",
  "@type": "VideoObject",
  "name": "{H1 QUESTION}",
  "description": "{TEXT ANSWER - first 2 sentences}",
  "thumbnailUrl": "https://theleedz.com/img/logo_white.png",
  "uploadDate": "2026-03-04T00:00:00-08:00",
  "contentUrl": "https://theleedz.com/vid/{VIDEO_FILE}",
  "embedUrl": "https://theleedz.com/{PAGE_SLUG}",
  "duration": "{ISO 8601 DURATION}",
  "publisher": {
    "@type": "Organization",
    "name": "The Leedz",
    "logo": {
      "@type": "ImageObject",
      "url": "https://theleedz.com/img/logo_white.png"
    }
  }
}
```

**Durations per video:**
| Video | Duration (approx) | ISO 8601 |
|-------|-------------------|----------|
| share_friends.mp4 | 26s | PT26S |
| share_airwolf.mp4 | 23s | PT23S |
| share_deLa.mp4 | 34s | PT34S |
| share_jokersWild.mp4 | 22s | PT22S |
| claude_kieth.mp4 | 25s | PT25S |

### FAQPage (one per page — swap values)

```json
{
  "@context": "https://schema.org",
  "@type": "FAQPage",
  "mainEntity": [{
    "@type": "Question",
    "name": "{H1 QUESTION}",
    "acceptedAnswer": {
      "@type": "Answer",
      "text": "{FULL TEXT ANSWER FROM SECTION ABOVE}"
    }
  }]
}
```

---

## Sitemap Updates

Add these entries to the existing `FRONT_3/sitemap.xml`:

```xml
<!-- Video FAQ pages -->
<url><loc>https://theleedz.com/faq-share-lead.html</loc><priority>0.7</priority><changefreq>monthly</changefreq></url>
<url><loc>https://theleedz.com/faq-overflow-leads.html</loc><priority>0.7</priority><changefreq>monthly</changefreq></url>
<url><loc>https://theleedz.com/faq-booked-inquiry.html</loc><priority>0.7</priority><changefreq>monthly</changefreq></url>
<url><loc>https://theleedz.com/faq-send-leads-friends.html</loc><priority>0.7</priority><changefreq>monthly</changefreq></url>
<url><loc>https://theleedz.com/faq-ai-marketing-video.html</loc><priority>0.7</priority><changefreq>monthly</changefreq></url>
```

### Optional: Video Sitemap

For Google Video Search, create `FRONT_3/video-sitemap.xml`:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"
        xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">
  <url>
    <loc>https://theleedz.com/faq-share-lead.html</loc>
    <video:video>
      <video:thumbnail_loc>https://theleedz.com/img/logo_white.png</video:thumbnail_loc>
      <video:title>How do I share a booking lead with other vendors?</video:title>
      <video:description>Learn how to share overflow booking leads on The Leedz marketplace.</video:description>
      <video:content_loc>https://theleedz.com/vid/share_friends.mp4</video:content_loc>
      <video:duration>26</video:duration>
    </video:video>
  </url>
  <url>
    <loc>https://theleedz.com/faq-overflow-leads.html</loc>
    <video:video>
      <video:thumbnail_loc>https://theleedz.com/img/logo_white.png</video:thumbnail_loc>
      <video:title>How do event vendors share overflow leads?</video:title>
      <video:description>Event vendors share overflow bookings on The Leedz P2P marketplace.</video:description>
      <video:content_loc>https://theleedz.com/vid/share_airwolf.mp4</video:content_loc>
      <video:duration>23</video:duration>
    </video:video>
  </url>
  <url>
    <loc>https://theleedz.com/faq-booked-inquiry.html</loc>
    <video:video>
      <video:thumbnail_loc>https://theleedz.com/img/logo_white.png</video:thumbnail_loc>
      <video:title>What happens when you're booked and get another inquiry?</video:title>
      <video:description>Turn overflow inquiries into revenue on The Leedz.</video:description>
      <video:content_loc>https://theleedz.com/vid/share_deLa.mp4</video:content_loc>
      <video:duration>34</video:duration>
    </video:video>
  </url>
  <url>
    <loc>https://theleedz.com/faq-send-leads-friends.html</loc>
    <video:video>
      <video:thumbnail_loc>https://theleedz.com/img/logo_white.png</video:thumbnail_loc>
      <video:title>How do gig vendors send leads to friends?</video:title>
      <video:description>Send overflow gig leads to your friends list on The Leedz.</video:description>
      <video:content_loc>https://theleedz.com/vid/share_jokersWild.mp4</video:content_loc>
      <video:duration>22</video:duration>
    </video:video>
  </url>
  <url>
    <loc>https://theleedz.com/faq-ai-marketing-video.html</loc>
    <video:video>
      <video:thumbnail_loc>https://theleedz.com/img/logo_white.png</video:thumbnail_loc>
      <video:title>How to use AI to create marketing videos for small business</video:title>
      <video:description>The Leedz uses Claude AI to generate narrated marketing videos from screenshots.</video:description>
      <video:content_loc>https://theleedz.com/vid/claude_kieth.mp4</video:content_loc>
      <video:duration>25</video:duration>
    </video:video>
  </url>
</urlset>
```

Reference it from `robots.txt`:
```
Sitemap: https://theleedz.com/video-sitemap.xml
```

---

## Deployment Steps

1. **Create video directory:**
   ```
   mkdir FRONT_3/vid
   ```

2. **Copy videos:**
   ```
   cp MARKETING/SLIDESHOW/VIDS/share_friends.mp4 FRONT_3/vid/
   cp MARKETING/SLIDESHOW/VIDS/share_airwolf.mp4 FRONT_3/vid/
   cp MARKETING/SLIDESHOW/VIDS/share_deLa.mp4 FRONT_3/vid/
   cp MARKETING/SLIDESHOW/VIDS/share_jokersWild.mp4 FRONT_3/vid/
   cp MARKETING/SLIDESHOW/VIDS/claude_kieth.mp4 FRONT_3/vid/
   ```

3. **Create CSS file:** `FRONT_3/css/faq-video.css` (styles defined above)

4. **Build first FAQ page:** `faq-share-lead.html` — get it perfect

5. **Duplicate for remaining 4 pages** — swap: meta tags, H1, video src, text answer, JSON-LD values, related links

6. **Update `sitemap.xml`** — add 5 FAQ page entries

7. **Create `video-sitemap.xml`** (optional but recommended)

8. **Update `robots.txt`** — add video sitemap reference

9. **Git push:**
   ```
   cd FRONT_3
   git add vid/ css/faq-video.css faq-*.html sitemap.xml video-sitemap.xml robots.txt
   git commit -m "Add 5 video FAQ pages for SEO"
   git push origin main
   ```

10. **Post-deploy:** Submit updated sitemap.xml AND video-sitemap.xml URLs to Google Search Console

---

## Internal Linking Strategy

Each FAQ page links to:
- 2 other FAQ pages (cross-link the video FAQ cluster)
- 1 existing SEO landing page (from Phase 1)
- The main site CTA (grow@theleedz.com)

Each existing SEO landing page should also get a link added pointing to 1-2 relevant FAQ pages. This creates a two-way link cluster between the landing pages and the video FAQ pages, boosting authority for both.

---

## Slideshow Generator Context

The videos were produced using the **leedz-slideshow-gen** Claude skill. If new videos need to be generated or existing ones re-done:

**Skill file:** `C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\SKILL\SKILL.md`

**File structure:**
```
C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\
  tts_config.json       ← voice/provider config (OpenAI gpt-4o-mini-tts)
  script.json           ← narration blocks (flat array: index, text, asset)
  tts_generate.py       ← TTS audio generator
  compose_video.py      ← FFmpeg video compositor
  assets\               ← screenshots per video (numbered: share_0.jpg, etc.)
  VIDS\                 ← final archived MP4s
```

**Workflow:**
1. Put numbered screenshots in `assets/`
2. Write `script.json` — one line per asset, matched by index
3. Configure `tts_config.json` — voice, speed, music, output filename
4. Run: `python tts_generate.py .` (generates audio_N.wav per line)
5. Run: `python compose_video.py .` (composites into output MP4)

**Current TTS config:** OpenAI gpt-4o-mini-tts, speed 1.3-1.4, WAV format, pydub volume boost

---

## New Claude Skill: leedz-video-seo

This skill complements `leedz-slideshow-gen`. While slideshow-gen produces the videos, video-seo produces the web pages that host them.

### Skill Definition

**File:** `C:\Users\Scott\Desktop\WKG\LEEDZ\MARKETING\SLIDESHOW\SKILL\VIDEO_SEO_SKILL.md`

```markdown
---
name: leedz-video-seo
description: >
  Generates SEO-optimized FAQ pages for The Leedz marketing videos.
  Takes a video file + target question, produces a complete HTML page
  with VideoObject + FAQPage JSON-LD, meta tags, and text answer.
  Use when the user mentions FAQ page, video SEO, video page, or host video.
compatibility:
  platforms: [claude-code]
---

# Leedz Video SEO Page Generator

You generate SEO-optimized FAQ pages that host marketing videos for theleedz.com.

## READ FIRST — EVERY TIME

Before ANY action, read these files:
1. `MARKETING\SLIDESHOW_SEO.md` — this implementation plan (video mapping, schemas, page template)
2. `FRONT_3\DOCS\SEO_PLAN.md` — site architecture, CSS variables, header/footer HTML
3. List `FRONT_3\vid\` to see deployed videos
4. List `FRONT_3\faq-*.html` to see existing FAQ pages

## Workflows

### 1. Generate FAQ Page for Existing Video
Trigger: "make a FAQ page for share_friends.mp4", "host this video"

1. Read SLIDESHOW_SEO.md for the video-to-question mapping
2. Read SEO_PLAN.md for header/footer HTML patterns
3. Generate the HTML page using the template from SLIDESHOW_SEO.md
4. Fill in: H1 question, video src, meta tags, text answer, JSON-LD schemas
5. Write to FRONT_3/{slug}.html
6. Update FRONT_3/sitemap.xml with new entry
7. Report the file path

### 2. Generate FAQ Page for New Video
Trigger: "we made a new video, make a page for it"

1. Ask for: video filename, target question, page slug
2. Write a 3-4 sentence text answer (short, punchy, vendor-to-vendor tone)
3. Generate JSON-LD with correct duration (probe video with ffprobe if available)
4. Generate the HTML page
5. Write to FRONT_3/{slug}.html
6. Update sitemap.xml and video-sitemap.xml

### 3. Batch Generate All FAQ Pages
Trigger: "build all the FAQ pages", "generate all video pages"

1. Read SLIDESHOW_SEO.md for full mapping
2. Generate all 5 pages
3. Generate faq-video.css
4. Update sitemap.xml
5. Create video-sitemap.xml
6. Report all created files

### 4. Update Existing FAQ Page
Trigger: "update the text answer on faq-share-lead.html"

1. Read the existing page
2. Apply changes
3. Save

## Rules

- DO NOT auto-deploy. Write files only. User deploys via git push.
- DO NOT change existing CSS files. Only create/edit faq-video.css.
- DO NOT alter existing SEO landing pages unless explicitly asked.
- Match the existing site visual style — dark navy, green accents, Lato font.
- Every page MUST have both VideoObject and FAQPage JSON-LD.
- Every page MUST have a text answer (Google can't index video alone).
- Keep text answers to 3-5 sentences. Vendor-to-vendor tone, not corporate.
- Internal links: every FAQ page links to 2 other FAQ pages + 1 landing page.
```

---

## Build Order Summary

1. Create `FRONT_3/vid/` directory, copy MP4s
2. Create `FRONT_3/css/faq-video.css`
3. Build `faq-share-lead.html` first — verify in browser
4. Duplicate for remaining 4 pages
5. Update `FRONT_3/sitemap.xml`
6. Create `FRONT_3/video-sitemap.xml`
7. Update `FRONT_3/robots.txt` (add video sitemap reference)
8. Add cross-links from existing landing pages to FAQ pages
9. Git push to deploy
10. Submit sitemaps to Google Search Console

---

## Constraints

- **No JavaScript frameworks.** Vanilla HTML/CSS only.
- **No new CSS variables.** Reuse globals.css palette.
- **Videos self-hosted on CDN** — no YouTube/Vimeo embeds (keeps users on-site, no third-party tracking).
- **Each page must work standalone** — no JS dependencies, no API calls.
- **Mobile-first** — video scales to container width, text readable on phone.
- **Match existing site style** exactly.
