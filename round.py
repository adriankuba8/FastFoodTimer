def RoundWeight(value):
    if value < 10:
        integer_value = float(value)
        return float((value + 2.5) // 5) * 5
    else:
        integer_value = float(value)
        return float((integer_value + 5) // 10) * 10


if __name__ == "__main__":
    number = float(input())
    rounded_number = RoundWeight(number)
    print(rounded_number)
