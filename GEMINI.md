# Coworking Space & Cafe Management System (36-cowork-website)

**Context & Implementation Guide**

This document serves as the primary context for the **Coworking Space & Cafe Management System**. All development must strictly adhere to the roadmap and architectural decisions outlined in the **Comprehensive Project Plan**.

## Project Overview

**Goal:** Build a secure, scalable, and production-ready management system for a coworking space and cafe.
**Tech Stack:**
*   **Backend:** Django 5.0+ (Python)
*   **Database:** PostgreSQL (Production) / SQLite (Development)
*   **Dependency Management:** `uv`
*   **Frontend:** Django Templates, CSS Grid (Floor Plan), Vazirmatn Font (RTL Cafe interface).
*   **Key Libraries:** `pillow`, `psycopg2-binary`, `python-dotenv`, `qrcode[pil]`.

## Implementation Phases (Roadmap)

### Phase 1: Project Initialization & Core Configuration (Completed/In-Progress)
*   **Setup:** `uv` init, virtualenv, core dependencies installed.
*   **Structure:** Standard Django project `core` with a **single app** named `management` for both Coworking and Cafe logic (to simplify foreign keys).
*   **Settings:**
    *   `TIME_ZONE = 'Asia/Tehran'`
    *   `USE_TZ = True`
    *   Static/Media roots configured.

### Phase 2: Space & Booking Backend (Next Priority)
**Goal:** Relational database as the "source of truth".
*   **Models (`management/models.py`):**
    *   `PricingPlan`: Decoupled pricing (daily/weekly/monthly/hourly rates).
    *   `Space`: Represents inventory. Includes `zone` choices and **CSS Grid coordinates** (`grid_row`, `grid_col`, etc.).
    *   `UserProfile`: Extends User with phone, national ID image.
    *   `Booking`: Central ledger. Validates zone logic (e.g., "Long Table = Daily only").

### Phase 3: The Interactive Floor Plan (Frontend)
**Goal:** Pure CSS Grid visual map.
*   **HTML:** Loop through spaces, dynamic classes for status (`.reserved`, `.available`).
*   **CSS:** 12x12 grid system. Position elements using inline styles from DB coordinates.
*   **Optimization:** `select_related` in views to minimize DB hits.

### Phase 4: Reservation Logic
**Goal:** Strict availability checking.
*   **Utility:** `check_availability(space, start, end)` to detect overlaps.
*   **Flow:** Validate Auth -> Parse Dates -> Check Availability -> Save (Unpaid).

### Phase 5: The Cafe Module (Backend)
**Goal:** Room service & billing.
*   **Models:** `CafeOrder` (Member/Guest), `OrderItem` (Snapshot price), `MenuCategory`, `MenuItem`.

### Phase 6: Cafe Frontend (Persian/RTL)
**Goal:** Mobile-first, RTL interface.
*   **Context Logic:** Detect active booking to offer "Room Service" (Deliver to Desk D-05) vs "Pickup".

### Phase 7: Operations Dashboards
**Goal:** Staff tools.
*   **Barista:** Order queue with status updates.
*   **Reception:** Atomic checkout (Sum Booking + Sum Cafe Orders).

### Phase 8: Final Polish
*   QR Code generation for tables.
*   Deployment configuration.

## Development Conventions

1.  **Dependency Management:** ALWAYS use `uv add <package>` and commit `uv.lock`.
2.  **App Structure:** Do not create separate apps for cafe/booking. Keep everything in `management` to handle cross-module relationships easily.
3.  **Code Style:**
    *   Use `DecimalField` for currency (0 decimals).
    *   Use `grid_` prefix for spatial coordinates in models.
4.  **Visuals:** The floor plan must be generated via CSS Grid, not an HTML image map or Canvas, for responsiveness and performance.

## Usage

When working on this project, reference the **current phase** in the `Comprehensive Project Plan.md` to determine the immediate tasks.