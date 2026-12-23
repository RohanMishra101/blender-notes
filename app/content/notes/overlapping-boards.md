---
title: Overlapping boards and flickering
phase: 1
date: 2026-12-23
tags: z-fighting, overlap, crate
summary: Push ends inside the other board and never line two surfaces up exactly.
---

## The idea
When two boards meet, one should go into the other. There are two ways to get it wrong:

- **It sticks out.** The end of one board shows through the other side.
- **It lines up exactly.** Two faces sit in the same place and flicker in the game. This is called z-fighting.

## How to do it
1. Push the end of the board well inside the other one.
2. Keep its sides at least 2 to 3 mm in from the other board's surface.
3. Turn on X-ray with `Alt+Z` and look along the joint.
4. Orbit around and check the inner side too. That is where it is easy to miss.

## What went wrong on the crate
Some posts were 1 to 4 mm deeper than the rails, so their ends stuck out on the inside. Moving their inner faces a few millimeters into the rail fixed it.

Another post was almost exactly level with the back of its rail. Making it slightly thinner, with `S`, `Y`, `0.85`, tucked it in on both sides.
