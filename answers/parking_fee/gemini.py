def parking_fee(minutes: int) -> int:
    if minutes <= 30:
        return 0

    day_minutes = 24 * 60
    full_days, remainder = divmod(minutes, day_minutes)
    total = full_days * 1000

    if remainder > 0:
        hours = (remainder + 59) // 60
        total += min(1000, hours * 200)

    return total
