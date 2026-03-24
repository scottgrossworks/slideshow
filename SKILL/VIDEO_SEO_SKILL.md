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
7. Update FRONT_3/video-sitemap.xml with new entry
8. Report the file path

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
- Use https://www.theleedz.com/ (with www) in all canonical URLs and sitemap entries — matches existing site pattern.
- Header uses semantic <header>/<nav>/<main>/<footer> wrappers.
- CSS: globals.css + faq-video.css only (no landing.css on FAQ pages).
