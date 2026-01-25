class v_ingredient:
    def __init__(self, name, weight, cooktime):
        if weight <= 0:
            raise ValueError("Weight must be a positive number.")
        if cooktime < 0:
            raise ValueError("Cooktime cannot be negative.")

        self.name = name
        self.weight = weight  # in grams
        self.cooktime = cooktime  # in minutes

    def __str__(self):
        return f"{self.name}: {self.weight}g, {self.cooktime}min"


class iv_ingredient:
    def __init__(self, name):
        self.name = name

    def __str__(self):
        return f"{self.name} (inventory)"
