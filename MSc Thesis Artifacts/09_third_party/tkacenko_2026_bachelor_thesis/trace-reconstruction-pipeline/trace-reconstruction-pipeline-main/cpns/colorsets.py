from cpnpy.cpn.colorsets import ColorSetParser

def get_colorsets():
    parser = ColorSetParser()

    definitions = """
    colset UNIT = unit;
    colset BOOL = bool;
    colset INT = int;
    colset INTINF = intinf;
    colset TIME = time;
    colset REAL = real;
    colset STRING = string;

    colset POSITION = { 'PIER', 'REMOTE' };
    colset JOB_TYPE = { 'BAGGAGE', 'BOARDING', 'CARGO', 'CATERING', 'CLEANING', 'DEBOARDING', 'FUELING', 'MAINTENANCE', 'WATER', 'TURNAROUND' };
    colset RES_TYPE = { 'BAGGAGE_CONVEYOR', 'CARGO_LIFT_LOADER', 'CATERING_TRUCK', 'CLEANING_TEAM', 'FUEL_TRUCK', 'MAINTENANCE_TEAM', 'WATER_TRUCK', 'CABIN_KEY' };

    colset AC = dict timed;
    colset PLAN = dict timed;
    colset GATE = dict timed;
    colset JOB = dict timed;
    colset RES = dict timed;
    colset PBE = dict timed; 

    """

    colorsets = parser.parse_definitions(definitions)
    return colorsets

colorsets = get_colorsets()
