class NotFound(Exception):
    def __init__(self, resource: str, identifier: int) -> None:
        self.resource = resource
        self.identifier = identifier
        label = resource.capitalize()
        super().__init__(f"{label} {identifier} not found")
