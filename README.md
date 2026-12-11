# PR.FORM Instagram

Builds the feed carousels for PR.FORM (@pr.formtriathlon) in the house style of prformcoaching.com.

## Layout

- `build.py`: renders one post folder to 1080 x 1350 JPEG slides.
- `assets/fonts`: Jost 400, 600 and 800 (SIL Open Font License).
- `assets/logo-white.png`, `assets/logo-navy.png`: the PR.FORM wordmark.
- `assets/photos`: Kenneth's own Lanzarote photos, cropped for the templates.
- `posts/<date>-<slug>/post.json`: the slide text for one post.
- `posts/<date>-<slug>/caption.txt`: its caption.
- `posts/<date>-<slug>/slides/`: the rendered images.

## Make a post

1. Copy an existing folder under `posts/` and rename it `<YYYY-MM-DD>-<slug>`.
2. Edit `post.json`. Slide types are `cover` (photo, eyebrow, headline, sub, word), `body` (number, headline, text, footer) and `close` (headline, pill, text, word).
3. Run `python3 build.py posts/<folder>`.
4. Check every slide by eye before it goes anywhere.

Keep body headlines to three lines at most and body text to two sentences, or the slide overflows.

## Rules

- Nothing here is published automatically. Kenneth approves each post.
- This repository is public, so finished slides have a web address Instagram can fetch. Put nothing here that should not be seen: no prices that are not on the site, no personal or company details, no unreleased plans.
- Photos are Kenneth's own. Credit the photographer in the caption.
