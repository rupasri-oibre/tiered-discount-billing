def get_discount_percentage(price):

    if price < 100:
        return 0

    elif price < 500:
        return 10

    elif price < 1000:
        return 20

    else:
        return 30