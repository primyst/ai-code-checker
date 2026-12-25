def parking_fee(minutes):
    if minutes <= 30:
        return 0

    periods, remainder = divmod(minutes, 1440)
    fee = periods * 1000

    if remainder:
        fee += min(1000, ((remainder - 1) // 60 + 1) * 200)

    return fee