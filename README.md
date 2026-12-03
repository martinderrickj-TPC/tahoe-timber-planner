# Tahoe Permit Planner

A working demo from [Tahoe Wood](https://tahoewood.org). You lay out an ADU, workforce unit, workshop or shed built from nail-laminated timber (NLT) panels made locally from Tahoe forest-thinning wood on a 4-ft plywood module. The planner then:

- checks what a Lake Tahoe lot allows (TRPA coverage, California ADU size and height)
- screens the roof for ASCE 7-22 snow loads
- lists every panel
- shows a tiered price guide (timber kit, weathertight shell, move-in ready)
- lists the Tahoe-specific savings that apply to the lot

The public version includes seven example lots, existing parcels from TRPA's parcel service, with addresses and parcel numbers left out, plus a live address search that asks TRPA one search at a time.

The rules, snow loads, panel depths and prices are illustrative placeholders for discussion. They are not code determinations, engineering or quotes.

It's a single static page (`index.html`) that loads three.js from cdnjs/jsDelivr and fonts from Google Fonts.

Also included: `nlt.html` ("Cost modeling"), an NLT producer calculator for mills and panel shops. It covers cost per panel, margin, breakeven and volume, based on Tahoe Wood's draft NLT financials with lumber counted for the whole panel.

Also included: `process.html` ("About NLT"), an interactive 3D walkthrough of building one 2×10 ft NLT panel, from lumber, moisture check and jig through nailing, trimming and installation.

Also included: `designs.html` ("Designs & partners"), concepts from designers working with NLT in the Tahoe region, credited to each designer. Some open in the planner as sized presets (`?design=` plus a key).
