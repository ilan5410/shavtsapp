"""
get_unavailable.py - Constraint processing

Processes soldier unavailabilities and removes corresponding
mission-soldier combinations from the grosse_liste.
"""

import random


# Standard time slot definitions
TIME_SLOTS = [
    "0800_1000", "1000_1200", "1200_1400", "1400_1600", "1600_1800", "1800_2000",
    "2000_2200", "2200_2400", "2400_0200", "0200_0400", "0400_0600", "0600_0800",
    "0800_1100", "1100_1400", "1400_1700", "1700_2000", "2000_2300", "2300_0200",
    "0200_0500", "0500_0800",
    "0800_1200", "1200_1600", "1600_2000", "2000_2400", "2400_0400", "0400_0800",
    "0800_1400", "1400_2000", "2000_0200", "0200_0800",
    "0800_1600", "1600_2400", "2400_0800",
    "0800_2000", "2000_0800"
]


def parse_hours_to_range(hours_str):
    """Convert hours string like '0800_1300' to list of hours covered."""
    to_add = []
    start_str = hours_str[:-5]
    end_str = hours_str[-4:]

    if end_str == '2400':
        first = int((int(start_str) / 100) % 24)
        last = 24
        ecart = last - first
        for fff in range(ecart + 1):
            to_add.append(first + fff)

    elif int(start_str) > int(end_str) and start_str != '2400':
        first = int((int(start_str) / 100) % 24)
        last = int((int(end_str) / 100) % 24)
        ecart_0 = 24 - first
        to_add_0 = [first + fff for fff in range(ecart_0 + 1)]
        to_add_1 = [last - fff for fff in range(last)]
        to_add = to_add_0 + to_add_1

    elif start_str == '2400':
        last = int((int(end_str) / 100) % 24)
        to_add = [fff for fff in range(last + 1)]

    elif int(start_str) < int(end_str):
        first = int((int(start_str) / 100) % 24)
        last = int((int(end_str) / 100) % 24)
        ecart = last - first
        to_add = [first + fff for fff in range(ecart + 1)]

    # Convert 0 to 24
    to_add = [24 if h == 0 else h for h in to_add]

    return to_add


def get_overlapping_slots(hours_str):
    """Get all time slots that overlap with the given hours."""
    hours_range = parse_hours_to_range(hours_str)
    overlapping = []

    for slot in TIME_SLOTS:
        slot_range = parse_hours_to_range(slot)
        if any(h in slot_range for h in hours_range):
            overlapping.append(slot)

    return list(set(overlapping))


