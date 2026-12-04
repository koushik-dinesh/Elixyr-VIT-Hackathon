from .base import BaseExtractor, ExtractionResult
from .home_village import HomeVillageExtractor
from .war_screen import WarScreenExtractor
from .enemy_preview import EnemyPreviewExtractor
from .raid_active import RaidActiveExtractor
from .raid_result import RaidResultExtractor
from .unknown import UnknownExtractor
from ..screen_classifier import classify_from_ocr_text
from ...schemas.game_state import ScreenType

_REGISTRY: dict[ScreenType, type[BaseExtractor]] = {
    ScreenType.HOME_VILLAGE: HomeVillageExtractor,
    ScreenType.WAR_SCREEN: WarScreenExtractor,
    ScreenType.ENEMY_PREVIEW: EnemyPreviewExtractor,
    ScreenType.RAID_ACTIVE: RaidActiveExtractor,
    ScreenType.RAID_RESULT: RaidResultExtractor,
    ScreenType.UNKNOWN: UnknownExtractor,
}


def get_extractor(screen_type: ScreenType) -> BaseExtractor:
    cls = _REGISTRY.get(screen_type, UnknownExtractor)
    return cls()


__all__ = [
    "BaseExtractor", "ExtractionResult",
    "HomeVillageExtractor", "WarScreenExtractor",
    "EnemyPreviewExtractor", "RaidActiveExtractor",
    "RaidResultExtractor", "UnknownExtractor",
    "get_extractor",
]
