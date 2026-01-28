"""
assign_name_to_mat.py - Name-to-ID mapping

Maps soldier names to their internal identifiers (matricules)
and creates the merged structure for the scheduling algorithm.
"""


def assign_name_to_mat(un_name, chosen_names, name_mehlaka, mahzor, nb_mahzor=3):
    """
    Create mappings between soldier names and internal IDs.

    Args:
        un_name: Names of unavailable soldiers
        chosen_names: Chosen soldier assignments
        name_mehlaka: Dictionary organizing soldiers by mahzor and type
        mahzor: Mahzor structure
        nb_mahzor: Number of mahzorim (default 3)

    Returns:
        merged: Dictionary mapping soldier IDs to names by mahzor and type
    """
    # Get the names of the soldiers that have unavailabilities
    merged_1 = {}

    for key in un_name:
        merged_1[key] = {}
        for type_sol in un_name[key]:
            chosen = chosen_names.get(key, {}).get(type_sol, [])
            names = un_name[key][type_sol]
            zip_iterator = zip(chosen, names)
            merged_1[key][type_sol] = dict(zip_iterator)

    # Get the other names (soldiers without unavailabilities)
    name_mehlaka_r = {}
    un_name__ = {}
    mahzor_r = {}

    # Ensure all mehlaka keys exist
    for x in [f'mehlaka_{i}' for i in range(1, nb_mahzor + 1)]:
        if x not in un_name:
            un_name[x] = {}
            chosen_names[x] = {}
            merged_1[x] = {}

    for key in un_name:
        for x in ['khapash', 'mefaked', 'nahag', 'hamal']:
            if x not in un_name[key]:
                un_name[key][x] = {}
                chosen_names[key][x] = {}
                merged_1[key][x] = {}

    for key in un_name:
        name_mehlaka_r[key] = {}
        mahzor_r[key] = {}
        un_name__[key] = {}

        for type_sold in un_name[key]:
            # Extract names (remove brackets if needed)
            un_name__[key][type_sold] = []
            for item in un_name[key][type_sold]:
                if isinstance(item, list):
                    un_name__[key][type_sold].append(item[0] if item else '')
                else:
                    un_name__[key][type_sold].append(item)

            # Get soldiers not in unavailability list
            mehlaka_soldiers = name_mehlaka.get(key, {}).get(type_sold, [])
            name_mehlaka_r[key][type_sold] = [
                x for x in mehlaka_soldiers
                if x not in un_name__[key][type_sold]
            ]

            # Get mahzor entries not in chosen_names
            mahzor_entries = mahzor.get(key, {}).get(type_sold, [])
            chosen = chosen_names.get(key, {}).get(type_sold, [])
            mahzor_r[key][type_sold] = [
                x for x in mahzor_entries
                if x not in chosen
            ]

    # Create merged_2 for soldiers without unavailabilities
    merged_2 = {}
    for key in un_name:
        merged_2[key] = {}
        for type_sol in un_name[key]:
            zip_iterator = zip(
                mahzor_r[key][type_sol],
                name_mehlaka_r[key][type_sol]
            )
            merged_2[key][type_sol] = dict(zip_iterator)

    # Combine merged_1 and merged_2
    merged = {}
    for key in un_name:
        merged[key] = {}
        for type_sol in un_name[key]:
            merged[key][type_sol] = {
                **merged_1[key][type_sol],
                **merged_2[key][type_sol]
            }

    # Convert mehlaka keys to mahzor keys
    final_merged = {}
    for k, v in merged.items():
        # Extract number from key and create mahzor key
        for i in range(1, nb_mahzor + 1):
            if str(i) in k:
                final_merged[f'mahzor_{i}'] = v
                break

    return final_merged
