import json
from pathlib import Path

from iqa_cleanup_config import config, rngs
from random import Random

FLOOR = "<FLOOR>"
SAMPLE_SEED = 1234
TRAIN_SPLIT = 0.67


def load_json(path):
    with open(path, "r") as json_file:
        return json.load(json_file)


def fill_empty(entity_definitions, tw_type=None, entity_category=None):
    for k, v in entity_definitions.items():
        if "desc" not in v:
            entity_definitions[k]["desc"] = [None]
        if "adjs" not in v:
            entity_definitions[k]["adjs"] = []
        if tw_type and "type" not in v:
            entity_definitions[k]["type"] = tw_type
        if entity_category and "category" not in v:
            entity_definitions[k]["category"] = entity_category
        if "name" not in v:
            entity_definitions[k]["name"] = k
        if "qualifiers" not in v:
            entity_definitions[k]["qualifiers"] = []
        if "modifiers" not in v:
            entity_definitions[k]["modifiers"] = []
        if "properties" not in v:
            entity_definitions[k]["properties"] = []
            if entity_definitions[k]["type"] == "c":
                entity_definitions[k]["properties"].append("closed")


def expand_names(compact_definition):
    result = {}
    for k, v in compact_definition.items():
        if "names" in v:
            for name in v["names"]:
                result[name] = dict(v)
                result[name]["name"] = name
                del result[name]["names"]
        else:
            result[k] = v
    return result


def apply_qualifiers(entity, qualifier_definitions):
    name = entity["name"]
    result = {}
    if "qualifiers" not in entity or not entity["qualifiers"]:
        return {name: entity}
    for qualifier in entity["qualifiers"]:
        definition = qualifier_definitions[qualifier]
        for prefix in definition["name prefix"]:
            prefixed_name = prefix + " " + name
            clone = dict(entity)
            clone["name"] = prefixed_name
            result[prefixed_name] = clone
    return result


def apply_modifiers(entity, modifier_definitions):
    name = entity["name"]
    if "modifiers" not in entity or not entity["modifiers"]:
        return {name: entity}
    modifiers = list(entity["modifiers"])
    modifiers.append(None)
    for modifier in modifiers:
        if modifier and "opposite prefix" in modifier_definitions[modifier]:
            modifiers = modifiers[:-1]
            break
    rng = rngs["objects"]
    modifier = rng.choice(modifiers)
    if not modifier:
        result = {name: dict(entity)}
        return result
    definition = modifier_definitions[modifier]
    return apply_modifier(entity, definition)


def apply_modifier(entity, modifier):
    result = {}
    name = entity["name"]
    opposite_prefix_key = "opposite prefix"

    prefix = modifier["name prefix"]
    prefixed_name = prefix + " " + name
    clone_prefix = dict(entity)
    clone_prefix["name"] = prefixed_name
    for (k, v) in modifier.items():
        if k not in ["name prefix", opposite_prefix_key]:
            clone_prefix[k] = v
    result[prefixed_name] = clone_prefix

    if opposite_prefix_key in modifier:
        opposite_name = modifier[opposite_prefix_key] + " " + name
        opposite_name = opposite_name.strip()
        result[opposite_name] = dict(entity)
        result[opposite_name]["name"] = opposite_name
    return result


def apply_qualifiers_and_modifiers(entities, qualifiers, modifiers):
    result = {}
    for e in entities.values():
        qualified_entities = apply_qualifiers(e, qualifiers)
        for e_qual in qualified_entities.values():
            modified = apply_modifiers(e_qual, modifiers)
            result.update(modified)
    return result


def _sanity_check(entities, rooms):
    for (k, v) in entities.items():
        assert v["name"] == k
        assert "type" in v
        assert "locations" in v
        locations = v["locations"]
        for loc in locations:
            holder = loc.split(".")[-1]
            assert holder in entities or holder in rooms, \
                f"Unknown location '{holder}' for entity '{k}'"
            if "." in loc:
                room = loc.split(".")[0]
                assert loc.count(".") == 1, f"Could not parse location {loc}"
                assert room in rooms
                assert holder not in rooms
                assert room in entities[holder]["locations"], \
                    f"Unexpected combination '{loc}' for entity '{k}'"


def sample(entities):
    assert not (config.train and config.test)
    if not config.train and not config.test:
        return entities
    rng_sample = Random(SAMPLE_SEED)
    keys = list(entities.keys())
    rng_sample.shuffle(keys)
    split = round(len(keys) * TRAIN_SPLIT)
    if config.train:
        sampled_keys = keys[:split]
    else:
        sampled_keys = keys[split:]
    return {k: entities[k] for k in sampled_keys}


def load_twc_dataset():
    neighbors = load_json(Path(config.data_path) / "map.json")
    furniture = load_json(Path(config.data_path) / "furniture.json")
    doors = load_json(Path(config.data_path) / "doors.json")
    objects = load_json(Path(config.data_path) / "objects.json")
    food = load_json(Path(config.data_path) / "food.json")
    kitchenware = load_json(Path(config.data_path) / "kitchenware.json")
    clothing = load_json(Path(config.data_path) / "clothing.json")
    modifiers = load_json(Path(config.data_path) / "modifiers.json")
    qualifiers = load_json(Path(config.data_path) / "qualifiers.json")
    rooms = list(neighbors.keys())

    fill_empty(furniture, entity_category="furniture")
    fill_empty(objects, tw_type="o", entity_category="object")
    fill_empty(kitchenware, tw_type="o", entity_category="kitchenware")
    fill_empty(food, tw_type="f", entity_category="food")
    fill_empty(clothing, tw_type="o", entity_category="clothing")
    food = expand_names(food)

    food = sample(food)
    clothing = sample(clothing)
    kitchenware = sample(kitchenware)
    objects = sample(objects)

    objects.update(food)
    objects.update(clothing)
    objects.update(kitchenware)
    objects = apply_qualifiers_and_modifiers(objects, qualifiers, modifiers)
    entities = dict(objects)
    entities.update(furniture)

    _sanity_check(entities, rooms)

DEFAULT_FURNITURE = ["dining table", "fridge", "kitchen cupboard", "bed", "wardrobe", "sofa", "toilet",
                     "shower", "sink", "BBQ", "washing machine", "clothesline"]


