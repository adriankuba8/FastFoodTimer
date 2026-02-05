class VIngredient:  # v for variable- ingredients with cooktime.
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


class IVIngredient:  # iv for inveriable- ingredients without cooktime.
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

    def add_ingredient(self, VIngredient, IVIngredient):
        self.ingredients.append(VIngredient)
        self.ingredients.append(IVIngredient)

    def ingredient_weights(self):
        return [(ing.name, ing.weight) for ing in self.ingredients if isinstance(ing, VIngredient)]

    def iv_ingredientslist(self):
        return [(ing.name, ing.canvaswait) for ing in self.ingredients if isinstance(ing, IVIngredient)]

    def cooktimes(self):
        return [(ing.name, ing.cooktime) for ing in self.ingredients if isinstance(ing, VIngredient)]

    def max_cooktime(self):
        return max(ing.cooktime for ing in self.ingredients if isinstance(ing, VIngredient))
