def rows(values):
    return [dict(value) for value in values]


def row(value):
    return dict(value) if value else None
