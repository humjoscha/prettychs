# PrettyCHS

PrettyCHS is a scalable, audit‑ready home service marketplace designed for clarity, compliance, and resilience.

---

## 🚀 Features
- Vendor & Client Registration with audit‑ready forms
- Document upload, renewal tracking, and COI reminders
- Admin dashboards with CSV/PDF export
- Automated email alerts and SLA monitoring
- Secure privilege propagation (least‑privilege design)

---
prettychs/ ├── app/                # Core application │   ├── db.py           # Database setup │   ├── models.py       # ORM models │   ├── prettychs_app.py# Blueprints & routes │   ├── utils.py        # Helper functions │   └── vendor.py       # Vendor logic ├── jobs/               # Background tasks ├── config/             # Environment configs ├── scripts/            # Utilities (e.g. email_utils.py) ├── run.py              # Entry point └── app_factory.py      # App factory

---

## ⚙️ Setup
1. Clone the repo:
   ```bash
   git clone <repo-url>
   cd prettychs

2. 	Create a virtual environment:
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Mac/Linux

3. 	Install dependencies:
pip install -r requirements.txt

4. 	Run the app:
python run.py

🧪 Development
• 	Lint imports only:
python -m pylint prettychs --disable=all --enable=import-error
• 	Full lint check:
python -m pylint prettychs

📌 Sprint Checklist
• 	[x] Fix import errors (done ✅)
• 	[ ] Complete form testing (Vendor Registration, County dropdown, Service sorting, Document linkage)
• 	[ ] Write onboarding documentation
• 	[ ] Validate audit‑ready folder structure
• 	[ ] Deploy with secure privilege propagation

---

### 4. Save and Commit
Once you paste the content:
```cmd
git add README.md
git commit -m "Add README.md with project overview and setup instructions"

