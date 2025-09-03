def coverage_penalty(cell: dict) -> float:
    cell_v = 0.0
    if not cell.get("gps_ok", True): cell_v += 0.5
    if not cell.get("cell_ok", True): cell_v += 0.3
    if not cell.get("sat_ok", True): cell_v += 0.2
    return cell_v
