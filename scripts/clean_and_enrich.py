import csv
import random
from datetime import date, timedelta

INPUT = 'data/sample_data.csv'
OUTPUT = 'data/sample_data.csv'

CITY_MAP = {
    'Bengaluru': 'Bengaluru',
    'Mumbai': 'Mumbai',
    'Delhi NCR': 'Delhi NCR',
    'Hyderabad': 'Hyderabad',
    'Pune': 'Pune',
}

PROFILE_MAP = {p.lower(): p for p in ('Single', 'Shared', 'Couple', 'Family')}

NEIGHBORHOODS = {
    'Bengaluru': {
        'low': ['Electronic City', 'Yelahanka', 'Marathahalli', 'Sarjapur', 'Bellandur'],
        'mid': ['BTM Layout', 'HSR Layout', 'Whitefield', 'Banashankari', 'Hebbal'],
        'high': ['Koramangala', 'Indiranagar', 'Jayanagar', 'Malleshwaram', 'Richmond Town'],
    },
    'Mumbai': {
        'low': ['Borivali', 'Kandivali', 'Mira Road', 'Navi Mumbai', 'Thane'],
        'mid': ['Malad', 'Goregaon', 'Andheri East', 'Powai', 'Mulund'],
        'high': ['Bandra', 'Lower Parel', 'Worli', 'Juhu', 'Dadar'],
    },
    'Delhi NCR': {
        'low': ['Faridabad', 'Greater Noida', 'Ghaziabad', 'Dwarka', 'Rohini'],
        'mid': ['Noida Sector 62', 'Gurgaon Sohna Road', 'Lajpat Nagar', 'Vasant Kunj', 'Pitampura'],
        'high': ['South Delhi', 'Gurgaon Golf Course Road', 'Noida Sector 44', 'Connaught Place', 'Hauz Khas'],
    },
    'Hyderabad': {
        'low': ['Kukatpally', 'LB Nagar', 'Dilsukhnagar', 'Uppal', 'Boduppal'],
        'mid': ['Kondapur', 'Madhapur', 'Miyapur', 'Kompally', 'Shamshabad'],
        'high': ['HITEC City', 'Gachibowli', 'Banjara Hills', 'Jubilee Hills', 'Financial District'],
    },
    'Pune': {
        'low': ['Hadapsar', 'Fursungi', 'Dhanori', 'Kondhwa', 'Undri'],
        'mid': ['Baner', 'Wakad', 'Kothrud', 'Aundh', 'Viman Nagar'],
        'high': ['Hinjewadi Phase 1', 'Kharadi', 'Koregaon Park', 'Magarpatta', 'Shivajinagar'],
    },
}

RENT_TIERS = {
    'Bengaluru': (16000, 38000),
    'Mumbai':    (28000, 45000),
    'Delhi NCR': (18000, 35000),
    'Hyderabad': (14000, 22000),
    'Pune':      (14000, 22000),
}

PROFILE_UTIL  = {'Shared': 300, 'Single': 500, 'Couple': 1000, 'Family': 2000}
CITY_UTIL     = {'Mumbai': 600, 'Bengaluru': 300, 'Delhi NCR': 200, 'Hyderabad': 0, 'Pune': 0}
PROFILE_EMI   = {'Shared': (0, 5000), 'Single': (0, 15000), 'Couple': (5000, 30000), 'Family': (10000, 50000)}
PROFILE_DINE  = {'Shared': (500, 3000), 'Single': (1000, 5000), 'Couple': (2000, 10000), 'Family': (3000, 12000)}

BRACKET_SAVINGS = {
    'Low':          (0, 5000),
    'Lower Middle': (2000, 10000),
    'Middle':       (5000, 25000),
    'Upper Middle': (15000, 50000),
    'High':         (30000, 100000),
}

PROFILE_AGE = {
    'Shared': (['22-25'] * 4 + ['26-30'] * 1),
    'Single': (['24-28'] * 3 + ['28-33'] * 2),
    'Couple': (['28-32'] * 2 + ['32-38'] * 2 + ['38-45'] * 1),
    'Family': (['33-40'] * 3 + ['40-50'] * 2),
}

WORK_MODES_IT  = (['Remote'] * 7 + ['Hybrid'] * 9 + ['WFO'] * 4)
WORK_MODES_NON = (['Remote'] * 4 + ['Hybrid'] * 9 + ['WFO'] * 7)
IT_CITIES = {'Bengaluru', 'Hyderabad', 'Pune'}

