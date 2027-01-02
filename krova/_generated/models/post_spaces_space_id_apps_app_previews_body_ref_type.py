from enum import Enum


class PostSpacesSpaceIdAppsAppPreviewsBodyRefType(str, Enum):
    BRANCH = "branch"
    COMMIT = "commit"
    IMAGE = "image"
    PR = "pr"
    TAG = "tag"

    def __str__(self) -> str:
        return str(self.value)
