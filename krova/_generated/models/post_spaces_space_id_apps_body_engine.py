from enum import Enum


class PostSpacesSpaceIdAppsBodyEngine(str, Enum):
    MARIADB = "mariadb"
    MONGO = "mongo"
    MYSQL = "mysql"
    POSTGRES = "postgres"
    REDIS = "redis"

    def __str__(self) -> str:
        return str(self.value)
