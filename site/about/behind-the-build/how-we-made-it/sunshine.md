---
layout: behind-the-build
title: "Sunshine — Making light out of numbers"
description: "How a century of sunshine observations became 117 illuminated annual signatures."
permalink: /about/behind-the-build/how-we-made-it/sunshine/
collection_label: How we made it
article_number: "07"
last_reviewed: 2026-11-28
social_image: /assets/gallery/sunshine/gallery.jpg
---

## The idea

After Interwoven, I wanted to make another piece of data art. This time, rather than a football season, the subject was something rather closer to home: sunshine in East Anglia.

We had a large historical dataset, but a conventional heatmap wasn't quite what I had in mind. Could we create something that looked intriguing from across a gallery, yet made sense when you stood closer?

<figure class="gallery-inline"><img src="{{ '/assets/gallery/sunshine/gallery.jpg' | relative_url }}" width="1600" height="900" alt="Sunshine displayed in a simulated charcoal gallery."><figcaption>The artwork in its virtual gallery.</figcaption></figure>

## The challenge

The first experiments used threads, dots and spirals. The problem with sizing everything by actual sunshine hours was that summer inevitably dominated.

January and July are not directly comparable in that way. We wanted to show how unusual a month was for its own time of year.

The answer was a fixed, season-matched reference: the 1991–2020 climatological normal. Every January is compared with the same January normal, every February with the same February normal, and so on.

The title changed, too. We started with Daylight, but the Met Office measures sunshine duration, not the length of the day.

## Finding the form

The spirals gradually became circles. Each complete year has twelve monthly glass spheres, a fixed annual reference circle, an actual annual circle and two rings marking the extremes of its monthly relative sunshine.

Sphere area shows actual monthly hours. The shape shows relative deviation, and the glass becomes more luminous as sunshine increases relative to normal. A large dull sphere and a small bright sphere can tell very different stories.

We moved from gold and bronze to smoky grey, ivory and finally a pale lemon-yellow. A diffuse background wash draws attention to the six sunniest complete years without changing the marks themselves. The explanatory key sits on the left, where the viewer starts their journey.

<figure class="gallery-inline"><a href="{{ '/assets/gallery/sunshine/artwork.png' | relative_url }}"><img src="{{ '/assets/gallery/sunshine/artwork.png' | relative_url }}" width="7200" height="4000" loading="lazy" alt="The full data artwork with the integrated key and annual signatures."></a><figcaption>The full canvas. Select to inspect the details.</figcaption></figure>

## Under the bonnet

Python calculates the geometry from the monthly dataset. Annual-circle area is proportional to the sum of monthly hours. Radial offsets are proportional to the percentage-point departure from monthly normal. Sphere area is proportional to actual monthly hours, with a separate relative-sunshine calculation controlling the glass effect.

Pillow and NumPy draw the background, reference rings, fine connections and spherical highlights. The video uses the original artwork, with a continuous camera path through a simulated gallery. FFmpeg encodes 600 frames into a silent, 20-second film at 30 frames per second.

<figure class="gallery-inline"><video class="gallery-video" controls playsinline loop preload="metadata" width="1600" height="900" poster="{{ '/assets/gallery/sunshine/gallery.jpg' | relative_url }}" aria-label="Sunshine gallery walkthrough"><source src="{{ '/assets/gallery/sunshine/walkthrough.mp4' | relative_url }}" type="video/mp4"><a href="{{ '/assets/gallery/sunshine/walkthrough.mp4' | relative_url }}">Watch the film</a></video><figcaption>The artwork remains fixed; only the camera moves.</figcaption></figure>

For the interactive edition, JavaScript recreates the same geometry with browser-rendered materials. Select a year, inspect a month or compare two annual signatures. The detailed view provides the underlying numbers without asking the original artwork to become a dashboard.

## What we learnt

Getting the data right matters as much as the aesthetics. We independently checked all 1,402 monthly values against the official Met Office series in GitHub: no missing observations or differences. The original artwork was transferred in verified binary parts, and the film was rendered directly in GitHub Actions, avoiding the need to transfer a large MP4 through chat.

We also learnt that the key should explain the artwork, not compete with it. The luminous examples were toned down until the actual years became the focus.

## Try it yourself

Visit [Sunshine in The Gallery]({{ '/gallery/sunshine/' | relative_url }}) or [explore the interactive edition]({{ '/gallery/sunshine/explore/' | relative_url }}).

For the curious: [working data](https://github.com/adamgreen1708/chart-templates/blob/main/archive/projects/2026-11-sunshine/daylight_monthly.csv), [artwork renderer](https://github.com/adamgreen1708/chart-templates/blob/main/archive/projects/2026-11-sunshine/render_sunshine_v18.py), [source verification](https://github.com/adamgreen1708/chart-templates/blob/main/archive/projects/2026-11-sunshine/official_reconciliation_verified.json).

## TL;DR

One dataset, three ways to experience it. Art from a distance, data up close.
