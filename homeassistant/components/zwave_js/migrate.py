"""Functions used to migrate unique IDs for Z-Wave JS entities."""

import logging

from zwave_js_server.model.driver import Driver
from zwave_js_server.model.node import Node

from homeassistant.const import Platform
from homeassistant.core import HomeAssistant, callback
from homeassistant.helpers import entity_registry as er

from .const import DOMAIN
from .helpers import get_valueless_base_unique_id

_LOGGER = logging.getLogger(__name__)


@callback
def async_migrate_unique_id(
    ent_reg: er.EntityRegistry,
    platform: Platform,
    old_unique_id: str,
    new_unique_id: str,
) -> None:
    """Check if entity with old unique ID exists, and if so migrate it to new ID."""
    if not (entity_id := ent_reg.async_get_entity_id(platform, DOMAIN, old_unique_id)):
        return

    _LOGGER.debug(
        "Migrating entity %s from old unique ID '%s' to new unique ID '%s'",
        entity_id,
        old_unique_id,
        new_unique_id,
    )
    try:
        ent_reg.async_update_entity(entity_id, new_unique_id=new_unique_id)
    except ValueError:
        _LOGGER.debug(
            (
                "Entity %s can't be migrated because the unique ID is taken; "
                "Cleaning it up since it is likely no longer valid"
            ),
            entity_id,
        )
        ent_reg.async_remove(entity_id)


@callback
def async_migrate_statistics_sensors(
    hass: HomeAssistant, driver: Driver, node: Node, key_map: dict[str, str]
) -> None:
    """Migrate statistics sensors to new unique IDs.

    - Migrate camel case keys in unique IDs to snake keys.
    """
    ent_reg = er.async_get(hass)
    base_unique_id = f"{get_valueless_base_unique_id(driver, node)}.statistics"
    for new_key, old_key in key_map.items():
        if new_key == old_key:
            continue
        old_unique_id = f"{base_unique_id}_{old_key}"
        new_unique_id = f"{base_unique_id}_{new_key}"
        async_migrate_unique_id(ent_reg, Platform.SENSOR, old_unique_id, new_unique_id)
