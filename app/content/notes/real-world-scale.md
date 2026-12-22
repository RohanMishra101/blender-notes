---
title: Real-world scale
phase: 1
date: 2026-12-22
tags: units, apply transforms, size, dimensions
summary: Set the size first, apply the scale, then add detail.
---

## The idea
One Blender unit is one meter. If the size is right from the start, bevels, modifiers and the game engine all behave as expected.

## How to do it
1. In Scene Properties, open Units and check Metric with a Unit Scale of 1.0.
2. Keep a 1.8 m human dummy in the file to compare against.
3. Press `N` and read Dimensions on the Item tab.
4. After scaling in Object Mode, press `Ctrl+A` and choose Scale. It should read 1, 1, 1.

## Why applying scale matters
A bevel follows the object's scale. If a crate is stretched to twice its width, its bevels come out stretched too.

## Exception
Order Up! uses 1 unit for about 13.5 cm, so a 16 cm bun is about 1.2 units wide. Match the game's placeholders there.
