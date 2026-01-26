class v_ingredient:  # v for variable- ingredients with cooktime.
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


class iv_ingredient:  # iv for inveriable- ingredients without cooktime.
    def __init__(self, name, canvaswait):
        if canvaswait < 0:  # canvaswait = assembly time. Consider deleting.
            raise ValueError("Canvas wait time cannot be negative.")
        self.name = name
        self.canvaswait = canvaswait  # in seconds

    def __str__(self):
        # Consider deleting
        return f"{self.name} (inventory, canvaswait: {self.canvaswait}s)"


class dish:
    def __init__(self, name):
        self.name = name
        self.ingredients = []

    def add_ingredient(self, v_ingredient, iv_ingredient):
        self.ingredients.append(v_ingredient)
        self.ingredients.append(iv_ingredient)

    def ingredient_weights(self):
        return [(ing.name, ing.weight) for ing in self.ingredients if isinstance(ing, v_ingredient)]

    def iv_ingredientslist(self):
        return [(ing.name, ing.canvaswait) for ing in self.ingredients if isinstance(ing, iv_ingredient)]

    def cooktimes(self):
        return [(ing.name, ing.cooktime) for ing in self.ingredients if isinstance(ing, v_ingredient)]

    def max_cooktime(self):
        return max(ing.cooktime for ing in self.ingredients if isinstance(ing, v_ingredient))
