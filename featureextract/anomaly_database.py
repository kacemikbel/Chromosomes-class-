# anomaly_database.py

# List of known numerical chromosome anomalies
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import config

NUMERICAL_ANOMALIES = [
    {
        'name': 'Normal Male',
        'description': '46 chromosomes, XY',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 1 and counts.get('Y', 0) == 1 and sum(counts.values()) == 46
    },
    {
        'name': 'Normal Female',
        'description': '46 chromosomes, XX',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 2 and counts.get('Y', 0) == 0 and sum(counts.values()) == 46
    },
    {
        'name': 'Trisomy 21 (Down syndrome)',
        'description': '47 chromosomes, 3×21',
        'criteria': lambda counts: counts.get('21', 0) == 3 and sum(counts.values()) == 47
    },
    {
        'name': 'Trisomy 18 (Edwards syndrome)',
        'description': '47 chromosomes, 3×18',
        'criteria': lambda counts: counts.get('18', 0) == 3 and sum(counts.values()) == 47
    },
    {
        'name': 'Trisomy 13 (Patau syndrome)',
        'description': '47 chromosomes, 3×13',
        'criteria': lambda counts: counts.get('13', 0) == 3 and sum(counts.values()) == 47
    },
    {
        'name': 'Turner syndrome',
        'description': '45 chromosomes, X (female with only one X)',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 1 and counts.get('Y', 0) == 0 and sum(counts.values()) == 45
    },
    {
        'name': 'Klinefelter syndrome',
        'description': '47 chromosomes, XXY (male with extra X)',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 2 and counts.get('Y', 0) == 1 and sum(counts.values()) == 47
    },
    {
        'name': 'Triple X syndrome',
        'description': '47 chromosomes, XXX (female with extra X)',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 3 and counts.get('Y', 0) == 0 and sum(counts.values()) == 47
    },
    {
        'name': 'XYY syndrome',
        'description': '47 chromosomes, XYY (male with extra Y)',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 1 and counts.get('Y', 0) == 2 and sum(counts.values()) == 47
    },
    {
        'name': 'Tetrasomy X',
        'description': '48 chromosomes, XXXX',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 4 and counts.get('Y', 0) == 0 and sum(counts.values()) == 48
    },
    {
        'name': 'XXYY syndrome',
        'description': '48 chromosomes, XXYY',
        'criteria': lambda counts: all(counts.get(str(i), 0) == 2 for i in range(1, 23)) and counts.get('X', 0) == 2 and counts.get('Y', 0) == 2 and sum(counts.values()) == 48
    },
    # Add more as needed
]

def check_numerical_anomalies(counts):
    """
    Given a dict of chromosome counts, return a list of matching known numerical anomalies.
    If none match, return an empty list.
    """
    matches = []
    for anomaly in NUMERICAL_ANOMALIES:
        try:
            if anomaly['criteria'](counts):
                matches.append({'name': anomaly['name'], 'description': anomaly['description']})
        except Exception:
            continue
    return matches 