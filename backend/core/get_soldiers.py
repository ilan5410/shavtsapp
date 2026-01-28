"""
get_soldiers.py - Soldier grouping (get_mahzorim_hayalim_mefakdim)

Creates soldier groups organized by mahzor (unit) and type.
Supports dynamic number of mahzorim (no hardcoded 3-mahzor limit).
"""


def get_mahzorim_hayalim_mefakdim(nb_mahzor, hapashim, mefakdim, nahagim, hamalistim):
    """
    Create soldier groupings by mahzor and type.

    Args:
        nb_mahzor: Number of mahzorim (units)
        hapashim: Dict mapping mahzor index to list of regular soldiers
        mefakdim: Dict mapping mahzor index to list of commanders
        nahagim: Dict mapping mahzor index to list of drivers
        hamalistim: Dict mapping mahzor index to list of radio operators

    Returns:
        all_mahzor: List of all soldier identifiers
        nb_mahzor: Number of mahzorim
        name_mehlaka: Dictionary organizing soldiers by mahzor and type
    """
    len_hapashim = {}
    len_mefakdim = {}
    len_nahagim = {}
    len_hamalistim = {}

    for x in range(nb_mahzor):
        len_hapashim[x] = len(hapashim.get(x, []))
        len_mefakdim[x] = len(mefakdim.get(x, []))
        len_nahagim[x] = len(nahagim.get(x, []))
        len_hamalistim[x] = len(hamalistim.get(x, []))

    mahzor = {}

    for kkk in range(nb_mahzor):
        mahzor_hapashim = {f"khapash{x:02d}" for x in range(len_hapashim[kkk])}
        mahzor_mefakdim = {f"mefaked{x:02d}" for x in range(len_mefakdim[kkk])}
        mahzor_nahagim = {f"nahag{x:02d}" for x in range(len_nahagim[kkk])}
        mahzor_hamalistim = {f"hamal{x:02d}" for x in range(len_hamalistim[kkk])}

        combined = set()
        combined.update(mahzor_hapashim)
        combined.update(mahzor_mefakdim)
        combined.update(mahzor_nahagim)
        combined.update(mahzor_hamalistim)

        mahzor[str(kkk + 1)] = {f"mahzor_{kkk + 1}_{x}" for x in combined}

    all_mahzor = [item for sublist in list(mahzor.values()) for item in sublist]

    # Create name_mehlaka structure (supports dynamic number of mahzorim)
    name_mehlaka = {}
    for xx in range(1, nb_mahzor + 1):
        mehlaka_key = f'mehlaka_{xx}'
        name_mehlaka[mehlaka_key] = {
            'khapash': hapashim.get(xx - 1, []),
            'nahag': nahagim.get(xx - 1, []),
            'hamal': hamalistim.get(xx - 1, []),
            'mefaked': mefakdim.get(xx - 1, [])
        }

    return all_mahzor, nb_mahzor, name_mehlaka
