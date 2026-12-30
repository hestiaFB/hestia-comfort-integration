"""The name of an entity as people read it."""


def shown_name(state, entity_id: str) -> str:
    """An entity named like its device comes out twice in Home Assistant (« Fenêtre sud Fenêtre sud »): said once. A name
    that does not repeat itself word for word stays as it is."""
    if state is None:
        return entity_id
    words = state.name.split()
    half = len(words) // 2
    return " ".join(words[:half]) if half and words[:half] == words[half:] else state.name
