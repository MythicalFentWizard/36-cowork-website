
## **Phase 1: Project Initialization & Core Configuration (uv Edition)**

**Goal:** Establish a secure, scalable, and production-ready Django environment using uv for modern, high-performance dependency management.

1. **Environment & Dependency Setup**  
   * **Directory Structure & Isolation:**  
     * **Root Creation:** Create the project root mkdir coworking\_space && cd coworking\_space.  
     * **Project Initialization:** Run uv init in the root directory. This creates a pyproject.toml file (the modern standard for Python packaging) and a .python-version file.  
     * **Virtual Environment:** Run uv venv. This creates a localized virtual environment in .venv (much faster than standard python venv).  
     * **Activation:**  
       * Mac/Linux: source .venv/bin/activate  
       * Windows: .venv\\Scripts\\activate  
       * *Verification:* Ensure your terminal prompt shows (coworking-space) or similar.  
   * **Package Management (uv add):**  
     * Run the following command to install all core libraries and lock them to your project:  
       uv add "django\>=5.0" "pillow\>=10.0" psycopg2-binary python-dotenv "qrcode\[pil\]"

     * **Package Breakdown:**  
       * django: The web framework.  
       * pillow: Required for ImageField (User IDs, Menu Photos).  
       * psycopg2-binary: Database adapter for PostgreSQL.  
       * python-dotenv: Loads secrets from .env.  
       * qrcode\[pil\]: Generates QR codes for tables.  
   * **Configuration Files & Security:**  
     * **.gitignore:** Create this file to exclude build artifacts. Must include: .venv/, \_\_pycache\_\_/, \*.pyc, .env, db.sqlite3, media/, and .uv/ (if present).  
     * **.env:** Create a file named .env in the root. Add SECRET\_KEY=... and DEBUG=True.  
2. **Django Scaffolding & Settings**  
   * **Project Initialization:**  
     * Run django-admin startproject core . (The dot creates manage.py in the root).  
     * Run python manage.py startapp management. We use a single app management for both Coworking and Cafe logic to simplify foreign key relationships.  
   * **Settings Configuration (core/settings.py):**  
     * **Apps:** Add 'management' to INSTALLED\_APPS.  
     * **Localization:** LANGUAGE\_CODE \= 'en-us', TIME\_ZONE \= 'Asia/Tehran', USE\_TZ \= True.  
     * **Static & Media:** Configure STATIC\_URL, STATICFILES\_DIRS, MEDIA\_URL, and MEDIA\_ROOT.

## **Phase 2: Space & Booking Backend (The Foundation)**

**Goal:** Architect a strict, relational database schema that acts as the "source of truth," enforcing business rules at the data level.

1. **Models Implementation (management/models.py)**  
   * **PricingPlan Model:** Decouples price from physical inventory. Fields: name, daily\_rate, weekly\_rate, monthly\_rate, hourly\_rate (DecimalField, 0 decimals), is\_active.  
   * **Space Model:** Represents physical inventory.  
     * zone: Choices (CLASSROOM, LONG\_TABLE, MONTHLY, PRIVATE\_ROOM).  
     * pricing\_plan: ForeignKey.  
     * **Grid Coordinates:** grid\_row, grid\_col, grid\_row\_span, grid\_col\_span mapping DB objects to CSS Grid.  
   * **UserProfile Model:** Extends User. Fields: phone\_number, national\_id\_image, is\_verified.  
   * **Booking Model:** The central ledger.  
     * Fields: user, space, start\_time, end\_time, status, is\_paid.  
     * **Validation:** Use clean() to enforce Zone logic (e.g., Long Table \= Daily only).  
2. **Admin & Data Entry Strategy**  
   * Use @admin.register. Add list\_filter for zones and search\_fields for users.  
   * Seed PricingPlan objects first, then Space objects.

## **Phase 3: The Interactive Floor Plan (Frontend)**

**Goal:** Construct a responsive visual map using pure CSS Grid, avoiding heavy images.

1. **HTML Structure (templates/home.html)**  
   * Container: \<div class="floor-plan-grid"\>.  
   * Loop: {% for space in spaces %} renders a div with dynamic classes (.reserved, .available) and data attributes (data-id, data-price).  
2. **CSS Grid Logic (static/css/style.css)**  
   * **Grid Definition:** 12x12 grid using grid-template-columns: repeat(12, 1fr);.  
   * **Positioning:** Inline styles grid-column: {{ s.grid\_col }} / span {{ s.grid\_col\_span }};.  
   * **Responsiveness:** Use @media (max-width: 768px) to switch to display: flex and stack zones vertically.  
3. **View Logic (management/views.py)**  
   * Use select\_related for performance.  
   * Annotate spaces with current\_status (reserved/available) based on active bookings.

## **Phase 4: Reservation Logic**

**Goal:** Implement strict availability checking and booking flow.

1. **Availability Utility (management/utils.py)**  
   * check\_availability(space, start, end): Returns False if any existing booking overlaps (Start \< Exist\_End AND End \> Exist\_Start).  
2. **Booking Endpoint**  
   * **Forms:** BookingForm with date/time inputs.  
   * **View:** Validate Auth \-\> Parse Dates \-\> Check Availability \-\> Save Booking (is\_paid=False).  
3. **Frontend Interactivity**  
   * **Hover:** Show Tooltip with info.  
   * **Click:** Open Modal with Booking Form.

## **Phase 5: The Cafe Module (Backend)**

**Goal:** Integrate "Room Service" ordering with "Pay on Exit" billing.

1. **Cafe Models**  
   * **CafeOrder:** Dual identity (Member via ForeignKey, Guest via guest\_name). Tracks status (PENDING, PREPARING, DELIVERED) and is\_paid.  
   * **OrderItem:** Links Order to Menu Item, snapshots price.  
2. **Menu Logic**  
   * **MenuCategory:** order field for sorting.  
   * **MenuItem:** is\_available toggle for stock management.

## **Phase 6: The Cafe Frontend (Persian/RTL)**

**Goal:** Mobile-first, RTL interface using Vazirmatn font.

1. **Templates (templates/cafe/)**  
   * Base: \<html dir="rtl" lang="fa"\>.  
   * Menu: Sticky category bar, Grid of product cards.  
2. **Smart Context Logic**  
   * Detect active booking. If yes, Context \= "Desk D-05" (Room Service). If no, Context \= "Pickup".

## **Phase 7: Operations Dashboards**

**Goal:** Staff tools for kitchen and reception.

1. **Barista Dashboard (/cafe/dashboard)**  
   * List pending orders. Auto-refresh (Polling/HTMX).  
   * Actions: "Start", "Done".  
2. **Reception Dashboard (/staff/checkout)**  
   * Search User.  
   * **Bill Calculator:** Sum(Unpaid Bookings) \+ Sum(Unpaid Orders).  
   * **Checkout:** Atomic transaction sets is\_paid=True for all.

## **Phase 8: Final Polish & Deployment**

1. **Permissions:** Group-based access (Baristas, Managers).  
2. **QR Codes:** python manage.py generate\_qrs script to create table-specific ordering links.  
3. **Deployment:** DEBUG=False, ALLOWED\_HOSTS, Gunicorn \+ Nginx.