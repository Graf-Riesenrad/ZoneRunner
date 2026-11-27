
from dataclasses import dataclass



@dataclass
class Person:
    name: str
    address: str
    destinations: list[str]