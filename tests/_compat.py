"""Set Geometry Nodes modifier inputs the same way on Blender 4.5 and 5.3+.

5.3+:  mod.properties.inputs.<Socket_N>.value = v
4.5:   mod["Socket_N"] = v   (menus are stored as ints; strings are mapped through the input's UI items)
Usage: P = modifier_inputs(mod); getattr(P, "Socket_3").value = "Count & Spacing"
"""


def modifier_inputs(mod):
    if hasattr(mod, "properties"):
        return mod.properties.inputs
    return _Legacy(mod)


class _Legacy:
    def __init__(self, mod):
        object.__setattr__(self, "_mod", mod)

    def __getattr__(self, ident):
        return _Value(self._mod, ident)


class _Value:
    def __init__(self, mod, ident):
        self._mod, self._ident = mod, ident

    @property
    def value(self):
        v = self._mod[self._ident]
        items = _menu_items(self._mod, self._ident)
        return next((it[0] for it in items if it[4] == v), v) if items else v

    @value.setter
    def value(self, v):
        if isinstance(v, str):
            items = _menu_items(self._mod, self._ident)
            v = next(it[4] for it in items if v in (it[0], it[1]))
        self._mod[self._ident] = v
        self._mod.id_data.update_tag()  # id-property writes don't tag the depsgraph on 4.5


def _menu_items(mod, ident):
    try:
        return mod.id_properties_ui(ident).as_dict().get("items") or []
    except TypeError:  # not a property with UI data (objects, ...)
        return []


def menu_item_names(mod, ident):
    """Menu choices of a modifier input, on 4.5 and 5.3+."""
    if hasattr(mod, "properties"):
        return [e.identifier for e in getattr(mod.properties.inputs, ident).bl_rna.properties["value"].enum_items]
    return [it[0] for it in _menu_items(mod, ident)]