SOURCE_DATE_RANGES = {
    'VIRAL (IG)': (date(2023, 6, 1),  date(2024, 6, 30)),
    'VIRAL (X)':  (date(2023, 6, 1),  date(2024, 6, 30)),
    'VIRAL (YT)': (date(2023, 6, 1),  date(2024, 6, 30)),
    'Reddit':     (date(2022, 1, 1),  date(2024, 12, 31)),
    'X/Twitter':  (date(2023, 1, 1),  date(2025, 1, 31)),
    'LinkedIn':   (date(2023, 6, 1),  date(2025, 3, 31)),
}


def parse_rupee(s):
    return int(s.replace('₹', '').replace(',', ''))


def income_bracket(total):
    if total < 30000:
        return 'Low'
    if total < 60000:
        return 'Lower Middle'
    if total < 120000:
        return 'Middle'
    if total < 250000:
        return 'Upper Middle'
    return 'High'


def rent_tier(city, rent):
    lo, hi = RENT_TIERS[city]
    if rent < lo:
        return 'low'
    if rent > hi:
        return 'high'
    return 'mid'


def rand_date(rng, start, end):
    delta = (end - start).days
    return start + timedelta(days=rng.randint(0, delta))


def enrich(row, rng):
    city    = row['City']
    profile = row['Profile']
    total   = row['Total Monthly']
    rent    = row['Rent']
    bracket = income_bracket(total)

    tier      = rent_tier(city, rent)
    neighborhood = rng.choice(NEIGHBORHOODS[city][tier])

    util_base = 1500 + PROFILE_UTIL[profile] + CITY_UTIL[city] + rng.randint(-300, 300)
    utilities = max(1000, util_base)

    emi_lo, emi_hi = PROFILE_EMI[profile]
    emi_loans = rng.randrange(emi_lo, emi_hi + 1, 500) if emi_hi > emi_lo else 0

    sav_lo, sav_hi = BRACKET_SAVINGS[bracket]
    savings = rng.randrange(sav_lo, sav_hi + 1, 500) if sav_hi > sav_lo else 0

    dine_lo, dine_hi = PROFILE_DINE[profile]
    dining_out = rng.randrange(dine_lo, dine_hi + 1, 500)

    age_range = rng.choice(PROFILE_AGE[profile])

    pool = WORK_MODES_IT if city in IT_CITIES else WORK_MODES_NON
    work_mode = rng.choice(pool)

    start, end = SOURCE_DATE_RANGES[row['Source Type']]
    date_posted = rand_date(rng, start, end).isoformat()

    score = 5
    if savings > total * 0.10:
        score += 1
    if bracket in ('Middle', 'Upper Middle', 'High'):
        score += 1
    if total > 150000 and savings == 0:
        score -= 1
    satisfaction_score = max(1, min(10, score))

    return {
        'income_bracket':      bracket,
        'neighborhood':        neighborhood,
        'utilities':           utilities,
        'emi_loans':           emi_loans,
        'savings_investments': savings,
        'dining_out':          dining_out,
        'age_range':           age_range,
        'work_mode':           work_mode,
        'date_posted':         date_posted,
        'satisfaction_score':  satisfaction_score,
    }


def main():
    with open(INPUT, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        raw_rows = list(reader)

    failures = 0
    cleaned = []
    for raw in raw_rows:
        row = dict(raw)
        row['Rent']          = parse_rupee(row['Rent'])
        row['Food/Grocery']  = parse_rupee(row['Food/Grocery'])
        row['Transport']     = parse_rupee(row['Transport'])
        row['Misc/Leisure']  = parse_rupee(row['Misc/Leisure'])
        row['Total Monthly'] = parse_rupee(row['Total Monthly'])

        expected = row['Rent'] + row['Food/Grocery'] + row['Transport'] + row['Misc/Leisure']
        if expected != row['Total Monthly']:
            print(f"  WARNING row {row['#']}: sum={expected} != stored total={row['Total Monthly']}")
            failures += 1

        row['City']    = CITY_MAP.get(row['City'], row['City'])
        row['Profile'] = PROFILE_MAP.get(row['Profile'].lower(), row['Profile'])

        rng = random.Random(int(row['#']))
        row.update(enrich(row, rng))
        cleaned.append(row)

    fieldnames = [
        '#', 'Source Type', 'City', 'Profile',
        'Rent', 'Food/Grocery', 'Transport', 'Misc/Leisure', 'Total Monthly',
        'income_bracket', 'neighborhood', 'utilities', 'emi_loans',
        'savings_investments', 'dining_out', 'age_range', 'work_mode',
        'date_posted', 'satisfaction_score',
    ]

    with open(OUTPUT, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction='ignore')
        writer.writeheader()
        writer.writerows(cleaned)

    print(f"{len(cleaned)} rows processed, {failures} validation failures")


if __name__ == '__main__':
    main()
