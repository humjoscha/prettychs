def is_duplicate(new_vendor, existing_vendor):
    # Match on company name and email
    return (
        new_vendor.get("company_name", "").strip().lower() == existing_vendor.get("company_name", "").strip().lower()
        and new_vendor.get("email", "").strip().lower() == existing_vendor.get("email", "").strip().lower()
    )

def calculate_onboarding_score(v):
    score = 0
    if getattr(v, 'coi_uploaded', False):
        score += 30
    if getattr(v, 'email', None):
        score += 20
    if getattr(v, 'phone', None):
        score += 20
    if getattr(v, 'contact_name', None):
        score += 10
    if getattr(v, 'created_at', None):
        score += 20
    return score


def find_merge_candidates(v, vendors):
    candidates = []
    for other in vendors:
        if other.id == v.id:
            continue
        if (
            v.batch_id == other.batch_id and (
                v.company_name.lower() == other.company_name.lower() or
                v.email == other.email or
                v.phone == other.phone
            )
        ):
            candidates.append(other)
    return candidates