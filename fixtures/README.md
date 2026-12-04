# Fixtures — ELIXYR Replay Mode

Prerecorded game frames and event sequences for testing and demo purposes.

All fixtures are labeled "Replay Mode" in the UI. Never used as live game input.

## Directory Structure

```
fixtures/
├── home_village/       — HOME_VILLAGE screen frames
├── war_screen/         — WAR_SCREEN frames
├── enemy_preview/      — ENEMY_PREVIEW frames
├── raid_active/        — RAID_ACTIVE sequence frames
└── raid_result/        — RAID_RESULT frames
```

## Format

Each fixture is a JSON file with:
- `frame_id`: unique identifier
- `screen_type`: one of HOME_VILLAGE / WAR_SCREEN / ENEMY_PREVIEW / RAID_ACTIVE / RAID_RESULT
- `frame_b64`: base64-encoded JPEG frame (or `null` for text-only fixtures)
- `ocr_data`: pre-extracted OCR text blocks (for testing without live OCR)
- `expected_classification`: expected ScreenType for classifier tests
- `metadata`: additional test metadata

## Note

These fixtures are for the demo pipeline only. No real player data is embedded.
