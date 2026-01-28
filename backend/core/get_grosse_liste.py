"""
get_grosse_liste.py - Mission-soldier combinations

Creates the master list (grosse_liste) combining all possible
mission x soldier combinations.
"""


def get_grosse_liste(mission_hapash, all_mahzor):
    """
    Create the master list of all mission-soldier combinations.

    This creates every possible combination of missions and soldiers,
    which is then filtered down during the scheduling process.

    Args:
        mission_hapash: Dictionary of missions organized by day
        all_mahzor: List of all soldier identifiers

    Returns:
        grosse_liste: List of all mission-soldier combination strings
    """
    def combine_mission_name(all_mahzor, mission_all):
        """Combine soldiers with missions."""
        hapash = []
        for item_all_mahzor in all_mahzor:
            for item_mission_all in mission_all:
                hapash.append(f'hapash_{item_mission_all}_{item_all_mahzor}')
        return hapash

    def combine(mission_hapash, all_mahzor):
        """Create combinations for each day."""
        hapash__ = {}
        for key in mission_hapash:
            hapash__[f'day{key[-2:]}'] = combine_mission_name(all_mahzor, mission_hapash[key])
        return hapash__

    hapash__ = combine(mission_hapash, all_mahzor)

    # Flatten all combinations into one list
    grosse_liste = [item for sublist in list(hapash__.values()) for item in sublist]

    return grosse_liste
