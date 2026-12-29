# Game Asset Production Blueprint Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add a reusable blueprint for producing a game's visual and sound assets.

**Architecture:** Data only. The existing build validates the YAML and renders `dist/`; no script changes.

**Tech Stack:** YAML, `scripts/build.py`, pytest via uv.

**Spec:** docs/superpowers/specs/2026-12-29-game-asset-blueprint-design.md

## Global Constraints

- Status `draft`; no project's `status` changes; only catalog repos are cited.
- Generic: no named game or company. Untested parts are stated as untested.

## Review Focus

- Every step input is a blueprint input or another step's output, and every blueprint output is produced.
- The missing `game-art-editor` shows as a gap, not as an error.
- With sound or the 3D route left out, the remaining steps still connect.

## Task 1: Roles, tags and blueprint

**Files:** create `data/blueprints/game-asset-production.yaml`; modify `data/capabilities.yaml`, `data/projects/media.yaml` (Blender), `data/projects/audio.yaml` (Earshot), `data/blueprints/local-media-studio.yaml` (`related`); regenerate `dist/`.

- [x] Add roles `game-art-editor`, `3d-editor`, `sound-effects`; tag Blender and Earshot.
- [x] Write the blueprint from the spec's flow, roles, variants and risks.
- [x] `uv run scripts/build.py` exits 0 with no warnings; check the step connections by script; full test suite passes.
