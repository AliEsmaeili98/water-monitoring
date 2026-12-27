def analyse_readings(readings, expected_readings):
    if type(expected_readings) is not int or expected_readings <= 0:
        raise ValueError("expected_readings must be a positive integer")
    total_readings = len(readings)
    if total_readings > expected_readings:
        raise ValueError("More messages arrived than expected for this window")
    missing_flow_readings = 0
    zero_flow_readings = 0
    total_flow = 0

    for reading in readings:
        flow = reading["flow_lps"]
        if flow is None:
            missing_flow_readings += 1
            continue
        if flow == 0:
            zero_flow_readings += 1
        total_flow += flow

    valid_flow_readings = total_readings - missing_flow_readings

    if valid_flow_readings > 0:
        average_recorded_flow = total_flow / valid_flow_readings
    else:
        average_recorded_flow = None
    operating_readings = valid_flow_readings - zero_flow_readings
    if operating_readings > 0:
        average_operating_flow = total_flow / operating_readings
    else:
        average_operating_flow = None
    data_completeness = valid_flow_readings / expected_readings * 100

    return {
        "total_readings": total_readings,
        "valid_flow_readings": valid_flow_readings,
        "missing_flow_readings": missing_flow_readings,
        "zero_flow_readings": zero_flow_readings,
        "average_recorded_flow": average_recorded_flow,
        "average_operating_flow": average_operating_flow,
        "data_completeness": data_completeness,
    }
