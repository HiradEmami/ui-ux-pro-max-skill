"""Data types for reusable page compositions."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Section:
    kind: str
    title: str
    rows: tuple


@dataclass(frozen=True)
class Template:
    key: str
    family: str
    title: str
    description: str
    action: str
    sections: tuple
    layout: str


def S(kind, title, *rows):
    return Section(kind, title, rows)


def T(key, family, title, description, action, *sections, layout="stack"):
    return Template(key, family, title, description, action, sections, layout)