def get_unavailable(all_mahzor, grosse_liste, soldier_n, name_soldier, pakal,
                    day, hours, mehlaka_n, nb_mahzor=3):
    """
    Process unavailabilities and remove invalid combinations from grosse_liste.

    Args:
        all_mahzor: List of all soldier identifiers
        grosse_liste: Master list of mission-soldier combinations
        soldier_n: List of soldier numbers
        name_soldier: List of soldier names
        pakal: List of soldier types (khapash, mefaked, nahag, hamal)
        day: List of days for unavailabilities
        hours: List of hour ranges for unavailabilities
        mehlaka_n: List of mahzor numbers
        nb_mahzor: Number of mahzorim (default 3)

    Returns:
        grosse_liste: Filtered list
        chosen_names: Mapping of chosen soldiers
        un_name: Names of unavailable soldiers
        mahzor: Mahzor structure
    """
    def retire_grosse_liste(chosen_names, un_day, to_delete, grosse_liste):
        """Remove unavailable soldier-mission combinations from grosse_liste."""
        for y in range(len(chosen_names)):
            name = chosen_names[y]
            spe_day = un_day[y]
            spe_hours = list(to_delete.values())[y] if isinstance(to_delete, dict) else to_delete[y]

            retire = [
                x for x in grosse_liste
                if (name in x and f'0{spe_day}' in x and
                    any(item in x for item in spe_hours))
            ]
            grosse_liste = [x for x in grosse_liste if x not in retire]

        return grosse_liste

    # Initialize structures for each mahzor
    un_day = {}
    un_hours = {}
    un_name = {}
    un_mehlaka = {}

    # Count soldiers by type per mahzor
    n_counts = {i: [] for i in range(1, nb_mahzor + 1)}

    for arr in ['khapash', 'nahag', 'mefaked', 'hamal']:
        for i, p in enumerate(pakal):
            if p == arr:
                mahzor_num = mehlaka_n[i]
                if mahzor_num <= nb_mahzor:
                    n_counts[mahzor_num].append(arr)

    # Calculate counts per type per mahzor
    for hh in range(1, nb_mahzor + 1):
        un_mehlaka[hh] = {}
        for arr in ['khapash', 'nahag', 'mefaked', 'hamal']:
            un_mehlaka[hh][arr] = n_counts[hh].count(arr)

    # Create soldier records
    sol = {}
    for v in range(len(soldier_n)):
        sol[v] = [name_soldier[v], pakal[v], day[v], hours[v], mehlaka_n[v]]

    # Initialize structures
    for v in sol:
        mehlaka_key = f'mehlaka_{sol[v][4]}'
        un_day[mehlaka_key] = {}
        un_hours[mehlaka_key] = {}
        un_name[mehlaka_key] = {}

    for v in sol:
        for key in un_day:
            for typ in ['khapash', 'nahag', 'hamal', 'mefaked']:
                un_day[key][typ] = []
                un_hours[key][typ] = []
                un_name[key][typ] = []

    # Populate with soldier data
    for key in sol:
        for num in range(1, nb_mahzor + 1):
            for type_soldier in ['khapash', 'nahag', 'hamal', 'mefaked']:
                if sol[key][1] == type_soldier and sol[key][-1] == num:
                    mehlaka_key = f'mehlaka_{num}'
                    un_hours[mehlaka_key][type_soldier].append(sol[key][-2])
                    un_day[mehlaka_key][type_soldier].append(sol[key][2])
                    un_name[mehlaka_key][type_soldier].append(sol[key][0])

    # Parse hours to expanded form
    new_un_hours = {}
    for key in un_hours:
        new_un_hours[key] = {}
        for type_soldier in un_hours[key]:
            new_un_hours[key][type_soldier] = []
            for hrs in un_hours[key][type_soldier]:
                new_hours = {hrs: parse_hours_to_range(hrs)}
                new_un_hours[key][type_soldier].append(new_hours)

    # Get new_hours mapping for all time slots
    new_hours = {slot: parse_hours_to_range(slot) for slot in TIME_SLOTS}

    # Determine which time slots to delete for each soldier
    to_delete = {}
    for key in new_un_hours:
        to_delete[key] = {}
        for type_soldier in new_un_hours[key]:
            to_delete[key][type_soldier] = {}
            for subdic in new_un_hours[key][type_soldier]:
                for key_hrs in subdic:
                    to_delete[key][type_soldier][key_hrs] = []
                    for key_slot in new_hours:
                        for x in subdic[key_hrs]:
                            if x in new_hours[key_slot]:
                                to_delete[key][type_soldier][key_hrs].append(key_slot)
            # Remove duplicates
            for dupli in to_delete[key][type_soldier]:
                to_delete[key][type_soldier][dupli] = list(set(to_delete[key][type_soldier][dupli]))

    # Format un_mehlaka keys
    un_mehlaka = {f'mehlaka_{k}': v for k, v in un_mehlaka.items() if f'mehlaka_{k}' in un_name}

    # Fill missing mehlaka entries
    for key in [f'mehlaka_{i}' for i in range(1, nb_mahzor + 1)]:
        if key not in un_mehlaka:
            un_mehlaka[key] = {typ: 0 for typ in ['khapash', 'nahag', 'hamal', 'mefaked']}

    # Create MAHZOR structure
    mahzor = {}
    for key in un_mehlaka:
        mahzor[key] = {}
        for type_soldier in un_mehlaka[key]:
            mahzor[key][type_soldier] = [
                x for x in all_mahzor
                if (type_soldier in x and f'_{key[-1]}_' in x)
            ]

    # Randomly assign soldiers
    chosen_names = {}
    for key in [f'mehlaka_{i}' for i in range(1, nb_mahzor + 1)]:
        chosen_names[key] = {}
        for type_soldier in ['khapash', 'nahag', 'hamal', 'mefaked']:
            chosen_names[key][type_soldier] = []

    for key in chosen_names:
        for type_soldier in chosen_names[key]:
            count = un_mehlaka.get(key, {}).get(type_soldier, 0)
            available = mahzor.get(key, {}).get(type_soldier, [])
            for _ in range(count):
                if available:
                    chosen_names[key][type_soldier].append(random.choice(available))

    # Remove unavailable combinations from grosse_liste
    for mehlakoush in un_day:
        for type_soldier in un_day.get(list(un_day.keys())[0] if un_day else mehlakoush, {}):
            if mehlakoush in chosen_names and type_soldier in chosen_names[mehlakoush]:
                grosse_liste = retire_grosse_liste(
                    chosen_names[mehlakoush][type_soldier],
                    un_day.get(mehlakoush, {}).get(type_soldier, []),
                    to_delete.get(mehlakoush, {}).get(type_soldier, {}),
                    grosse_liste
                )

    return grosse_liste, chosen_names, un_name, mahzor
