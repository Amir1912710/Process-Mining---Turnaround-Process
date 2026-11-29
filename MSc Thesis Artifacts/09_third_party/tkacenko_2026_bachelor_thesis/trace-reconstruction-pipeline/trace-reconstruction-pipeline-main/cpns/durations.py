import random

def get_acceptance_duration(job_token: dict) -> float:
    return random.gammavariate(2.0, 1.0)

def get_deboarding_duration(job_token: dict) -> float:
    # 1. Basis-Dauer berechnen (inkl. Absicherung für negative Werte bei LCC)
    if job_token.get('LCC', False):
        duration = max(0.0, random.gammavariate(49.83, 0.21) - 5.29)
    else:
        duration = random.gammavariate(2.71, 1.46)

    # 2. PRM-Check: 5 Minuten addieren, falls PRM = True
    if job_token.get('PRM', False):
        duration += 5.0

    return duration

def get_boarding_duration(job_token: dict, is_prm: bool = None) -> float:
    prm_status = is_prm if is_prm is not None else job_token.get('PRM', False)

    if job_token.get('LCC', False):
        duration = max(0.0, random.gammavariate(30.7, 0.63) - 10.61)
    else:
        duration = random.gammavariate(11.00, 1.45)

    if prm_status:
        duration += 5.0

    return duration

def get_fueling_duration(job_token: dict) -> float:
    if job_token.get('LCC', False):
        return max(0.0, random.gammavariate(21.32, 1.1) - 11.75)
    return random.gammavariate(9.12, 1.64)

def get_catering_duration(job_token: dict) -> float:
    if job_token.get('LCC', False):
        return max(0.0, random.gauss(7.0, 2.8))
    return random.weibullvariate(17.37, 2.18)

def get_cleaning_duration(job_token: dict) -> float:
    return random.weibullvariate(6.76, 2.16)


def get_unloading_duration(job_token: dict) -> float:
    if job_token.get('LCC', False):
        return random.gammavariate(2.61, 1.9) + 0.99
    return random.gammavariate(8.95, 1.24)


def get_loading_duration(job_token: dict) -> float:
    if job_token.get('LCC', False):
        return random.gammavariate(0.83, 3.85) + 1.95
    return random.gammavariate(12.49, 1.24)


def get_ramp_plan(ac_token: dict) -> dict:
    """
    Creates ramp plan durations for baggage and cargo (at the beginning of each TA).

    Due to a lack of specific data, cargo uses the same duration distributions
    as baggage. However, since cargo handling generally takes less time,
    the cargo duration is capped at the baggage duration using min().
    """
    u_bag = get_unloading_duration(ac_token)
    l_bag = get_loading_duration(ac_token)

    u_car = get_unloading_duration(ac_token)
    l_car = get_loading_duration(ac_token)

    return {
        "TA_ID": ac_token.get("TA_ID"),
        "UB": u_bag,
        "LB": l_bag,
        "UC": min(u_car, u_bag),
        "LC": min(l_car, l_bag)
    }

def get_watering_duration(job_token: dict) -> float:
    return random.gammavariate(0.86, 7.73) + 2.0

def get_finalization_duration(job_token: dict) -> float:
    return random.gammavariate(4.0, 1.0)

