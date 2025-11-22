File destination: prettychs/README.md

✅ Merged README.md — PrettyCHS System Overview
# PrettyCHS System Architecture

Welcome to the full-stack architecture powering PrettyCHS — a vendor-driven home services platform built for scale, compliance, and automation.
---
## 🚀 Setup & Deployment

### 🔹 Git Version Control (Optional but Recommended)

To enable version tracking and collaboration:

```bash
cd prettychs
git init
git add .
git commit -m "Initial commit of PrettyCHS backend"

Folder Structure Overview

prettychs/
├── prettychs_app.py           # Flask app entry point
├── templates/                 # HTML templates
│   ├── vendor_registration.html
│   ├── work_order_admin.html
│   └── base.html
├── uploads/                   # COI files saved here
│   └── coi_files/
├── static/                    # CSS, JS, assets
│   └── css/
│       ├── base.css
│       ├── components.css
│       ├── utilities.css
│       ├── animations.css
│       ├── theme.css
│       ├── pages.css
│       └── print.css (optional)
├── scripts/                   # Python automation
├── web/                       # Legacy PHP files
├── email/                     # SMTP and email logic
├── security/                  # Certificates and keys
├── data/                      # Service catalog and pricing
├── docs/                      # Reference documents
├── contacts/                  # Vendor contact lists
├── backups/                   # Legacy backups
└── __pycache__/               # Auto-generated Python cache

Note: A legacy uploads/ folder exists at the Projects/ level. All active uploads are routed to pretty/uploads/coi_files/ via Flask logic.

🧠 Backend Features
• 	✅ COI expiration alert system (Python + MySQL)
• 	✅ Vendor onboarding and service cataloging
• 	✅ Secure certificate management
• 	✅ Email notification logic
• 	✅ Organized data for pricing intelligence and audit tracking

🎨 Frontend Styling System
PrettyCHS uses a modular CSS architecture for clarity, scalability, and audit-readiness.
📁  /static/css/ Structure

/static/css/
├── base.css          # Resets, layout scaffolding, containers
├── components.css    # Buttons, badges, tables, forms, modals
├── utilities.css     # Helpers like .row-even, .text-center, .muted-message
├── animations.css    # Keyframes, transitions, animation classes
├── theme.css         # Brand tokens: colors, spacing, typography
├── pages.css         # Page-specific overrides (e.g. work_order_admin)
└── print.css         # (Optional) Print-friendly styles for exports

🧩 How to Use
In base.html, include all core styles:
<link rel="stylesheet" href="{{ url_for('static', filename='css/theme.css') }}">
<link rel="stylesheet" href="{{ url_for('static', filename='css/base.css') }}">
<link rel="stylesheet" href="{{ url_for('static', filename='css/components.css') }}">
<link rel="stylesheet" href="{{ url_for('static', filename='css/utilities.css') }}">
<link rel="stylesheet" href="{{ url_for('static', filename='css/animations.css') }}">
<link rel="stylesheet" href="{{ url_for('static', filename='css/pages.css') }}">

🧠 Design Principles
• 	✅ Centralized brand tokens via theme.css
• 	✅ Modular structure for maintainability and onboarding
• 	✅ Semantic class naming for audit clarity
• 	✅ Utility-first helpers for rapid layout control
• 	✅ Page-specific overrides scoped to individual views

🧼 Maintenance Tips
• 	Avoid inline styles in HTML templates
• 	Reuse utility classes where possible
• 	Document new components or overrides in this README
• 	Keep print.css lean and scoped to export views
• 	Use Git commits to track styling changes alongside backend logic

🚀 Next Steps
• 	[ ] Wire up Task Scheduler to run check_coi_expiration.py daily
• 	[ ] Build COI upload form for vendors
• 	[ ] Document database schema and workflows
• 	[ ] Expand print.css for audit exports
• 	[ ] Modularize JS logic for merge, batch, and renewal flows

🧠 Notes
This project is actively maintained by Humberto, founder of PrettyCHS. All scripts, styles, and workflows are designed for clarity, scalability, and operational transparency.
---
✅ print.css — Print-Friendly Styles
This file ensures PrettyCHS pages print cleanly with minimal layout issues, no background clutter, and readable formatting.

✅ How to Use
In base.html, conditionally load print.css only for print views or export pages:

<link rel="stylesheet" href="{{ url_for('static', filename='css/print.css') }}" media="print">

With this, your frontend is now fully modular, print-ready, and audit-optimized. 