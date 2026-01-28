"""
indi_mis.py - Per-soldier filtering

Creates individual mission lists for each soldier.
"""

import re


def indi_mis(all_mahzor, grosse_liste):
    """
    Create individual mission availability lists for each soldier.

    Args:
        all_mahzor: List of all soldier identifiers
        grosse_liste: Master list of mission-soldier combinations

    Returns:
        indi_hapash: Dictionary mapping soldier IDs to their available missions
    """
    indi_hapash = {}

    for key in all_mahzor:
        pattern = re.compile(f'.*{key}')
        indi_hapash[key] = list(filter(pattern.match, grosse_liste))

    return indi_hapash
