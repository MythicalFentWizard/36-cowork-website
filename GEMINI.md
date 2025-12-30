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

 Design System Rules

  This document outlines the design system integration rules for the 36 Cowork Website project, facilitating the translation of Figma designs into the codebase.

  1. Token Definitions

  Location: static/css/style.css
  Format: CSS Custom Properties (Variables) defined in :root.

   * Colors: defined as --{role}-{color} (e.g., --accent-blue, --bg-dark).
   * Typography: Font families defined directly in body. Vazirmatn is the primary font for Persian text, with Inter as fallback.
   * Transformation: None. Tokens are used directly in CSS.

  Key Pattern:

   1 :root {
   2     --bg-dark: #f8fafc;
   3     --sidebar-bg: #ffffff;
   4     --accent-blue: #0ea5e9;
   5     --text-primary: #1e293b;
   6     --primary-color: #a77d54;
   7 }

  2. Component Library

  Location: templates/ directory.
  Architecture: Server-Side Rendered (SSR) Django Templates.
  Pattern:
   * Base Layout: templates/base.html defines the shell (sidebar, navigation, scripts).
   * Pages: Extend base.html (e.g., {% extends 'base.html' %}).
   * Components: Defined largely as HTML structures within page templates with specific CSS classes (e.g., .menu-item-card, .space-unit).

  Example Structure (Card Component):

   1 <article class="menu-item-card">
   2     <div class="card-image">...</div>
   3     <div class="card-content">
   4         <h3 class="item-title">{{ item.name }}</h3>
   5         <p class="item-desc">{{ item.description }}</p>
   6     </div>
   7 </article>

  3. Frameworks & Libraries

   * Core: Django 5.x (Python).
   * Frontend: Native HTML5, CSS3, Vanilla JavaScript.
   * Styling: Custom CSS (No frameworks like Bootstrap or Tailwind, though naming conventions mimic Tailwind colors).
   * Bundler: None. Static files are served directly by Django.

  4. Asset Management

   * Static Files: Stored in static/. Referenced via {% load static %} and {% static 'path' %}.
   * Media Files: User uploads (e.g., menu items, ID cards) stored in media/ and referenced via model fields ({{ item.image.url }}).
   * Optimization: Native loading="lazy" attribute on <img> tags.
   * CDN:
       * Fonts: Vazirmatn (via jsDelivr).
       * Icons: FontAwesome (via cdnjs).

  5. Icon System

   * Source: FontAwesome 6.4.0 (Free).
   * Usage: <i> tags with fa- classes.
   * Naming: Kebab-case matches FontAwesome standard (e.g., fa-mug-hot, fa-user).

  Example:
   1 <i class="fa-solid fa-mug-hot"></i>

  6. Styling Approach

   * Methodology: Global CSS with component-scoped classes. Naming often follows a loose BEM or functional pattern (e.g., .pos-item-card, .dashboard-header).
   * Global Styles: Single source of truth in static/css/style.css.
   * Responsiveness: Mobile-first approaches are not strictly enforced, but media queries (@media (max-width: 768px)) are used for adaptation.
   * Direction: Global Right-to-Left (RTL) support enabled via body { direction: rtl; }.

  7. Project Structure

  Organization: Django "App" based structure.

   * core/: Project configuration (settings.py, urls.py).
   * cafe/: Cafe-related logic (Menu, Orders, POS).
       * templates/cafe/: menu.html, pos.html, dashboard.html.
   * management/: Coworking space logic (Booking, Spaces, Users).
       * templates/management/: floor_plan (in home.html), book_space.html.
   * static/css/: Global stylesheets.

  Feature Pattern:
   1. Define Model (models.py).
   2. Define View (views.py).
   3. Define URL (urls.py).
   4. Create Template (templates/<app_name>/<feature>.html).
